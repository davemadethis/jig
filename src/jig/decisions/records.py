"""Decision records and ideas: their form, and the log they are read as."""
from __future__ import annotations

import difflib
import os
import posixpath
import re
from pathlib import Path

from jig.base.paths import (
    CHANGELOG, DECISIONS, DECISIONS_INDEX, DIR, IDEAS, IDEA_FILE, LOG, RECORD_FILE, SLUG, TEMPLATES,
    VERSION, WORKAROUNDS, is_idea, is_record)
from jig.base.git import (
    at_rev, blobs_at, die, exists_at, git, in_index, merging_commits, shallow, show_at, since_trunk)
from jig.base.files import read_text
from jig.base.markdown import trimmed
from jig.family.family import load_meta
from jig.pages.homes import is_entry
from jig.decisions.ledgers import is_workaround
from jig.decisions.numbers import names_in_history
from jig.decisions.touches import cmd_peers, decisions_on_page, touches_problems

DECISION_STATUSES = ("open", "proposed", "accepted", "superseded", "rejected")


def entry_paths(rev: str, cwd: str | None = None) -> list[str]:
    """The tracked entry files at rev."""
    # Unquoted, so a non-ASCII name reaches the glob as itself.
    names = git("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", rev, cwd=cwd)
    return [f for f in (n for n in names.splitlines()) if is_entry(f)]


def log_line_rule(trunk: str, staged: bool) -> list[str]:
    """C2, in a repo whose text others hold (`held`): a changed page or record comes with a line
    in the changelog, where a repo citing it reads what changed."""
    out: list[str] = []
    # A change to what other repos cite is recorded where they will read it. Judged on the
    # branch since it left trunk, not this commit: a release sees whole branches, so a line
    # an earlier commit added covers this one, and a commit dropping the only line is caught.
    # No renames: a cited file deleted, or moved out of the entry set, is a change too.
    # Trunk's upstream counts as trunk: a pull of it into the branch moves the base, though
    # the local trunk is stale. A deleted log is a change to it, but no line.
    since = (git("merge-base", "HEAD", trunk, f"{trunk}@{{u}}") or git("merge-base", trunk, "HEAD")
             or "HEAD")
    branch_paths = git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", since,
                       *(["--cached"] if staged else [])).splitlines()
    # A record or an idea is recorded by itself: no change line for it, and a record the branch
    # adds is the record of what changed.
    cited = [p for p in branch_paths if p and p != CHANGELOG and not is_record(p) and not is_idea(p)
             and p != DECISIONS_INDEX and is_entry(p)]
    recorded = (CHANGELOG in branch_paths and in_index(CHANGELOG, staged)) or any(
        is_record(p) and in_index(p, staged) for p in branch_paths)
    if cited and not recorded:
        out.append(f"C2 {', '.join(cited)} changed: add a line to {CHANGELOG} under ## Unreleased, "
                   f"or a decision record in {DECISIONS}/")
    return out


DROPPED_IDEA = re.compile(r"(?mi)^Dropped idea 0*(\d+): *\S")


def idea_drop_problems(msg_file: str) -> list[str]:
    """An idea leaves one of two ways: decided, in the commit adding the record whose Replaces
    names it, or dropped, with `Dropped idea NN: <reason>` in the message. From the commit-msg
    hook, the one place the message is read; a merge brings in what its branch already said."""
    if merging_commits() or os.environ.get("GIT_REFLOG_ACTION", "").startswith("merge"):
        return []
    gone = [f for f in git("-c", "core.quotePath=false", "diff", "--cached", "--name-only", "--diff-filter=D",
                           "--no-renames").splitlines() if is_idea(f)]
    if not gone:
        return []
    msg = read_text(Path(msg_file), errors="replace")
    dropped = {int(m.group(1)) for m in DROPPED_IDEA.finditer(msg)}
    added = [f for f in git("-c", "core.quotePath=false", "diff", "--cached", "--name-only", "--diff-filter=A",
                            "--no-renames").splitlines() if is_record(f)]
    decided = {int(i[len(IDEA):]) for f in added for i, _ in replaces_ideas(read_record(f, git("show", f":{f}")))}
    # An idea that moved to another repo leaves with its move line.
    moved = moves_in(in_index(CHANGELOG, True))
    out = []
    for f in gone:
        if f in moved:
            continue
        num = f.rpartition("/")[2].split("-", 1)[0]
        if num.isdigit() and int(num) not in dropped | decided:
            out.append(f"{f} is deleted, neither decided nor dropped: add the record whose `## Replaces` "
                       f"names `idea {num} (<its last commit>)` in this commit, or say why it is dropped "
                       f"with a line `Dropped idea {num}: <reason>` in the message")
    return out


REC = "D-"
IDEA = "idea-"
# The log's header's two lines on versions, as the changelog carries them.
LOG_HEAD = (
    "This changelog follows Keep a Changelog (https://keepachangelog.com/en/1.1.0/), and versions "
    "are MILESTONE.FEATURE.PATCH, set by how much the product changed "
    "(`.jig/process/rules/rules-release.md`, Versioning).\n"
    "A breaking change is one that a reader taking the release must act on: a `**Breaking:**` line "
    "says what to change, and it doesn't set the version's level.\n")
LOG_SEED = "# Changelog\n\n" + LOG_HEAD + "\n## Unreleased\n"
LOG_STATUSES = ("Accepted", "Open", "Proposed")
RELEASE_HEADING = re.compile(r"^## (v\d+\.\d+(?:\.\d+)?) - (\d{4}-\d{2}-\d{2})( \[YANKED\])?[ \t]*$")
# A status belongs on the line under the heading, where it can change without renaming the entry.
HEADING_STATUS = re.compile(rf"(?i)(?:^(?:{'|'.join(DECISION_STATUSES)})\s*[:—–-]|[(\[]\s*(?:"
                            rf"{'|'.join(DECISION_STATUSES)})\b|(?:\s[—–-]|:)\s*(?:{'|'.join(DECISION_STATUSES)})"
                            rf"\s*$)")
