"""The tune-up advice: one line when a repo has drifted enough to be worth a tune-up."""
from __future__ import annotations

import re
import time
from datetime import date, timedelta
from pathlib import Path

from jig.base.paths import CONFIG, RULES_CAP, RULES_DIR, RULE_FILES
from jig.base.git import git, matches, tracked
from jig.base.files import read_text
from jig.board.board import Board, append_globs
from jig.systems.owners import code_endings, is_code, system_code
from jig.pages.checks import doc_homes
from jig.pages.findings import finding_id, findings_record
from jig.pages.pages import named_pages

SNOOZE = "tuneup_snooze_until"
# A snooze with no end is a switch nobody turns back on, so the hook refuses a longer one.
SNOOZE_DAYS = 60
AGENTS_CAP = 40         # rule lines of the always-loaded file
LONG_FILE = 2000        # lines of a hand-edited source file
SHARING_JOBS = 3        # open jobs that may change one file
DORMANT_DAYS = 45       # since trunk's last commit
CAP_MARK = re.compile(r"<!-- rules-cap: *\S.*-->")
# What a file written by a program says of itself in its first lines.
BUILT_MARK = re.compile(rb"@generated|\b(auto-?generated|(generated|built|bundled|compiled) (by|from))\b", re.I)


def rule_lines(text: str) -> int:
    """The lines of TEXT a reader must follow: no blank line, heading, comment mark or table row."""
    return len([l for l in text.splitlines() if l.strip() and not l.lstrip().startswith(("#", "<!--", "-->", "|"))])


def snooze_problems(conf: dict) -> list[str]:
    """Why the config's snooze can't be committed. An expired one can: it only stops snoozing."""
    if SNOOZE not in conf:
        return []
    until, last = snooze_date(conf), date.today() + timedelta(days=SNOOZE_DAYS)
    if until and until <= last:
        return []
    return [f"{CONFIG}: `{SNOOZE}` must be a date, YYYY-MM-DD, at most {SNOOZE_DAYS} days ahead ({last}), or left out"]


def snooze_date(conf: dict) -> date | None:
    v = conf.get(SNOOZE)
    try:
        return date.fromisoformat(v) if isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v) else None
    except ValueError:
        return None


def too_long(path: Path) -> bool:
    """Whether a source file is past LONG_FILE lines and nothing in its header says it is built."""
    # A file has no more lines than bytes, so most are ruled out unread.
    if not path.is_file() or path.stat().st_size <= LONG_FILE:
        return False
    raw = path.read_bytes()
    return len(raw.splitlines()) > LONG_FILE and not BUILT_MARK.search(b"\n".join(raw[:4000].splitlines()[:10]))


def shared_most(board: "Board") -> tuple[int, str]:
    """The file most open jobs may change, and how many. A file jobs only add lines to is left out:
    a sync settles it."""
    claims = [[*(j.get("owns") or []), *(j.get("shares") or [])] for j in board.open_jobs().values()]
    appends = append_globs(board)
    return max(((sum(p in c or matches(p, c) for c in claims), p)
                for p in sorted({p for c in claims for p in c}) if not matches(p, appends)), default=(0, ""))


def tuneup_advisory(root: Path, board: "Board") -> dict | None:
    """What suggests a tune-up, as {triggers, wait}: each trigger in a few words, and whether a job
    is open, which a tune-up waits for. None when nothing does, while the owner has snoozed it, and
    on a job's branch, where its worker has other work."""
    until = snooze_date(board.data)
    if until and date.today() <= until:
        return None
    if board.job_for_branch(git("branch", "--show-current", cwd=str(root)))[0]:
        return None
    files, data, out = tracked(root), board.data, []

    def some(what: list[str]) -> str:
        return what[0] + (f" and {len(what) - 1} more" if len(what) > 1 else "")
    agents = root / "AGENTS.md"
    if agents.is_file() and (n := rule_lines(read_text(agents, errors="replace"))) > AGENTS_CAP:
        out.append(f"AGENTS.md has {n} rule lines")
    long_rules = []
    for f in sorted((root / RULES_DIR).glob("*.md")):
        lines = read_text(f, errors="replace").splitlines() if f.name not in RULE_FILES else []
        if len(lines) > RULES_CAP and not CAP_MARK.match(lines[1]):
            long_rules.append(f.name)
    if long_rules:
        out.append(f"ruleset over {RULES_CAP} lines: {some(long_rules)}")
    endings, claimed = code_endings(data), system_code(data)
    # The length first: it rules out nearly every file for less than matching one to a big map's globs costs.
    if long_files := [f for f in files if f.endswith(endings) and too_long(root / f)
                      and (is_code(f, endings) or matches(f, claimed))]:
        out.append(f"file over {LONG_FILE} lines: {some(long_files)}")
    deep = data.get("deep_subsystems") if isinstance(data.get("deep_subsystems"), dict) else {}
    answered = findings_record(data)
    if strays := [h["path"] for h in doc_homes(root, files, data.get("not_docs") or [], deep=deep, docmap=named_pages(data),
                                               only={f for f in files if f.startswith("docs/")}, names=False)
                  if not answered.get(finding_id(h), "").startswith("exception:")]:
        out.append(f"page with no home: {some(strays)}")
    jobs, path = shared_most(board)
    if jobs >= SHARING_JOBS:
        out.append(f"{jobs} open jobs on {path}")
    last = git("log", "-1", "--format=%ct", board.trunk, "--", cwd=str(root))
    if last and (days := int((time.time() - int(last)) // 86400)) > DORMANT_DAYS:
        out.append(f"{days} days since a commit on {board.trunk}")
    return {"triggers": out, "wait": bool(board.open_jobs())} if out else None


def tuneup_line(advice: dict | None) -> str:
    if not advice:
        return ""
    n = len(advice["triggers"])
    return (f"Tune-up suggested{' once no job is open' if advice['wait'] else ''}: {n} trigger{'s' if n != 1 else ''} "
            f"({'; '.join(advice['triggers'])}). Set {SNOOZE} in {CONFIG} to snooze.")
