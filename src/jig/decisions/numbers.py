"""Numbering new records and ideas, and rewriting what cites them."""
from __future__ import annotations

import re
from pathlib import Path

from jig.base.paths import DECISIONS, DECISIONS_INDEX, IDEAS, WORKAROUNDS, is_record
from jig.base.git import exists_at, git, head_texts_at, merging_commits
from jig.base.files import read_text, write_text
from jig.decisions.records import (
    IDEA, NUMBERED, REPLACES_IDEA, decisions_index, read_record, record_files_in, replaces_new_ideas)


def names_in_history(folder: str, revs: list[str]) -> list[str]:
    """Every path FOLDER held in REVS' history, or holds in the index: what the number a merge gives
    and M2's judge of it both read."""
    # -m: `jig merge` numbers a record in the merge commit, which git log lists no files for unless asked.
    return (git("-c", "core.quotePath=false", "log", "-m", "--format=", "--name-only", *revs, "--", f"{folder}/").splitlines()
            + git("-c", "core.quotePath=false", "ls-files", "--", f"{folder}/").splitlines())


def highest_in_history(folder: str, revs: list[str]) -> int:
    """The highest number any file in FOLDER ever had in REVS' history, or the index now: a
    number is never given twice, a deleted idea's or a renamed record's included."""
    nums = [int(m.group(1)) for f in names_in_history(folder, revs) if (m := re.match(r"(\d+)-", f.rpartition("/")[2]))]
    if folder == IDEAS:
        # An idea a job opened and decided never had a numbered file: its number is in the record,
        # one since deleted included, or one in the index.
        nums += [int(m.group(1)) for m in REPLACES_IDEA.finditer(
            git("log", "-m", "-p", "--format=", r"-Gidea [0-9]+ \(", *revs, "--", f"{DECISIONS}/")
            + "\n" + git("grep", "--cached", "-h", "-E", r"idea [0-9]+ \(", "--", f"{DECISIONS}/"))]
    return max(nums, default=0)


def give_numbers(paths: list[str], revs: list[str], root: "Path | None" = None) -> list[tuple[str, str, str, str, str]]:
    """A number for each `new-<slug>.md` in PATHS, in their order, past the highest its folder's
    history in REVS ever held (and, with ROOT, any numbered file on disk there, written but not
    yet committed): (folder, slug, number, id prefix, path)."""
    given: list[tuple[str, str, str, str, str]] = []
    for folder, width, prefix in NUMBERED:
        top = highest_in_history(folder, revs)
        if root is not None and (root / folder).is_dir():
            top = max([top, *(int(m.group(1)) for f in (root / folder).iterdir() if (m := re.match(r"(\d+)-", f.name)))])
        for f in paths:
            d, _, name = f.rpartition("/")
            if d == folder and name.startswith("new-") and name.endswith(".md"):
                top += 1
                given.append((folder, name[4:-3], f"{top:0{width}d}", prefix, f))
    return given


def cite_numbers(given: list[tuple[str, str, str, str, str]], texts: dict[str, str],
                 decided: "dict[str, tuple[str, str]] | None" = None) -> dict[str, str]:
    """TEXTS, keyed by each file's numbered path, with every citation of GIVEN's placeholders
    rewritten to its number: its path, a record's `superseded by ?-<slug>` and Replaces, the id
    `D-?<slug>`, and a numbered file's own `# ?.` heading; and each DECIDED idea's (a merge's
    `decided_new_ideas`) as `idea NN (<commit>)`. Only the texts that changed."""
    decided = decided or {}
    bare = {(folder, slug): num for folder, slug, num, _, _ in given}
    out: dict[str, str] = {}
    for f, text in texts.items():
        new = text
        for folder, slug, num, prefix, _ in given:
            new = new.replace(f"{folder}/new-{slug}.md", f"{folder}/{num}-{slug}.md")
            new = re.sub(rf"(?<![\w-]){re.escape(prefix)}\?{re.escape(slug)}(?![\w-])", f"{prefix}{num}", new)
            if f.rpartition("/")[0] == folder:
                new = new.replace(f"(new-{slug}.md)", f"({num}-{slug}.md)")
        if f.rpartition("/")[0] in (DECISIONS, IDEAS, WORKAROUNDS):
            # A record's own heading, and in a record the links of its status and Replaces.
            mine = next((n for (d, sl), n in bare.items() if f == f"{d}/{n}-{sl}.md"), None)
            if mine:
                new = re.sub(r"\A# \?\. ", f"# {mine}. ", new)
            if f.rpartition("/")[0] == DECISIONS:
                for (d, sl), n in bare.items():
                    if d == DECISIONS:
                        new = re.sub(rf"(?<![\w/.?-])(?<!idea )\?-{re.escape(sl)}(?![\w.-])", n, new)
                for sl, (n, commit) in decided.items():
                    new = re.sub(rf"\bidea \?-{re.escape(sl)}(?![\w-])", f"idea {n} ({commit})", new)
        for sl, (n, _) in decided.items():
            new = re.sub(rf"(?<![\w-]){re.escape(IDEA)}\?{re.escape(sl)}(?![\w-])", f"{IDEA}{n}", new)
        if new != text:
            out[f] = new
    return out