RECORD_HEAD = re.compile(r"# (?:B-)?(\d+|\?)\. (.*\S)\s*$")
RECORD_FIELD = re.compile(r"- \*\*([A-Za-z' ]+):\*\*[ \t]*(.*?)[ \t]*$")
RECORD_SECTIONS = ("Context", "Decision", "Consequences", "Replaces")
IDEA_SECTIONS = ("Question", "What leans on it", "How it's settled")
# A record is one page at most: what can't be said in one is two decisions.
RECORD_LINES = 60
# `- **Status:** in force` or `superseded by 0142` (`?-<slug>` for a record the merge numbers).
RECORD_STATUS = re.compile(rf"in force|superseded by (\d{{4}}|\?-{SLUG})")
IDEA_STATUS = re.compile(r"open|proposed")
# What a record's Replaces names: an earlier record by number (or a job's by `?-<slug>`), or an
# idea by number with its last commit, where git keeps its text, or one the same job opened and
# decided by `idea ?-<slug>`, which `jig merge` numbers.
REPLACES_RECORD = re.compile(rf"(?<![\w?/.-])(?<!idea )(\d{{4}}|\?-{SLUG})(?![\w-])")
REPLACES_IDEA = re.compile(r"\bidea (\d+) \(([0-9a-f]{7,40})\)")
REPLACES_NEW_IDEA = re.compile(rf"\bidea \?-({SLUG})(?![\w-])")
# Where a rendered entry's own file is, on its heading line, so a reader names the record.
FILE_MARK = re.compile(r"[ \t]*<!-- jig:file (\S+) -->$")
RECORDS_JOIN = "## jig:records"


def record_id(path: str) -> str:
    """jig's id for the record or idea at PATH: D-0142, D-?<slug>, idea-03, idea-?<slug>."""
    name = path.rpartition("/")[2]
    if is_idea(path):
        num, slug = IDEA_FILE.fullmatch(name).groups()
        return f"{IDEA}?{slug}" if num == "new" else f"{IDEA}{num}"
    num, slug = RECORD_FILE.fullmatch(name).groups()
    return f"{REC}?{slug}" if num == "new" else f"{REC}{num}"


def ref_id(ref: str) -> str:
    """A record as a record names it (0142, ?-<slug>) as jig's id."""
    return f"{REC}?{ref[2:]}" if ref.startswith("?-") else f"{REC}{int(ref):04d}"


def file_cite(path: str, citing: str) -> str:
    """The pattern for a citation, in the file CITING, of the record or idea at PATH. A number
    makes its bare name its own. A `new-<slug>.md` can be any page's name, or the tail of one, so
    it is cited by its folder too, or by the relative link from CITING."""
    name = path.rpartition("/")[2]
    if not name.startswith("new-"):
        return re.escape(name)
    inside = rf"(?<![\w-]){re.escape(path.removeprefix(f'{DIR}/'))}"
    link = posixpath.relpath(path, citing.rpartition("/")[0] or ".")
    return rf"{inside}|(?<![\w./-])(?:\./)?{re.escape(link)}"


def norm_id(want: str) -> str:
    """What a person types for a record (142, 0142, D-142, D-0142, a path) as jig's id; an idea
    (idea-3, idea 3) alike. Anything else as given."""
    w = want.strip()
    if is_record(w) or is_idea(w):
        return record_id(w)
    if m := re.fullmatch(r"(?i)idea[- ]?0*(\d+)", w):
        return f"{IDEA}{int(m.group(1)):02d}"
    if m := re.fullmatch(r"(?:[A-Za-z][\w]*-)?0*(\d+)", w):
        return f"{REC}{int(m.group(1)):04d}"
    return w


def read_record(path: str, text: str) -> dict:
    """A record's or an idea's parts: heading number and title, its fields in order, its
    sections, and where its field list ends."""
    lines = text.splitlines()
    head = RECORD_HEAD.match(lines[0]) if lines else None
    fields: dict[str, str] = {}
    sections: dict[str, list[str]] = {}
    order: list[str] = []
    cur = None
    body_at = len(lines)
    for n, line in enumerate(lines[1:], 1):
        if line.startswith("## "):
            cur = line[3:].strip()
            order.append(cur)
            sections.setdefault(cur, [])
            body_at = min(body_at, n)
        elif cur is not None:
            sections[cur].append(line)
        elif m := RECORD_FIELD.match(line):
            fields.setdefault(m.group(1), m.group(2))
    return {"path": path, "num": head.group(1) if head else None, "title": head.group(2) if head else "",
            "fields": fields, "sections": {k: "\n".join(v).strip() for k, v in sections.items()},
            "order": order, "body_at": body_at, "text": text}


def status_of(rec: dict) -> str:
    return rec["fields"].get("Status", "")


def superseded_by(rec: dict) -> str | None:
    """The id of the record that superseded REC, from its status line."""
    m = RECORD_STATUS.fullmatch(status_of(rec))
    return ref_id(m.group(1)) if m and m.group(1) else None


def replaces_records(rec: dict) -> list[str]:
    """The ids of the records REC's Replaces names."""
    return [ref_id(m.group(1)) for m in REPLACES_RECORD.finditer(rec["sections"].get("Replaces", ""))]


