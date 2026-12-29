"""Workarounds, ideas and the changelog's released sections."""
from __future__ import annotations

import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

from jig.base.paths import DIR, GLOSSARY, IDEAS, SLUG, TEMPLATES, WORKAROUNDS
from jig.base.git import at_rev, die, git, in_index, since_trunk
from jig.board.board import Board
from jig.family.family import load_meta
from jig.systems.owners import TOOL_EXT, trunk_endings
from jig.pages.glossary import glossary_terms, label_fold, label_problems, split_labels
from jig.roadmap.states import family
from jig.decisions.records import (
    entries_at, entries_staged, idea_entries, log_entries, read_entries_text, read_record,
    record_shape)
from jig.decisions.touches import META_KEY, entry_touches, peer_logs

WORKAROUND_MARK = re.compile(r"(?:.*(?:#|//|/\*)|\s*\*)\s*WORKAROUND:")
WORKAROUND_FILE = re.compile(rf"(\d{{2,}}|new)-({SLUG})\.md")


def is_workaround(path: str) -> bool:
    d, _, name = path.rpartition("/")
    return d == WORKAROUNDS and bool(WORKAROUND_FILE.fullmatch(name))


def workaround_where(text: str) -> str:
    """The file a workaround record's `- **Where:**` names: its first path, a line number or the
    comment after it left off."""
    where = read_record("", text)["fields"].get("Where", "")
    m = re.search(r"`?([^`\s,;:]+)", where)
    return m.group(1) if m else ""


def workaround_counts(files: dict[str, str]) -> Counter:
    """How many WORKAROUND: comments each code file in FILES holds."""
    return Counter({f: sum(1 for l in t.split("\n") if WORKAROUND_MARK.match(l)) for f, t in files.items()})


def workaround_rules(trunk: str, staged: bool, guarded: list[str]) -> list[str]:
    """R7: in each code file, the WORKAROUND: comments a change adds or removes match the
    workaround records it adds or deletes naming that file. A comment needs its record, and a
    record is deleted only in the commit removing its comment. Counted per file, net, so a
    comment only moved within its file is neither."""
    # The hook judges commit by commit: the comment and its record move together in one commit.
    # `jig rules` on the tree judges the whole branch from where it left trunk, so a commit that
    # skipped the hook is still caught.
    if not git("rev-parse", "-q", "--verify", "HEAD"):
        since, changed = since_trunk(trunk), guarded
    else:
        since = "HEAD" if staged else since_trunk(trunk)
        changed = git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", since,
                      *(["--cached"] if staged else [])).splitlines()
    ends = (*trunk_endings(trunk), *TOOL_EXT) if changed else ()
    code = [p for p in changed if (p.endswith(ends) or Path(p).name == "Kconfig") and p != f"{DIR}/jig.py"]
    recs = [p for p in changed if is_workaround(p)]
    if not code and not recs:
        return []
    before = {p: at_rev(since, p) for p in recs}
    after = {p: in_index(p, staged) for p in recs}
    named = Counter()
    for p in recs:
        if before[p] and not after[p]:
            named[workaround_where(before[p])] -= 1
        elif after[p] and not before[p]:
            named[workaround_where(after[p])] += 1
    files = sorted(set(code) | {f for f in named if f})
    was = workaround_counts({f: at_rev(since, f) for f in files})
    now = workaround_counts({f: in_index(f, staged) for f in files})
    out = [x for p in recs if after[p] and after[p] != before[p] for x in record_shape(p, after[p], True)]
    for f in files:
        delta = now[f] - was[f]
        if delta == named[f]:
            continue
        if delta > named[f] and delta > 0:
            out.append(f"R7 {f}: this change adds a WORKAROUND: comment with no record: add "
                       f"{WORKAROUNDS}/new-<slug>.md from {TEMPLATES}/workaround.md, its `- **Where:**` naming {f}")
        elif delta > named[f]:
            out.append(f"R7 {f}: a workaround record naming it is deleted, but its WORKAROUND: "
                       f"comment stays: a record leaves only with the comment it records")
        elif delta < 0:
            out.append(f"R7 {f}: this change removes a WORKAROUND: comment: delete its record in "
                       f"{WORKAROUNDS}/ in the same commit")
        else:
            out.append(f"R7 {f}: a workaround record added names it, but the change adds no "
                       f"WORKAROUND: comment there: the record goes in the commit adding the comment")
    return out


def idea_labels(e: dict) -> list[tuple[int, list[str]]]:
    """Each `(labels …)` line of idea E, a line of its own after its status line, with its line
    number in its file."""
    out, lines = [], e["block"].splitlines()
    status = next((k for k in range(1, len(lines)) if lines[k].strip()), len(lines))
    for k in range(status + 1, len(lines)):
        rest, labels = split_labels(lines[k].strip())
        if labels is not None and not rest:
            out.append((e["line"] + k, labels))
    return out


def idea_glossary(staged: bool | None = None) -> tuple[str | None, str]:
    """The glossary an idea's labels name terms of, and its name as a refusal says it: the
    metarepo's in a family that plans from its roadmap, this repo's own otherwise, as the change being committed has it (STAGED), or as
    trunk has it when None."""
    fam = family()
    if fam.reads_meta:
        return fam.glossary, fam.glossary_name
    if staged is None:
        return fam.glossary, GLOSSARY
    return in_index(GLOSSARY, staged) or None, GLOSSARY