def number_placeholders(root: Path, trunk: str) -> list[str]:
    """`jig merge`: number each `new-<slug>.md` record, idea and workaround the merge brings in,
    and rewrite every citation of it in every file the merge changes, then write the decisions'
    README. Called with the merge staged, before its commit; the merge message lists each
    number, so git log keeps the map."""
    files = [f for f in git("-c", "core.quotePath=false", "diff", "--cached", "--name-only",
                            "--diff-filter=AMR", "HEAD").splitlines() if f]
    revs = ["HEAD", *merging_commits()]
    given = give_numbers(sorted(files), revs)
    decided = decided_new_ideas(files, revs, given)
    if not given and not decided:
        write_decisions_index(root)
        return []
    texts = dict(head_texts_at(":", files))
    for folder, slug, num, prefix, path in given:
        new_path = f"{folder}/{num}-{slug}.md"
        git("mv", "-f", "--", path, new_path, check=True)
        texts[new_path] = texts.pop(path, "")
    for f, new in cite_numbers(given, texts, decided).items():
        write_text(root / f, new)
        git("add", "--", f, check=True)
    write_decisions_index(root)
    lines = ([f"{prefix}?{slug} → {prefix}{num}" for _, slug, num, prefix, _ in given]
             + [f"{IDEA}?{sl} → {IDEA}{n}" for sl, (n, _) in decided.items()])
    note_numbered(lines)
    return lines


def decided_new_ideas(files: list[str], revs: list[str],
                      given: list[tuple[str, str, str, str, str]]) -> dict[str, tuple[str, str]]:
    """Each idea a job opened and decided, which a record the merge brings in replaces as
    `idea ?-<slug>`: its number, past the ideas' highest and those this merge gives, and the
    last commit of the merge that held it as `new-<slug>.md`, where git keeps its text."""
    slugs = sorted({sl for f in files if is_record(f)
                    for sl in replaces_new_ideas(read_record(f, git("show", f":{f}")))})
    numbered = {slug for folder, slug, *_ in given if folder == IDEAS}
    top = max([highest_in_history(IDEAS, revs)]
              + [int(num) for folder, _, num, _, _ in given if folder == IDEAS])
    out: dict[str, tuple[str, str]] = {}
    for sl in slugs:
        if sl in numbered:
            continue
        path = f"{IDEAS}/new-{sl}.md"
        commit = next((c for r in revs[1:] if (c := git("rev-list", "-1", r, "--", path))), "")
        if commit and not exists_at(commit, path):
            commit = git("rev-parse", "--verify", "-q", f"{commit}^")
        if commit:
            top += 1
            out[sl] = (f"{top:02d}", commit)
    return out


def note_numbered(lines: list[str]) -> None:
    """The merge message lists each number given, so git log keeps the map."""
    msg = Path(git("rev-parse", "--path-format=absolute", "--git-path", "MERGE_MSG"))
    if lines and msg.is_file():
        write_text(msg, read_text(msg).rstrip("\n") + "\n\nNumbered: " + ", ".join(lines) + "\n")


def write_decisions_index(root: Path) -> bool:
    """Write the decisions folder's README from the records, staged; whether it changed."""
    recs = record_files_in(root)
    if not any(is_record(p) for p in recs):
        return False
    text = decisions_index(recs)
    idx = root / DECISIONS_INDEX
    if idx.is_file() and read_text(idx) == text:
        return False
    write_text(idx, text)
    git("add", "--", DECISIONS_INDEX, check=True)
    return True


def numbers_given(trunk: str) -> set[int]:
    """No reserve counter counts records: `jig merge` numbers them from their folder's history."""
    return set()