def replaces_new_ideas(rec: dict) -> list[str]:
    """The slugs of the job-new ideas REC's Replaces names as `idea ?-<slug>`."""
    return [m.group(1) for m in REPLACES_NEW_IDEA.finditer(rec["sections"].get("Replaces", ""))]


def new_idea_held(slug: str, since: str) -> str:
    """The last commit since SINCE that held the job-new idea `new-<slug>.md`, or ''."""
    path = f"{IDEAS}/new-{slug}.md"
    c = git("rev-list", "-1", f"{since}..HEAD", "--", path) if since else ""
    if c and not exists_at(c, path):
        c = git("rev-parse", "--verify", "-q", f"{c}^")
    return c


def replaces_ideas(rec: dict) -> list[tuple[str, str]]:
    """(idea id, its last commit) for each idea REC's Replaces names."""
    return [(f"{IDEA}{int(m.group(1)):02d}", m.group(2))
            for m in REPLACES_IDEA.finditer(rec["sections"].get("Replaces", ""))]


def render_entry(path: str, rec: dict, supersedes: list[str], ident: str | None = None) -> str:
    """A record as the entry every log reader reads: `### <id> <title>`, a status line in the
    log's form, its Touches line, then its text a level down. IDENT names it instead of its
    file's id, for a staged record that has no number yet."""
    date = rec["fields"].get("Date", "")
    if is_idea(path):
        word = "Proposed" if status_of(rec).strip().lower() == "proposed" else "Open"
        status = f"{word} (idea, {date})."
    else:
        status = f"Accepted (record, {date})." + (f" Supersedes {', '.join(supersedes)}." if supersedes else "")
    out = [f"### {ident or record_id(path)} {rec['title']} <!-- jig:file {path} -->", status]
    if "Touches" in rec["fields"]:
        out.append(f"Touches: {rec['fields']['Touches']}")
    if "Labels" in rec["fields"]:
        out.append(f"(labels {rec['fields']['Labels']})".replace("(labels )", "(labels)"))
    body = rec["text"].splitlines()[rec["body_at"]:]
    out += ["", *[("##" + l) if l.startswith("## ") else l for l in body]]
    return "\n".join(out).rstrip() + "\n"


def number_of(path: str) -> int:
    """For sorting: a numbered record by its number, a job's after them all."""
    num = path.rpartition("/")[2].split("-", 1)[0]
    return int(num) if num.isdigit() else 10 ** 9


def records_log(changelog: str, files: dict[str, str]) -> str:
    """The one text every reader of decisions reads: CHANGELOG.md, then each decision record as an
    entry, then the ideas' join and each idea. FILES maps each record's path to its text."""
    recs = {p: read_record(p, t) for p, t in files.items() if is_record(p) or is_idea(p)}
    sups: dict[str, list[str]] = {}
    for p, r in recs.items():
        if is_record(p) and (by := superseded_by(r)):
            sups.setdefault(by, []).append(record_id(p))
    # A superseded record is deleted, so the record whose Replaces names one the folder no
    # longer holds superseded it: the latest such record, as a later one could only amend it.
    held = {record_id(p) for p in recs if is_record(p)}
    gone: dict[str, str] = {}
    for p in sorted((p for p in recs if is_record(p)), key=lambda p: (number_of(p), p)):
        for rid in replaces_records(recs[p]):
            if rid not in held:
                gone[rid] = record_id(p)
    for rid, by in gone.items():
        sups.setdefault(by, []).append(rid)
    order = sorted(recs, key=lambda p: (is_idea(p), number_of(p), p))
    decisions = [render_entry(p, recs[p], sups.get(record_id(p), [])) for p in order if is_record(p)]
    ideas = [render_entry(p, recs[p], []) for p in order if is_idea(p)]
    out = changelog.rstrip("\n")
    if decisions:
        out += f"\n\n{RECORDS_JOIN}\n\n" + "\n".join(decisions)
    if ideas:
        out += f"\n\n{IDEAS_JOIN}\n\n" + "\n".join(ideas)
    return out + "\n" if out else ""


def record_paths_at(rev: str, cwd: "str | Path | None" = None) -> list[str]:
    kw = {"cwd": str(cwd)} if cwd else {}
    return [f for f in git("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", rev, "--",
                           f"{DECISIONS}/", f"{IDEAS}/", **kw).splitlines() if is_record(f) or is_idea(f)]


def records_at(rev: str, cwd: "str | Path | None" = None) -> dict[str, str]:
    """Every record and idea at REV, path to text."""
    return blobs_at(rev, record_paths_at(rev, cwd), cwd)


def record_files_in(root: Path) -> dict[str, str]:
    """Every record and idea in the checkout at ROOT, as its working tree has them."""
    out = {}
    for d in (DECISIONS, IDEAS):
        for f in sorted((root / d).glob("*.md")) if (root / d).is_dir() else []:
            rel = f"{d}/{f.name}"
            if is_record(rel) or is_idea(rel):
                out[rel] = read_text(f, errors="replace")
    return out


def records_staged(staged: bool) -> dict[str, str]:
    """Every record and idea in the change being judged: the index, or the working tree."""
    if not staged:
        return record_files_in(Path("."))
    paths = [f for f in git("-c", "core.quotePath=false", "ls-files", "--", f"{DECISIONS}/", f"{IDEAS}/").splitlines()
             if is_record(f) or is_idea(f)]
    return blobs_at(":", paths)


def placeholder_re(prefix: str = REC) -> str:
    """A job's id for a record not numbered yet, `D-?store-ro`: numbered by `jig merge`."""
    return rf"{re.escape(prefix)}\?{SLUG}"