def idea_state(e: dict) -> str:
    """An idea's status and date as `jig ideas` shows them: `open, 2026-11-24`."""
    m = re.match(r"(\w+) \(.*?(\d{4}-\d{2}-\d{2})\)", e["status"])
    return f"{m.group(1).lower()}, {m.group(2)}" if m else e["status"]


def cmd_ideas(root: Path, args) -> int:
    """`jig ideas [--label L]…`: the research list. Each idea with its id, title, status, labels
    and the pages it touches; in a metarepo each registered pararepo's too, read on its trunk as
    peers are, named by repo. --label keeps those carrying it, any case and spacing."""
    trunk = Board.load(root).trunk
    glossary, _ = idea_glossary()
    want = None
    fam = family()
    if args.label and fam.reads_meta and fam.meta_loc is None:
        die(f"--label: {fam.meta_name or 'the metarepo'} isn't reachable here (`jig repos`), so the glossary "
            "labels name terms of can't be read")
    if args.label:
        if bad := sorted(v for v in args.label if label_problems([v], glossary, "")):
            terms = glossary_terms(glossary or "")
            die(f"--label {', '.join(bad)}: no glossary term" + (f"; known: {', '.join(terms)}" if terms else
                                                                 ": this repo's labels have no glossary"))
        want = {label_fold(v) for v in args.label}
    sources = [("", idea_entries(read_entries_text(root)))]
    unread: list[str] = []
    if load_meta(trunk):
        logs, unread = peer_logs(root, trunk)
        sources += [(f"{w}/", idea_entries(text)) for w, _, text in logs if w != META_KEY]
    shown = 0
    for repo, ideas in sources:
        for e in ideas:
            labels = [l for _, ls in idea_labels(e) for l in ls]
            if want is not None and not {label_fold(l) for l in labels} & want:
                continue
            shown += 1
            touches = entry_touches(e["block"])
            print(f"{repo}{e['id']} {e['title']}")
            print(f"    {idea_state(e)}"
                  + (f"  labels: {', '.join(labels)}" if labels else "")
                  + (f"  touches: {', '.join(touches)}" if touches else ""))
    if not shown:
        print("no ideas" + (f" labelled {', '.join(args.label)}" if args.label else ""))
    for u in unread:
        print(f"not read: {u}")
    return 0


def ideas_rules(trunk: str, staged: bool, trunk_side: bool = False) -> list[str]:
    """The `- **Labels:**` of each idea the change adds or changes, judged by label_problems."""
    base, new = entries_at(since_trunk(trunk)), entries_staged(staged)
    ideas = idea_entries(new)
    glossary, kept = idea_label_check(ideas, base, staged, IDEAS)
    if glossary is None:
        return []
    return [f"M2 {x}" for e in ideas for _, labels in idea_labels(e) if (e["id"], tuple(labels)) not in kept
            for x in label_problems(labels, glossary[0], f"{e['file']} {e['id']}", glossary[1])]


def idea_label_check(ideas: list[dict], base: str, staged: bool, home: str
                     ) -> tuple[tuple[str | None, str] | None, set[tuple[str, tuple[str, ...]]]]:
    """How the hook judges the labels of IDEAS, in file HOME: the glossary, or None to pass them
    unchecked, and the label lines it leaves alone. This repo's own glossary changes in the
    commits it judges, so every label line is checked. The metarepo's changes elsewhere, so
    only the label lines this commit adds or changes are: those of BASE, the ideas as trunk
    has them, are left alone (a dropped term is the metarepo's commit, not
    this one's, and the fold moves a block unchanged). With the metarepo out of reach they pass
    unchecked."""
    fam = family()
    if not fam.reads_meta:
        return idea_glossary(staged), set()
    if fam.meta_loc is None:
        if any(idea_labels(e) for e in ideas):
            print(f"jig: warning: {fam.meta_name or 'the metarepo'} isn't reachable here (`jig repos`), so "
                  f"the (labels …) lines in {home} pass unchecked", file=sys.stderr)
        return None, set()
    return (fam.glossary, fam.glossary_name), {(e["id"], tuple(ls)) for e in log_entries(base)
                                               if e["section"] in (IDEAS, "Open") for _, ls in idea_labels(e)}


def released_log(text: str, tag: str) -> str:
    """The log with ## Unreleased named for this release, and an empty one above it for what
    comes next. A repo that never releases just grows Unreleased."""
    heading = f"## {tag} - {date.today().isoformat()}"
    if re.search(r"^## Unreleased[ \t]*$", text, re.M):
        return re.sub(r"^## Unreleased[ \t]*$", f"## Unreleased\n\n{heading}", text, count=1, flags=re.M)
    first = re.search(r"^## v\d", text, re.M)
    if first:
        return text[:first.start()] + f"## Unreleased\n\n{heading}\n\n" + text[first.start():]
    return text.rstrip("\n") + f"\n\n## Unreleased\n\n{heading}\n"