def released_lines(text: str) -> set[int]:
    """The 0-based numbers of the lines inside a release section of a log, its heading included."""
    out, inside = set(), False
    for n, line in enumerate(text.splitlines()):
        if line.startswith("## "):
            inside = bool(RELEASE_HEADING.match(line))
        if inside:
            out.add(n)
    return out


def log_id_re() -> str:
    return rf"(?:{re.escape(REC)}\d+|{placeholder_re(REC)}|{re.escape(IDEA)}\d+|{placeholder_re(IDEA)})"


def log_entries(text: str) -> list[dict]:
    """The log's entries in order, records then ideas: id, title, section (the records' join,
    or IDEAS), the status line, the record's file, its line there, and the entry's text."""
    head = re.compile(rf"^### ({log_id_re()})(?![\w?-])[ \t]*(.*?)[ \t]*$")
    out: list[dict] = []
    section = ""
    lines = text.splitlines()
    for n, line in enumerate(lines):
        if line.startswith("## "):
            m = RELEASE_HEADING.match(line)
            section = IDEAS if line == IDEAS_JOIN else (m.group(1) if m else line[3:].strip())
        if line.startswith(("## ", "### ")) and out and out[-1]["end"] is None:
            out[-1]["end"] = n
        m = head.match(line)
        if m:
            title, path = m.group(2), None
            if fm := FILE_MARK.search(title):
                title, path = title[:fm.start()], fm.group(1)
            status = next((l.strip() for l in lines[n + 1:] if l.strip()), "")
            if status.startswith("#"):
                status = ""
            out.append({"id": m.group(1), "title": title, "section": section, "status": status,
                        "line": 1, "file": path or (IDEAS if section == IDEAS else LOG),
                        "start": n, "end": None})
    for e in out:
        e["block"] = "\n".join(lines[e["start"]:e["end"] if e["end"] is not None else len(lines)]).rstrip()
        # The heading as a reader prints it: the file mark is jig's, not the record's.
        e["block"] = FILE_MARK.sub("", e["block"].split("\n", 1)[0]) + e["block"][len(e["block"].split("\n", 1)[0]):]
    return out


# Where the ideas begin in the log's text: an entry after it reads as section IDEAS.
IDEAS_JOIN = f"## {IDEAS}"


def idea_entries(text: str) -> list[dict]:
    """The ideas in a log's text."""
    return [e for e in log_entries(text) if e["section"] == IDEAS]


def read_entries_text(root: Path) -> str:
    """This checkout's log: its changelog, records and ideas."""
    cl = (root / CHANGELOG)
    return records_log(read_text(cl, errors="replace") if cl.is_file() else "", record_files_in(root))


def entries_at(rev: str, cwd: "str | Path | None" = None) -> str:
    """The log at REV: its changelog, records and ideas."""
    return records_log(show_at(rev, CHANGELOG, cwd), records_at(rev, cwd))


def entries_staged(staged: bool) -> str:
    """The log as the change being judged has it."""
    return records_log(in_index(CHANGELOG, staged), records_staged(staged))


def status_parts(status: str) -> tuple[str, str, str, list[str]] | None:
    """(status, who, date, superseded ids) from `Accepted (the owner, 2026-11-10). Supersedes D-007.`
    Who is any text before the last date: `Proposed (runtime team, from the 2026-10-27 research,
    2026-10-27).`"""
    ids = log_id_re()
    m = re.fullmatch(rf"({'|'.join(LOG_STATUSES)}) \((?:(.+), )?(\d{{4}}-\d{{2}}-\d{{2}})\)\."
                     rf"(?: Supersedes ({ids}(?:,? (?:and )?{ids})*)\.)?", status)
    if not m:
        return None
    return m.group(1), (m.group(2) or "").strip(), m.group(3), re.findall(ids, m.group(4) or "")


def release_sections(text: str) -> dict[str, tuple[str, bool, list[str]]]:
    """Each release section: version → (date, yanked, its lines up to the next section)."""
    out: dict[str, tuple[str, bool, list[str]]] = {}
    cur = None
    for line in text.splitlines():
        if line.startswith("## "):
            m = RELEASE_HEADING.match(line)
            cur = m.group(1) if m else None
            if m:
                out[cur] = (m.group(2), bool(m.group(3)), [])
            continue
        if cur:
            out[cur][2].append(line)
    return out


def file_kind(path: str) -> str | None:
    """Which record or ledger PATH is, by its folder and name; None for any other file."""
    if is_record(path):
        return "decision"
    if is_idea(path):
        return "idea"
    if is_workaround(path):
        return "workaround"
    return None


# Each kind's fields, sections and status, as its template has them.
KIND_SHAPES = {
    "decision": (("Date", "Status", "Touches"), RECORD_SECTIONS, RECORD_STATUS,
                 "`in force` or `superseded by NNNN`"),
    "idea": (("Date", "Status", "Touches"), IDEA_SECTIONS, IDEA_STATUS, "`open` or `proposed`"),
    "workaround": (("Date", "Status", "Where"), ("Context", "Patch", "Consequences", "Alternative rejected"),
                   re.compile(r"in force"), "`in force`"),
}


def record_shape(path: str, text: str, branch_side: bool) -> list[str]:
    """What a record or a ledger item must hold: its heading, numbered as its file is, each field
    and section of its template; a decision record is one page at most where a job writes it."""
    kind = file_kind(path)
    rec = read_record(path, text)
    name = path.rpartition("/")[2]
    num = name.split("-", 1)[0]
    fields, sections, status_re, statuses = KIND_SHAPES[kind]
    tpl = f"{TEMPLATES}/{kind}.md"
    out = []
    if rec["num"] is None:
        out.append(f"M2 {path}: its first line is `# {'?' if num == 'new' else num}. <title>` ({tpl})")
    elif rec["num"].lstrip("0") != ("?" if num == "new" else num).lstrip("0"):
        out.append(f"M2 {path}: its heading is numbered {rec['num']}, its file {num}: one number")
    elif HEADING_STATUS.search(rec["title"]):
        out.append(f"M2 {path}: the heading is the number and title only; the status is its own field")
    for f in fields:
        if f not in rec["fields"]:
            out.append(f"M2 {path} has no `- **{f}:**` field ({tpl})")
    date = rec["fields"].get("Date", "")
    if "Date" in rec["fields"] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        out.append(f"M2 {path}: its Date is YYYY-MM-DD, not `{date}`")
    status = status_of(rec)
    if "Status" in rec["fields"] and not status_re.fullmatch(status):
        out.append(f"M2 {path}: its Status is {statuses}, not `{status}`")
    for sec in sections:
        if sec not in rec["sections"]:
            out.append(f"M2 {path} has no `## {sec}` section ({tpl})")
        elif not rec["sections"][sec]:
            out.append(f"M2 {path}: its `## {sec}` is empty" + (": write `nothing` when it replaces nothing"
                                                               if sec == "Replaces" else ""))
    if branch_side and kind == "decision" and len(text.splitlines()) > RECORD_LINES:
        out.append(f"M2 {path} is {len(text.splitlines())} lines: a record is one page at most "
                   f"({RECORD_LINES} lines); what needs more is two decisions")
    return out


def but_status(text: str) -> list[str]:
    """A record's lines but its status line: what never changes once it is committed."""
    return [l for l in text.splitlines() if not RECORD_FIELD.match(l) or RECORD_FIELD.match(l).group(1) != "Status"]


def decisions_index(files: dict[str, str]) -> str:
    """The decisions folder's README: one row per numbered record, its status, and the records
    that amend it (name it under Replaces without superseding it). `jig merge` writes it."""
    recs = {p: read_record(p, t) for p, t in sorted(files.items()) if is_record(p) and record_id(p)[len(REC):].isdigit()}
    amends: dict[str, list[str]] = {}
    for p, r in recs.items():
        for rid in replaces_records(r):
            old = next((q for q in recs if record_id(q) == rid), None)
            if old and superseded_by(recs[old]) != record_id(p):
                amends.setdefault(rid, []).append(record_id(p)[len(REC):])
    rows = []
    for p, r in recs.items():
        num = record_id(p)[len(REC):]
        status = status_of(r) + (f", amended by {' and '.join(amends[record_id(p)])}"
                                     if record_id(p) in amends and not superseded_by(r) else "")
        title = r["title"].replace("|", "\\|")
        rows.append(f"| [{num}]({p.rpartition('/')[2]}) | {title} | {r['fields'].get('Date', '')} | {status} |")
    return ("# Decision records\n\nOne record per decision in force: written once, changed only on its "
            "status line, and deleted once a later record replaces it; git keeps its text. `jig merge` "
            "writes this index; nobody edits it.\n\n"
            "| Record | Title | Date | Status |\n|---|---|---|---|\n" + "".join(r + "\n" for r in rows))


def records_in_history() -> set[str]:
    """The id of every numbered record the decisions folder held in HEAD's history, or holds in
    the index or a merge in progress: where a deleted record's text is."""
    names = names_in_history(DECISIONS, ["HEAD", *merging_commits()])
    return {record_id(f) for f in names if is_record(f) and not f.rpartition("/")[2].startswith("new-")}


def record_rules(trunk: str, staged: bool, trunk_side: bool = False) -> list[str]:
    """M2 for records and ideas: a record is deleted only once a later record replaces it (the
    change adding that record, or one after the old record's status named it), or as it moves
    to another repo with its move line; never edited but on its status line; a record or idea added or changed holds its template's fields and sections; a
    supersedes link runs both ways, from the old record's status to the new one's Replaces; on
    trunk every record is numbered; the README is jig's."""
    since = since_trunk(trunk)
    old, new = records_at(since), records_staged(staged)
    out: list[str] = []
    # A record leaves once a later record replaces it, or by moving: the change's move line in the
    # changelog names that one.
    moving = moves_in(in_index(CHANGELOG, staged))
    recs = {p: read_record(p, t) for p, t in new.items() if is_record(p)}
    ever: list[set[str]] = []

    def replaced_by(p: str) -> str | None:
        """The record that replaces P, which leaves with it: one this change adds whose Replaces
        names P, or the one P's status names, on disk or in git's history. M2 checked that status
        when it was written, so a chain leaves in one commit, its successors deleted too."""
        me = record_id(p)
        if (was := superseded_by(read_record(p, old[p]))) and "?" not in was:
            if was in {record_id(q) for q in recs}:
                return was
            if not ever:
                ever.append(records_in_history())
            if was in ever[0]:
                return was
        return next((record_id(q) for q, r in recs.items() if me in replaces_records(r) and q not in old), None)
    for p in sorted(set(old) | set(new)):
        o, n = old.get(p), new.get(p)
        if o == n:
            continue
        if n is None:
            if is_record(p) and p not in moving and not replaced_by(p):
                out.append(f"M2 {p}: a decision record is deleted only once a later record replaces it: "
                           f"add the record whose `## Replaces` names {record_id(p)[len(REC):]} in the same "
                           f"commit, and git keeps this one. One moving to another repo leaves with "
                           f"`- {record_id(p)}: moved to <repo>/<its path there>.` in {CHANGELOG} under "
                           f"## Unreleased ### Removed")
            continue
        if o is not None and is_record(p) and but_status(o) != but_status(n):
            out.append(f"M2 {p}: a record is never edited but on its `- **Status:**` line; a change "
                       f"of mind is a new record whose Replaces names it")
            continue
        out += record_shape(p, n, not trunk_side)
        if trunk_side and "?" in record_id(p):
            in_job = "goes in a job, as `new-<slug>.md`, and its `jig merge` numbers it"
            if merging_commits():
                how = "`jig merge --number` numbers what this merge brings in"
            elif load_meta(trunk) is not None:
                how = f"it {in_job}"
            else:
                how = f"`jig staging resolve` on {trunk} numbers the records it writes; one written by hand {in_job}"
            out.append(f"M2 {p} isn't numbered, and {trunk} takes numbers only: {how}")
    by_id = {record_id(p): p for p in recs}
    for p, r in recs.items():
        if old.get(p) == new[p]:
            continue
        me = record_id(p)
        was = superseded_by(read_record(p, old[p])) if p in old else None
        if (by := superseded_by(r)) and by != was:
            if by == me:
                out.append(f"M2 {p} is superseded by itself")
            elif by not in by_id:
                out.append(f"M2 {p} is superseded by {by[len(REC):]}, which has no record in {DECISIONS}/")
            elif me not in replaces_records(recs[by_id[by]]):
                out.append(f"M2 {p} is superseded by {by[len(REC):]}, whose `## Replaces` doesn't name "
                           f"{me[len(REC):]}: the later record says what it replaces")
            elif "?" not in by and "?" not in me and number_of(by_id[by]) <= number_of(p):
                out.append(f"M2 {p} is superseded by {by[len(REC):]}, an earlier record: a record is "
                           f"replaced by a later one")
        if p in old:
            continue
        for rid in replaces_records(r):
            if rid == me:
                out.append(f"M2 {p} replaces itself")
            elif rid not in by_id and rid in moving:
                # Moved away, its home is the other repo now: a change to it is that repo's.
                out.append(f"M2 {p} replaces {rid[len(REC):]}, which the changelog moved to {moving[rid]}: "
                           f"its home is there now, so a change to it is that repo's")
            elif rid not in by_id:
                # A superseded record is deleted, and git keeps it: Replaces may name one the folder
                # held once, never a number it has not.
                if not ever:
                    ever.append(records_in_history())
                if rid not in ever[0]:
                    out.append(f"M2 {p} replaces {rid[len(REC):]}, which {DECISIONS}/ has never held")
        for slug in replaces_new_ideas(r):
            if f"{IDEAS}/new-{slug}.md" in new:
                out.append(f"M2 {p} replaces idea ?-{slug}, which {IDEAS}/new-{slug}.md still holds: an "
                           f"idea decided leaves in the commit adding the record that replaces it")
            elif not new_idea_held(slug, since):
                out.append(f"M2 {p} replaces idea ?-{slug}, which no commit of this job held as "
                           f"{IDEAS}/new-{slug}.md: name an idea of trunk's as `idea NN (<its last commit>)`")
        for iid, commit in replaces_ideas(r):
            num = iid[len(IDEA):]
            ideas = [f.rpartition("/")[2] for f in record_paths_at(commit) if is_idea(f)]
            nums = [int(n.split("-")[0]) for n in ideas if n.split("-")[0].isdigit()]
            # An idea a job opened and decided reaches trunk only in the record: `jig merge` gave
            # it a number past its commit's ideas, and that commit holds it as `new-<slug>.md`.
            if int(num) not in nums and not (any(n.startswith("new-") for n in ideas)
                                             and int(num) > max(nums, default=0)):
                out.append(f"M2 {p} replaces idea {int(num)} ({commit}), which that commit doesn't hold: "
                           f"name its last commit, where git keeps its text")
    # Stripped on every side: git hands back the staged and the trunk text stripped, and the work
    # tree's file ends with its newline, so an index jig wrote reads the same staged or not.
    idx_new = in_index(DECISIONS_INDEX, staged).strip()
    if idx_new != at_rev(since, DECISIONS_INDEX).strip() and idx_new and idx_new != decisions_index(new).strip():
        out.append(f"M2 {DECISIONS_INDEX} is written by `jig merge` from the records: nobody edits it")
    return out


def replaced(e: dict) -> list[str]:
    """The ids entry E supersedes once it is accepted: a proposed one names what it would replace,
    and retires nothing until it is accepted."""
    parts = status_parts(e["status"])
    return parts[3] if parts and parts[0] == "Accepted" else []


# Where a record or an idea went when it left for another repo, under ## Unreleased ### Removed:
# `- D-0040: moved to <repo>/.jig/product/decisions/0016-<slug>.md.`
MOVE_LINE = re.compile(r"^- `?(?P<what>[^`\s][^`]*?)`?: moved to `?(?P<to>[\w.-]+/[^`]+?)`?\.?$")


def move_key(what: str) -> str:
    """How a moved record or idea is looked up: by its number, as R6 counts it (D-7 is D-0007),
    whether named by its id or its file, whose slug may differ."""
    p = what.strip()
    name = p.rpartition("/")[2]
    if is_record(p) and (m := RECORD_FILE.fullmatch(name)) and m.group(1) != "new":
        return f"{REC}{int(m.group(1))}"
    if is_idea(p) and (m := IDEA_FILE.fullmatch(name)) and m.group(1) != "new":
        return f"{IDEA}{int(m.group(1))}"
    m = re.fullmatch(r"([A-Za-z][\w]*-)0*(\d+)", p)
    return f"{m.group(1)}{int(m.group(2))}" if m else p


class Moves(dict):
    """moves_in's map, looked up by move_key, so D-007 finds the line written `- D-7: …`."""
    def __getitem__(self, k): return super().__getitem__(move_key(k))
    def __contains__(self, k): return super().__contains__(move_key(k))
    def get(self, k, default=None): return super().get(move_key(k), default)


def moves_in(text: str) -> Moves:
    """Every move line in log TEXT under ### Removed of ## Unreleased or a release, as {moved id:
    where it went}. A released section's lines are frozen, so the map needs no history."""
    out, held, group = Moves(), False, ""
    for line in text.splitlines():
        if line.startswith("## "):
            held, group = line[3:].strip() == "Unreleased" or bool(RELEASE_HEADING.match(line)), ""
        elif line.startswith("### "):
            group = line[4:].strip()
        elif held and group == "Removed" and (m := MOVE_LINE.match(line.rstrip())):
            out[move_key(m.group("what"))] = m.group("to").strip()
    return out


def id_number(eid: str, prefix: str = REC) -> int | None:
    m = re.fullmatch(rf"{re.escape(prefix)}(\d+)", eid)
    return int(m.group(1)) if m else None


def frozen_problems(old: str, new: str, trunk: str, only: set[str] | None = None) -> list[str]:
    """A released section of the changelog is what that version told its readers: frozen. A
    commit may only add ` [YANKED]` to a release heading with one line under it saying why.
    ONLY: judge those releases alone."""
    out: list[str] = []
    after = release_sections(new)
    for version, (day, yanked, body) in release_sections(old).items():
        if only is not None and version not in only:
            continue
        if version not in after:
            out.append(f"{CHANGELOG}: release {version} is gone; a released section is never edited or removed")
            continue
        day2, yanked2, body2 = after[version]
        was, now = trimmed(body), trimmed(body2)
        if yanked2 and not yanked and now and not now[0].startswith("#"):
            now = trimmed(now[1:])
        if day2 != day or (yanked and not yanked2) or was != now:
            out.append(f"{CHANGELOG}: release {version} is frozen on {trunk}: a release's change lines "
                       f"stay, and only ` [YANKED]` and its one line may be added to a release")
    return out


def only_grows(old: str, new: str) -> bool:
    """Whether NEW keeps every line of OLD: a job adds to the changelog, never rewrites it."""
    ops = difflib.SequenceMatcher(None, old.splitlines(), new.splitlines(), autojunk=False).get_opcodes()
    return not any(tag in ("replace", "delete") for tag, *_ in ops)


def log_rules(trunk: str, staged: bool, trunk_side: bool = False) -> list[str]:
    """M2 and the changelog's released sections, in every repo, whenever a change touches the
    changelog, a record or an idea. On trunk a record is numbered: a new-<slug>.md that got there
    would be released as one."""
    since = since_trunk(trunk)
    new, old = in_index(CHANGELOG, staged), at_rev(since, CHANGELOG)
    # A branch can hold trunk commits its local trunk lacks (made from origin's, or pulled):
    # a release HEAD has beyond the merge base is trunk's too, and frozen.
    head = at_rev("HEAD", CHANGELOG) if since != "HEAD" else old
    beyond = set(release_sections(head)) - set(release_sections(old))
    out: list[str] = []
    if (old or head) and not new:
        out.append(f"{CHANGELOG} is the repo's changelog: it is never deleted")
    elif new:
        out += frozen_problems(old, new, trunk) if old else []
        out += frozen_problems(head, new, trunk, only=beyond) if beyond else []
    out += record_rules(trunk, staged, trunk_side)
    out += touches_problems(entries_at(since), entries_staged(staged), trunk, staged)
    return out


# The folders whose files a job names `new-<slug>.md`, each numbered by `jig merge`: the folder,
# the width of its numbers, and the id prefix that names one.
NUMBERED = ((DECISIONS, 4, REC), (IDEAS, 2, IDEA), (WORKAROUNDS, 2, "workaround-"))


def removed_entry(want: str, rev: str = "HEAD",
                  cwd: str | None = None) -> tuple[str, dict, dict | None] | None:
    """An idea or record its folder no longer has: the last commit of REV's history that held
    it, the entry as it stood there, and the record whose Replaces names it in the commit that
    deleted it: the record that decided the idea, or superseded the record. A record that moved
    to another repo has none."""
    idea = want.startswith(IDEA)
    if not (idea or want.startswith(REC)) or "?" in want:
        return None
    num = int(want[len(IDEA if idea else REC):])
    for c in git("log", "-m", "--first-parent", "--format=%H", rev, "--",
                 f":(glob){IDEAS if idea else DECISIONS}/*.md", cwd=cwd).splitlines():
        here = log_entries(entries_at(c, cwd))
        if any(e["id"] == want for e in here):
            return c, next(e for e in here if e["id"] == want), None
        had = next((e for e in log_entries(entries_at(f"{c}^", cwd)) if e["id"] == want), None)
        if had:
            by = next((e for e in here if e["section"] != IDEAS
                       and (want in replaced(e) if not idea else
                            any(int(m.group(1)) == num for m in REPLACES_IDEA.finditer(e["block"])))), None)
            return git("rev-parse", f"{c}^", cwd=cwd), had, by
    return None


def holds_now(want: str, text: str, rev: str | None = None,
              cwd: str | None = None) -> str | None:
    """The entry in log TEXT that holds in place of WANT: each accepted supersedes link
    followed forward, and with REV, through git where TEXT no longer has a link's entry. A
    chain that ends at a move gives the move's pointer, `<repo>/<path> § <id>`."""
    chain = hold_chain(want, text, rev, cwd)
    have = {e["id"] for e in log_entries(text)}
    return chain[-1] if len(chain) > 1 and (chain[-1] in have or "/" in chain[-1]) else None


def hold_chain(want: str, text: str, rev: str | None = None,
               cwd: str | None = None) -> list[str]:
    """WANT and each id that superseded it in turn, oldest first, as holds_now walks them, and
    last the pointer of the move that took the final one to a pararepo, if one did."""
    entries = log_entries(text)
    have = {e["id"] for e in entries}
    by = {s: e["id"] for e in entries for s in replaced(e)}
    moves = moves_in(text)
    chain = [want]
    while True:
        cur = chain[-1]
        if cur not in have and cur in moves:
            chain.append(moves[cur])
            break
        if cur in by:
            nxt = by[cur]
        elif rev and cur not in have and (found := removed_entry(cur, rev, cwd)) and found[2]:
            nxt = found[2]["id"]
        else:
            break
        if nxt in chain:
            break
        chain.append(nxt)
    return chain


def record_text(root: Path, e: dict) -> str:
    """An entry's record as its file has it, the rendered entry where the file can't be read."""
    f = root / e["file"]
    return read_text(f, errors="replace").rstrip("\n") if (is_record(e["file"]) or is_idea(e["file"])) and f.is_file() else e["block"]


def cmd_decision(root: Path, args) -> int:
    """Print a decision record and its supersedes chain. A record or idea its folder no longer
    has is read from git, with the record that superseded or decided it."""
    if args.page:
        return decisions_on_page(root, args.page)
    if not args.id:
        die("usage: jig decision <number> [--peers], or jig decision --page <page>", 2)
    if args.peers:
        return cmd_peers(root, args)
    text = read_entries_text(root)
    entries = log_entries(text)
    by_id = {e["id"]: e for e in entries}
    want = norm_id(args.id)
    if want not in by_id:
        found = removed_entry(want)
        if not found and shallow():
            die(f"no record {args.id} in {DECISIONS}/ or idea in {IDEAS}/, and this clone is shallow: "
                f"its text may be in the history it lacks (`git fetch --unshallow`)", 1)
        if not found:
            die(f"no record {args.id} in {DECISIONS}/, and no idea in {IDEAS}/ or its history", 1)
        commit, e, by = found
        print(git("show", f"{commit}:{e['file']}").rstrip("\n") if e["file"] != IDEAS else e["block"])
        # The first release holding it says which version first shipped it.
        tag = next((t for t in git("tag", "--contains", commit, "--sort=v:refname").splitlines()
                    if t.startswith("v") and VERSION.match(t[1:])), None)
        kind = "an idea" if want.startswith(IDEA) else "a record"
        print(f"\n{want} was {kind}; it stood last at {commit[:7]}, in {e['file']}"
              + (f", released in {tag}." if tag else "."))
        if by:
            print(f"  {'decided' if want.startswith(IDEA) else 'superseded'} by {by['id']} {by['title']}: "
                  f"`jig decision {by['id']}` reads it.")
        if ptr := moves_in(text).get(want):
            print(f"  {want} moved to {ptr}.")
        return 0
    sups = {e["id"]: (status_parts(e["status"]) or ("", "", "", []))[3] for e in entries}
    later = {old: e["id"] for e in entries for old in replaced(e)}
    chain, cur = [], want
    while cur in by_id and cur not in chain:
        chain.insert(0, cur)
        cur = next((s for s in sups.get(cur, []) if s in by_id), None)
    cur = later.get(want)
    while cur and cur not in chain:
        chain.append(cur)
        cur = later.get(cur)
    e = by_id[want]
    print(record_text(root, e))
    if e["section"] == IDEAS:
        print(f"\n{want} is an idea in {e['file']}: not decided yet.")
    if len(chain) > 1:
        print("\nChain, oldest first:")
        for i in chain:
            mark = "  ← this one" if i == want else ""
            print(f"  {i} {by_id[i]['title']} ({by_id[i]['file']}){mark}")
    if want in later:
        last = chain[-1]
        print(f"\n{want} is superseded by {later[want]}; what holds now is {last} {by_id[last]['title']}.")
    elif (by := superseded_by(read_record(e["file"], read_text(root / e["file"])))
          if is_record(e["file"]) and (root / e["file"]).exists() else None) and by not in by_id:
        # Its successor left this repo: the chain ends at the move line naming where it went.
        print(f"\n{want} is superseded by {by}, which this repo no longer holds.")
        if ptr := moves_in(text).get(by):
            print(f"  {by} moved to {ptr}.")
    return 0


def changed_decisions(root: Path, rng: str) -> set[str]:
    """Each decision id whose entry in the log RNG adds, removes or edits, and each one such an
    entry supersedes. The one place a branch's decisions are read: where they live may move,
    the question doesn't."""
    out = edited_decisions(root, rng)
    now = {e["id"]: e for e in log_entries(entries_at(rng.partition('..')[2].lstrip('.') or 'HEAD', root))}
    # What changes an accepted entry is a new one that supersedes and removes it: the old id is news too.
    return out | {s for i in out if i in now for s in (status_parts(now[i]["status"]) or ("", "", "", []))[3]}


def edited_decisions(root: Path, rng: str) -> set[str]:
    """Each decision id whose entry in the log RNG adds, removes or edits."""
    left, _, right = rng.partition("...") if "..." in rng else rng.partition("..")
    if "..." in rng:
        left = git("merge-base", left, right or "HEAD", cwd=str(root)) or left
    def entries(rev: str) -> dict[str, dict]:
        return {e["id"]: e for e in log_entries(entries_at(rev, root))}
    was, now = entries(left), entries(right or "HEAD")
    return {i for i in {*was, *now} if (was.get(i) or {}).get("block") != (now.get(i) or {}).get("block")}


def decision_id(cell: str) -> str:
    """D-2 and D-002 are one decision: the number counts, as R6 counts it."""
    return re.sub(r"\d+", lambda m: str(int(m.group())), cell.strip())
