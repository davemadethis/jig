"""Building the repos a private repo exports to, from its release tags."""
from __future__ import annotations

import hashlib
import itertools
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import NamedTuple

from jig.base.paths import CONFIG, DIR, EXPORT, HOOK_MARKERS, OLD_EXPORT
from jig.base.git import (
    TAG_PATTERN, as_bytes, as_text, die, git, git_bytes, git_common, git_raw, glob_re, in_index, latest_tag,
    main_root, matches, show_at, version_key)
from jig.base.files import plain_env, read_text, shell_word, write_text
from jig.board.board import Board, VISIBILITIES, config_of, trunk_show
from jig.board.map import SYSTEMS, systems_board, walk_systems
from jig.registry.names import name_in
from jig.registry.registry import checkout_of, load_repos, repo_matches
from jig.family.family import Target, export_targets, links_of, shut_in
from jig.privacy.search import (
    RELEASE_NOTES, blob_text, identity_file, load_identity, privacy_spans, privacy_terms, show_blob)
from jig.reviews.checkouts import end_scratch, remove_checkout, scratch_path

# An export (rules-export.md): the private repo is the source of truth, every file it
# tracks is selected or kept out by each entry of its export list; each target is what `jig export`
# writes from a release tag, one squashed commit per release, read by the owner before anything is pushed.
# Each pattern spells "<!-" "-" as <!-{2}, so jig's own source holds nothing that reads as a mark.
PRIVATE_SPAN = re.compile(r"<!-{2}\s*private\s*-->.*?<!-{2}\s*/private\s*-->\n?", re.S | re.I)
# Any comment naming private: a mark, or one written not quite as a mark, which nothing would cut.
PRIVATE_LIKE = re.compile(r"<!-{2}(?:(?!-->).){0,200}?\bprivate\b(?:(?!-->).){0,200}?-->", re.S | re.I)
# Written in two pieces, so jig's own source holds no mark: a public jig.py would be refused.
MARKS = ("<!-" + "- private -->", "<!-" + "- /private -->")
# The design's own search for secrets: a private key's header line, nothing more.
KEY_HEADER = re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY(?: BLOCK)?-----")
# The kinds of find `allow` may exempt a path from: every commit's, and the export's own.
FIND_KINDS = ("email", "name", "user", "session", "path", "repo", "family", "key")
EXPORT_KEYS = ("target", "visibility", "root", "systems", "paths", "private", "allow", "standalone_check",
               "forbid_patterns")
# How a target differs from its export, beside the reasons one can't be made at all.
COMPARED = ("not exported", "only in the target", "not in the target", "differs")
# A public's own instructions. Written by the export, never classified: no private file
# can become them by a glob.
PUBLIC_AGENTS = """# AGENTS.md

This repository is published from a private source. Each release's files are exported from it
as one commit, so a change made here directly is replaced by the next export.

Issues and pull requests are read as input, never applied as they stand: a change someone
proposes is made in the private source, and arrives here with a release.
"""


class Entry(NamedTuple):
    """One entry of the export list, as jig reads it: its systems are globs among its `paths` by then."""
    name: str
    target: str
    visibility: str
    root: str
    paths: tuple[str, ...]
    private: tuple[str, ...]
    allow: dict[str, list[str]]
    check: str
    forbid: tuple[str, ...]

    def own(self, path: str) -> bool:
        """Whether PATH in the target is the target's own, which no export touches: a private one's
        jig folder and AGENTS.md. Case is ignored, since a disk may."""
        return self.visibility == "private" and (is_jig_path(path) or path.casefold() == "agents.md")


class Find(NamedTuple):
    """Why an export can't stand: the file and its line (0 for the whole of it), the kind, and the
    sentence for a person. Only the sentence may quote what was found, so --json leaves it out."""
    file: str
    line: int
    rule: str
    said: str


def export_spec(raw: str, systems_raw: str) -> tuple[dict[str, Entry], list[str]]:
    """The export list's text as {name: Entry}, with SYSTEMS_RAW, the map its `systems` name, and why
    it can't be read."""
    try:
        d = json.loads(raw)
    except ValueError as e:
        return {}, [f"{EXPORT} is not JSON: {e}"]
    entries = d.get("exports") if isinstance(d, dict) and set(d) == {"exports"} else None
    if not isinstance(entries, dict) or not entries or not all(isinstance(v, dict) for v in entries.values()):
        return {}, [f"{EXPORT} holds one key, `exports`, mapping each export's name to its entry "
                    f"({', '.join(EXPORT_KEYS)}); a repo that exports to none has no such file"]
    strs = lambda v: isinstance(v, list) and all(isinstance(x, str) and x for x in v)
    word = lambda v: isinstance(v, str) and bool(v.strip())
    known = dict(walk_systems(systems_board(systems_raw).get("systems")))
    out, bad = {}, []
    for name, c in entries.items():
        at, was = f"{EXPORT}: {name}", len(bad)
        bad += [f"{at}: `{k}` is not read; the keys are {', '.join(EXPORT_KEYS)}" for k in c if k not in EXPORT_KEYS]
        target, seen, root, systems, paths, private, allow, check, forbid = (c.get(k) for k in EXPORT_KEYS)
        if not word(target):
            bad.append(f"{at}: `target` is the receiving repo's name in `jig repos`")
        if seen not in VISIBILITIES:
            bad.append(f"{at}: `visibility` must be public or private, whichever its target is")
        bad += [f"{at}: `{k}` must be a list of {what}" for k, what in (
            ("systems", "system names"), ("paths", "globs"), ("private", "globs"), ("forbid_patterns", "regular expressions"))
            if k in c and not strs(c[k])]
        if "allow" in c and not (isinstance(allow, dict) and all(strs(v) for v in allow.values())):
            bad.append(f"{at}: `allow` maps a path glob to the kinds of find that path may hold, as a list")
        elif allow:
            bad += [f"{at}: allow {g}: {k} is no kind of find; the kinds are {', '.join(FIND_KINDS)}"
                    for g, ks in allow.items() for k in ks if k not in FIND_KINDS]
        if "standalone_check" in c and not word(check):
            bad.append(f"{at}: `standalone_check` is the command that builds and tests the export, as one string")
        if "root" in c and not (isinstance(root, str) and re.fullmatch(r"[^/\\]+(/[^/\\]+)*/?", root)
                                and not {".", ".."} & set(root.split("/"))):
            bad.append(f"{at}: `root` is a folder of this repo, as a path from its top")
        if len(bad) > was:
            continue
        bad += [f"{at}: `systems` names {s}, which {SYSTEMS} doesn't hold" for s in systems or [] if s not in known]
        for i, p in enumerate(forbid or []):
            try:
                re.compile(p)
            except re.error as e:
                bad.append(f"{at}: `forbid_patterns` [{i}] is no regular expression: {e.msg}")
        taken = [g for s in systems or [] if s in known for g in (*(known[s].get("code") or []), known[s].get("page")) if g]
        out[name] = Entry(name, target, seen, (root or "").rstrip("/"), tuple(dict.fromkeys([*(paths or []), *taken])),
                          tuple(private or []), allow or {}, check or "", tuple(forbid or []))
    pairs = list(itertools.combinations(out.values(), 2))
    bad += [f"{EXPORT}: the `root` folders of {a.name} ({a.root}) and {b.name} ({b.root}) are the same or one inside "
            "the other: each export's is its own"
            for a, b in pairs if a.root and b.root
            and (f"{a.root}/".startswith(f"{b.root}/") or f"{b.root}/".startswith(f"{a.root}/"))]
    bad += [f"{EXPORT}: {a.name} and {b.name} have one `target`, {a.target}: an export replaces what the other wrote"
            for a, b in pairs if name_in(a.target, {b.target})]
    return ({}, bad) if bad else (out, [])


def is_jig_path(path: str) -> bool:
    return f"{path}/".casefold().startswith(DIR + "/")


def target_path(path: str, e: Entry) -> str | None:
    """Where E's target holds this repo's PATH: below its `root`, or None for a file outside it."""
    top = e.root and e.root + "/"
    return path[len(top):] if path.startswith(top) else None


def classification(files: list[str], e: Entry) -> list[str]:
    """Why FILES, this repo's tracked files, aren't each selected or kept out once by E. jig's own
    folder and every file outside `root` are private whatever its lists say, and the target's
    AGENTS.md is never this repo's."""
    at = f"{EXPORT}: {e.name}"
    agents = f"{e.root}/AGENTS.md" if e.root else "AGENTS.md"
    out, neither, both, taken = [], [], [], []
    jig_taken: dict[str, list[str]] = {}
    outside: dict[str, list[str]] = {}
    for f in files:
        globs = [g for g in e.paths if glob_re(g).match(f)]
        if (to := target_path(f, e)) is None:
            for g in globs:
                outside.setdefault(g, []).append(f)
        elif is_jig_path(f) or is_jig_path(to):
            for g in globs:
                jig_taken.setdefault(g, []).append(f)
        elif globs and matches(f, e.private):
            both.append(f)
        elif globs and f.casefold() == agents.casefold():
            taken.append(f)
        elif not globs and not matches(f, e.private):
            neither.append(f)
    # A root renamed or mistyped would make every file private, and the next export empty the target.
    if e.root and all(target_path(f, e) is None for f in files):
        out.append(f"{at}: `root` {e.root} holds no tracked file")
    count = lambda fs: f"{len(fs)} file{'s' if len(fs) > 1 else ''}, {fs[0]} first"
    out += [f"{at}: glob {g} reaches outside `root` {e.root} ({count(fs)})" for g, fs in outside.items()]
    out += [f"{at}: glob {g} matches {DIR}/, which is private whatever the lists say ({count(fs)})"
            for g, fs in jig_taken.items()]
    out += [f"{at}: {f} is selected, and the target's is " + ("its own" if e.visibility == "private" else "the export's to write")
            + ": list it private" for f in taken]
    for fs, why in ((neither, "neither selected nor in `private`"), (both, "both selected and in `private`")):
        if fs:
            out.append(f"{len(fs)} tracked file{'s' if len(fs) > 1 else ''} {why} of {at}: {', '.join(fs)}")
    return out


def target_problem(e: Entry, loc: Path) -> str:
    """Why E may not write the repo checked out at LOC, or ""."""
    if loc.resolve() == main_root().resolve():
        return f"{EXPORT}: {e.name}: `target` {e.target} is this repo"
    theirs = links_of(config_of(trunk_show(loc, CONFIG) or "")).visibility or "public"
    return "" if theirs == e.visibility else (
        f"{EXPORT}: {e.name}: `visibility` is {e.visibility}, and its target {e.target} is {theirs}: "
        + (f"{CONFIG} there says so" if trunk_show(loc, CONFIG) else f"a repo with no {CONFIG} counts as public"))


def classify_rules(staged: bool, raw: str, visibility: str | None) -> list[str]:
    """What a commit that leaves RAW as the export list may not hold (rules-export.md): the list by its
    shape, each tracked file selected or kept out once by each entry, and each target as its entry says."""
    out = [f"{EXPORT}: only a repo whose `visibility` is private exports"] if visibility != "private" else []
    if in_index(OLD_EXPORT, staged):
        out.append(f"this repo holds {EXPORT} and {OLD_EXPORT}: delete the second, which nothing reads")
    entries, bad = export_spec(raw, in_index(SYSTEMS, staged))
    if bad:
        return out + bad
    files = [f for f in git_raw("-c", "core.quotePath=false", "ls-files", "-z").split("\0") if f]
    for e in entries.values():
        out += classification(files, e)
        # A target not on this machine is judged by the export, which needs it here.
        loc = target_loc(e.target)
        out += filter(None, [target_problem(e, loc)] if loc and (loc / ".git").exists() else [])
    return out


def target_loc(target: str) -> Path | None:
    """The folder of the one `jig repos` entry TARGET names."""
    found = repo_matches(target)
    return checkout_of(load_repos()[found[0]]) if len(found) == 1 else None


def export_terms(root: Path, e: Entry) -> dict:
    """What an export is searched for: the two rules every commit is held to, asked from the
    target's side, since the text becomes the target's; and a private key's header besides.
    Nothing else. A public is in no family, whatever a config there says, so this repo is another
    repo there; a private target's family is its config's."""
    terms = privacy_terms(target_loc(e.target) or root, {} if e.visibility == "public" else None)
    return {**terms, "find": [*terms["find"], ("key", "[key]", KEY_HEADER)]}


def export_tree(rev: str, e: Entry) -> tuple[dict[str, tuple[str, bytes]], list[Find]]:
    """The files E gives its target as REV makes them, {path in the target: (mode, bytes)}, and why
    they can't be: each selected file but jig's own and AGENTS.md, at its path below `root`, its
    private spans cut from markdown; in a public, beside the export's AGENTS.md."""
    rows = as_text(git_bytes("-c", "core.quotePath=false", "ls-tree", "-r", "-z", "--full-tree", rev)).split("\0")
    files, paths, problems = {}, [], []
    for row in filter(None, rows):
        meta, path = row.split("\t", 1)
        mode, kind, sha = meta.split()
        paths.append(path)
        to = target_path(path, e)
        if kind != "blob" or to is None or is_jig_path(path) or is_jig_path(to) or to.casefold() == "agents.md" \
                or not matches(path, e.paths):
            continue
        data = git_bytes("cat-file", "blob", sha)
        # A markdown file is read as text whatever bytes it holds: a NUL never makes it unscanned.
        if is_markdown(path):
            text, left = cut_private(as_text(data))
            problems += [Find(path, n, "private mark", f"{path}:{n}: a private mark the export can't cut, or a comment "
                              f"naming private that isn't one: a span opens with {MARKS[0]} and closes with {MARKS[1]}, "
                              "in code or not; a doc that shows a mark writes it so it isn't one")
                         for n in left]
            data = as_bytes(text)
        elif b"\0" not in data[:8000] and (m := PRIVATE_LIKE.search(text := as_text(data))):
            n = text[:m.start()].count("\n") + 1
            problems.append(Find(path, n, "private mark", f"{path}:{n}: a private mark outside markdown, where "
                                 "nothing cuts it: list the file private, or take the mark out"))
        files[to] = (mode, data)
    problems = [Find(EXPORT, 0, "classification", said) for said in classification(paths, e)] + problems
    if e.visibility == "public":
        files["AGENTS.md"] = ("100644", PUBLIC_AGENTS.encode())
    return files, problems


def is_markdown(path: str) -> bool:
    return path.lower().endswith((".md", ".markdown"))


def cut_private(text: str) -> tuple[str, list[int]]:
    """TEXT, markdown, with each private span cut, and the line of each mark left over, or of a
    comment naming private that isn't quite a mark. Code is not read apart: the export never decides
    a mark is only text, so a mark it can't cut refuses."""
    out, left, at = [], [], 0
    for m in [*PRIVATE_SPAN.finditer(text), None]:
        end = m.start() if m else len(text)
        out.append(text[at:end])
        # Counted in TEXT, not in what is left of it, so the line named is the source's.
        left += [text.count("\n", 0, at + k.start()) + 1 for k in PRIVATE_LIKE.finditer(text[at:end])]
        at = m.end() if m else at
    return "".join(out), left


def export_finds(files: dict, notes: list[tuple[str, str]], e: Entry, terms: dict) -> tuple[list[Find], list[str]]:
    """Each find in the exported files' names and text and in the release's notes that `allow`
    doesn't exempt, and the binary files, which go out unscanned. A find and an `allow` glob name
    the file as this repo does, where it is fixed; the name searched is the target's."""
    finds, binary = [], []
    top = f"{e.root}/" if e.root else ""

    def look(where: str, path: str, n: int, text: str) -> None:
        for a, b, kind, _ in privacy_spans(text, terms):
            if not any(kind in ks and glob_re(g).match(path) for g, ks in e.allow.items()):
                finds.append(Find(path, n, kind, f"{where}: {text[a:b]} ({kind})"))
    def whole_text(path: str, text: str) -> None:
        for n, line in enumerate(text.split("\n"), 1):
            look(f"{path}:{n}", path, n, line)
    for path, (_, data) in sorted(files.items()):
        look(f"the file name {top}{path}", top + path, 0, path)
        text = as_text(data) if is_markdown(path) else blob_text(data)[0]
        if text is None:
            binary.append(path)
            continue
        whole_text(top + path, text)
    for path, text in notes:
        whole_text(path, text)
    return finds, binary


def forbidden_finds(files: dict, e: Entry) -> list[Find]:
    """Each line of the exported files' text that starts a match of one of E's `forbid_patterns`, by
    the pattern's place in the list: neither the match nor the pattern is ever said."""
    top, out = f"{e.root}/" if e.root else "", {}
    for path, (_, data) in sorted(files.items()):
        text = as_text(data) if is_markdown(path) else blob_text(data)[0]
        for i, p in enumerate(e.forbid if text else ()):
            for m in re.finditer(p, text, re.M):
                n, rule = text.count("\n", 0, m.start()) + 1, f"forbid_patterns[{i}]"
                out[path, n, i] = Find(top + path, n, rule, f"{top}{path}:{n}: {rule}")
    return list(out.values())


def write_tree(dest: Path, files: dict) -> None:
    for path, (mode, data) in files.items():
        f = dest / path
        f.parent.mkdir(parents=True, exist_ok=True)
        if mode == "120000":
            os.symlink(as_text(data), f)
            continue
        f.write_bytes(data)
        if mode == "100755":
            f.chmod(f.stat().st_mode | 0o111)


def export_build(files: dict, check: str, queued: bool = False) -> tuple[int, str]:
    """Run CHECK in a bare copy of the exported tree, in a folder outside both checkouts and in
    no repo, so an export that needs a private file fails to build; QUEUED, through `jig queue`."""
    tmp = Path(tempfile.mkdtemp(prefix="jig-export-"))
    try:
        tree = tmp / "public"
        tree.mkdir()
        write_tree(tree, files)
        env = plain_env(GIT_CEILING_DIRECTORIES=str(tmp))
        said = {"capture_output": True, "text": True, "encoding": "utf-8", "errors": "replace", "env": env}
        if queued:
            # The queue runs in a repo, so what it runs steps into the copy itself.
            step = "import subprocess, sys; sys.exit(subprocess.run(sys.argv[1], shell=True, cwd=sys.argv[2]).returncode)"
            p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "queue", "--", sys.executable, "-c", step,
                                check, str(tree)], cwd=main_root(), **said)
        else:
            p = subprocess.run(check, shell=True, cwd=tree, **said)
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def passes_log() -> Path:
    """Where each pass of a standalone check is recorded, by the hash of what it ran on: shared by
    every worktree, never committed."""
    return git_common() / "jig" / "exports.log"


def inputs_hash(files: dict, check: str) -> str:
    rows = [[path, mode, hashlib.sha256(data).hexdigest()] for path, (mode, data) in sorted(files.items())]
    return hashlib.sha256(json.dumps([check, rows]).encode()).hexdigest()


def record_pass(files: dict, e: Entry, commit: str) -> None:
    log = passes_log()
    log.parent.mkdir(parents=True, exist_ok=True)
    with log.open("a", encoding="utf-8", newline="\n") as f:
        f.write(f"{inputs_hash(files, e.check)}\t{commit}\n")


def gate_exports(where: Path) -> int:
    """The gate's half for a repo that exports: each entry's standalone check on the checkout at WHERE,
    a job with trunk merged in, unless what it runs on has passed before. 1 when one can't pass."""
    head = git("rev-parse", "HEAD", cwd=str(where))
    if not (raw := show_at(head, EXPORT)):
        return 0
    entries, bad = export_spec(raw, show_at(head, SYSTEMS))
    log = passes_log()
    passed = dict(l.split("\t") for l in read_text(log).splitlines()) if log.exists() else {}
    for e in entries.values():
        files, problems = export_tree(head, e)
        # Before the check runs, as in the export: a failing check's output could print the line.
        problems += forbidden_finds(files, e)
        bad += [f"the export {e.name}: {p.said}" for p in problems]
        if problems:
            continue
        if not e.check:
            print(f"export {e.name}: no standalone_check to run")
            continue
        if was := passed.get(inputs_hash(files, e.check)):
            print(f"export {e.name}: unchanged since {was[:12]}, its standalone_check not run")
            continue
        rc, said = export_build(files, e.check, queued=True)
        if rc:
            print(said.rstrip()[-4000:], file=sys.stderr)
            bad.append(f"`{e.check}` exited {rc} in a bare copy of the export: {e.name} doesn't build on its own")
        else:
            record_pass(files, e, head)
            print(f"export {e.name}: its standalone_check passed")
    for b in bad:
        print(f"refused: {b}", file=sys.stderr)
    return int(bool(bad))


def exports_here(root: Path) -> tuple["Board", list[Target]]:
    """This repo's board and the entries of trunk's export list; dies where nothing may leave it."""
    board = Board.load(root)
    if why := shut_in(board.data):
        die(f"refused: {why}", 2)
    return board, export_targets(show_at(board.trunk, EXPORT))


def pick_export(entries: list[Target], word: str | None, trunk: str) -> Target:
    """The entry WORD names, by its name or its target's, or the only one; dies otherwise."""
    if not entries:
        die(f"this repo exports to nothing: {EXPORT} on {trunk} has no entry jig can read (rules-export.md)", 2)
    names = ", ".join(t.name for t in entries)
    if word is None and len(entries) > 1:
        die(f"this repo exports to {names}: name the one, `jig export <export> [<tag>]`", 2)
    if word is None:
        return entries[0]
    found = next((t for t in entries if t.name == word), None) or next(
        (t for t in entries if name_in(word, {t.name, t.target})), None)
    if found is None:
        die(f"{word} is no export of this repo: {names}", 2)
    return found


def export_loc(t: Target) -> tuple[Path | None, str]:
    """The checkout an export to T writes, or why there is none."""
    loc = target_loc(t.target)
    if not loc:
        return None, f"`jig repos` lists no one repo for {t.target}: `jig repos add {shell_word(t.target)} <its folder>`"
    return (loc, "") if (loc / ".git").exists() else (None, f"{loc} is no git clone: clone {t.target} there, then export")


def release_tags(cwd=None) -> list[str]:
    pat = re.compile(TAG_PATTERN)
    return [t for t in git("tag", "--list", cwd=cwd).splitlines() if pat.match(t)]


def export_of(tag: str, t: Target, loc: Path) -> tuple[Entry | None, dict, list[Find]]:
    """TAG's entry for T and the files it gives the checkout at LOC, and every reason it can't be
    exported as it stands."""
    refused = lambda whys, rule: [Find(EXPORT, 0, rule, w) for w in whys]
    if not git("rev-parse", "-q", "--verify", f"refs/tags/{tag}"):
        return None, {}, [Find("", 0, "tag", f"no tag {tag} here")]
    if not (raw := show_at(tag, EXPORT)):
        return None, {}, refused([f"{tag} holds no {EXPORT}"], "classification")
    entries, bad = export_spec(raw, show_at(tag, SYSTEMS))
    if show_at(tag, OLD_EXPORT):
        bad.append(f"{tag} holds {EXPORT} and {OLD_EXPORT}: delete the second, which nothing reads")
    if bad:
        return None, {}, refused(bad, "classification")
    if not (e := entries.get(t.name)):
        return None, {}, refused([f"{EXPORT} at {tag} has no entry {t.name}"], "classification")
    if not name_in(e.target, {t.target}):
        return None, {}, refused([f"{t.name} writes {e.target} at {tag}, and {t.target} on trunk"], "target")
    if why := target_problem(e, loc):
        return None, {}, refused([why], "visibility")
    files, problems = export_tree(tag, e)
    return e, files, problems


def tree_at(loc: Path, ref: str, e: Entry) -> dict[str, tuple[str, bytes]]:
    """The files the checkout LOC holds at REF, as export_tree gives them, but the target's own."""
    out = {}
    for row in as_text(git_bytes("-c", "core.quotePath=false", "ls-tree", "-r", "-z", "--full-tree", ref,
                                 cwd=loc)).split("\0"):
        if row and not e.own(path := row.split("\t", 1)[1]):
            mode, _, sha = row.split("\t", 1)[0].split()
            out[path] = (mode, git_bytes("cat-file", "blob", sha, cwd=loc))
    return out


def last_export(loc: Path, tag: str) -> str:
    """The newest release tag the public's clone LOC holds from before TAG, or "": a release that
    leaves a public's files as they were writes it no tag."""
    return latest_tag([t for t in release_tags(cwd=str(loc)) if version_key(t) < version_key(tag)])


def cmd_export(root: Path, args) -> int:
    root = main_root()
    words = list(args.words or [])
    if args.json and not args.check:
        die("usage: jig export --check --json [<export>] [<tag>]", 2)
    if len(words) > 2:
        die("jig export [<export>] [<tag>]: at most an export and a tag", 2)
    tag = next((w for w in words if re.match(TAG_PATTERN, w)), None)
    rest = [w for w in words if w != tag]
    if len(rest) > 1:
        die(f"jig export [<export>] [<tag>]: {rest[1]} is no release tag", 2)
    word = rest[0] if rest else None
    board, entries = exports_here(root)
    if not args.check:
        return export_write(root, board, pick_export(entries, word, board.trunk), tag)
    if args.json:
        return check_json(root, board, [pick_export(entries, word, board.trunk)] if word else entries, tag)
    picked = entries if word is None and len(entries) > 1 else [pick_export(entries, word, board.trunk)]
    if len(picked) > 1 and not tag:
        die(f"this repo exports to {', '.join(t.name for t in picked)}: name the tag, `jig export --check <tag>`", 2)
    worst, tags = 0, set()
    # Every export is checked and reported, one stopping short (no folder, no tag) included.
    for t in picked:
        if len(picked) > 1:
            print(f"{t.name}:", flush=True)
        code, at = export_check(t, tag)
        tags.add(at)
        worst = max(worst, code)
    # The publisher's last step passing is the record that ends its checkout: after the last
    # export, since this may run from inside it.
    for at in tags if not worst else ():
        end_publish(at)
    return worst


def end_publish(tag: str) -> None:
    where = main_root() / scratch_path("publisher", tag)
    if not where.exists():
        return
    if Path(git("rev-parse", "--show-toplevel") or ".").resolve() == where.resolve():
        end_scratch(where, f"{tag} checked")
    elif problem := remove_checkout(where, scratch_path("publisher", tag)):
        die(f"{tag} checked, but {problem}")


def release_notes_at(board: "Board", tag: str) -> list[tuple[str, str]]:
    rel = ((board.data.get("release") or {}).get("notes") or RELEASE_NOTES).replace("{version}", tag.lstrip("v"))
    return [(rel, as_text(raw))] if (raw := show_blob(tag, rel)) else []


def tracked_at(loc: Path) -> list[str]:
    return [f for f in git_raw("-c", "core.quotePath=false", "ls-files", "-z", cwd=loc).split("\0") if f]


def untracked_under(loc: Path, files: dict) -> list[str]:
    """What the checkout LOC holds and doesn't track where FILES would go, at a path, above it or, where
    it is a folder, in it: git ignores it there, so its status is silent. Case is ignored, since a disk may."""
    known = {f.casefold() for f in tracked_at(loc)}
    held = lambda p: p.casefold() not in known and ((loc / p).is_file() or (loc / p).is_symlink())
    out = {p for f in files for p in (f, *(up.as_posix() for up in PurePosixPath(f).parents)) if held(p)}
    for f in files:
        if (loc / f).is_dir() and not (loc / f).is_symlink():
            out |= {p for x in (loc / f).rglob("*") if held(p := x.relative_to(loc).as_posix())}
            out |= set() if any(p.startswith(f"{f.casefold()}/") for p in known | {o.casefold() for o in out}) else {f}
    return sorted(out)


def replace_tree(loc: Path, files: dict, e: Entry) -> list[str]:
    """Put FILES in the checkout LOC in place of every tracked file that isn't the target's own, with
    the folders that empties, and return each path taken away."""
    was = [f for f in tracked_at(loc) if not e.own(f)]
    for f in was:
        (loc / f).unlink(missing_ok=True)
        for up in (loc / f).parents:
            if up == loc or not up.is_dir() or any(up.iterdir()):
                break
            up.rmdir()
    write_tree(loc, files)
    return [f for f in was if f not in files]


def own_hooks(loc: Path) -> tuple[Path, list[Path]]:
    """The folder of the hooks the checkout LOC runs, and each it runs there but jig's: in place of one
    jig wrote, the repo's own that jig's would run first."""
    folder = Path(git("rev-parse", "--path-format=absolute", "--git-path", "hooks", cwd=str(loc)))
    out = []
    for h in sorted(folder.iterdir()) if folder.is_dir() else []:
        if h.is_file() and os.access(h, os.X_OK) and not h.name.endswith((".sample", ".local")):
            if any(m in read_text(h, errors="replace") for m in HOOK_MARKERS):
                h = h.with_name(f"{h.name}.local")
            out += [h] if os.access(h, os.X_OK) else []
    return folder, out


def hooks_in_the_way(loc: Path) -> str:
    """The folder of LOC's own hooks where it is among the checkout's files, else "": the export takes
    those away before a hook runs, and a copy elsewhere wouldn't find what the hook reads beside it."""
    folder, own = own_hooks(loc)
    folder, top, kept = (p.resolve() for p in (folder, loc, Path(
        git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=str(loc)))))
    if not own or not folder.is_relative_to(top) or folder.is_relative_to(kept):
        return ""
    return folder.relative_to(top).as_posix()


def export_write(root: Path, board: "Board", t: Target, tag: str | None) -> int:
    """Build a target's files from a release tag, scan them, build them, and commit them in its
    checkout, tagged; never push (rules-export.md, The export)."""
    loc, why = export_loc(t)
    if not loc:
        die(why, 2)
    tag = tag or latest_tag(release_tags())
    if not tag:
        die("no release tag to export: `jig release` makes one", 2)
    ident = load_identity()
    if not ident:
        die(f"no {identity_file().as_posix()}: the export commits under the GitHub name and no-reply address "
            "`jig privacy identity --apply` saves", 2)
    e, files, found = export_of(tag, t, loc)
    problems = [p.said for p in found]
    if e and not problems and not e.check:
        problems.append(f"{EXPORT}: {t.name} has no `standalone_check`: the command that builds and tests the export")
    if git("status", "--porcelain", cwd=str(loc)):
        problems.append(f"{loc} has changes of its own: the export replaces every tracked file there")
    if e and e.visibility == "private" and git("branch", "--show-current", cwd=str(loc)) != Board.trunk_name(loc):
        problems.append(f"{loc} isn't on its trunk, {Board.trunk_name(loc)}: the export commits there")
    if e and e.visibility == "private" and (folder := hooks_in_the_way(loc)):
        problems.append(f"{loc} keeps its git hooks in {folder}, among the files the export replaces, so they couldn't "
                        "judge it: move them to its .git/hooks, or unset core.hooksPath there")
    if hidden := untracked_under(loc, files):
        problems.append(f"{loc} holds {hidden[0]}, which it doesn't track, where the export writes: move it away")
    if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}", cwd=str(loc)):
        problems.append(f"{loc} already has {tag}: `jig export --check {shell_word(t.name)} {tag}` compares it")
    if problems:
        for p in problems:
            print(f"refused: {p}", file=sys.stderr)
        print("Nothing is written.", file=sys.stderr)
        return 2
    # HEAD too: a commit made by hand since the last export is still replaced.
    if (last := last_export(loc, tag)) and all(tree_at(loc, ref, e) == files for ref in (f"refs/tags/{last}", "HEAD")):
        print(f"{t.name} is unchanged since {last}: {tag} gives it no commit and no tag.")
        return 0
    if hits := forbidden_finds(files, e):
        # Alone, before the scan and the check: either could print the line it is on.
        print(f"refused: the export of {tag} to {t.name} matches its `forbid_patterns` in {EXPORT}, and nothing is "
              "written:", file=sys.stderr)
        for f in hits:
            print(f"  {f.said}", file=sys.stderr)
        return 2
    finds, binary = export_finds(files, release_notes_at(board, tag), e, export_terms(root, e))
    if finds:
        print(f"refused: the export of {tag} holds what isn't for {t.name}, and nothing is written:", file=sys.stderr)
        for f in finds:
            print(f"  {f.said}", file=sys.stderr)
        print(f"Cut it from the private repo (a private span, or the file listed private), or exempt "
              f"the path from that kind of find in {EXPORT}'s `allow` for {t.name}, then release again.", file=sys.stderr)
        return 2
    rc, said = export_build(files, e.check)
    if rc:
        print(said.rstrip()[-4000:], file=sys.stderr)
        print(f"refused: `{e.check}` exited {rc} in a bare copy of the export of {tag}: {t.name} "
              "doesn't build on its own. Nothing is written.", file=sys.stderr)
        return 2
    record_pass(files, e, git("rev-parse", f"{tag}^{{commit}}"))
    head = git("rev-parse", "-q", "--verify", "HEAD", cwd=str(loc))
    who = {"GIT_AUTHOR_NAME": ident["name"], "GIT_AUTHOR_EMAIL": ident["email"],
           "GIT_COMMITTER_NAME": ident["name"], "GIT_COMMITTER_EMAIL": ident["email"]}
    env = plain_env(**who)
    # Unsigned: a signature made with the owner's own key can carry their real address.
    unsigned = ["-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false"]
    with tempfile.TemporaryDirectory(prefix="jig-hooks-") as tmp:
        hooks = []
        if e.visibility == "private":
            # jig's checks there hold that repo's own work to its map and records, which the export may
            # not change to suit them, so they alone are skipped (rules-export.md, A private target).
            for h in own_hooks(loc)[1]:
                wrapper = Path(tmp) / h.name.removesuffix(".local")
                write_text(wrapper, f"#!/bin/sh\nexec {shlex.quote(h.as_posix())} \"$@\"\n")
                wrapper.chmod(0o755)
            hooks = ["-c", f"core.hooksPath={Path(tmp).as_posix()}"]
        # Staged by name: with the target's .gitignore replaced, `git add -A` could take in files it hid.
        # What goes is taken out first, or a name changed only in case would stay beside the new one.
        index = {"--force-remove": replace_tree(loc, files, e), "--add": sorted(files)}
        for cmd in (["git", "update-index", "--force-remove", "-z", "--stdin"],
                    ["git", "update-index", "--add", "--replace", "-z", "--stdin"],
                    ["git", *unsigned, *hooks, "commit", "-q", "--allow-empty", "-m", f"release {tag}"],
                    ["git", *unsigned, "tag", "-a", tag, "-m", tag]):
            p = subprocess.run(cmd, cwd=loc, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
                               input="".join(f"{f}\0" for f in index.get(cmd[2], ())))
            if p.returncode:
                # A hook of the target's own may refuse either: it had no changes, so its last commit is how it was.
                if not head:
                    git("update-ref", "-d", "HEAD", cwd=str(loc))
                git("reset", "-q", "--hard", *([head] if head else []), cwd=str(loc))
                step = "tag" if "tag" in cmd else "commit"
                die(f"refused: git {step} in {loc}: {p.stderr.strip()}\nNothing is written.", 2)
    print(f"exported {tag} to {loc} as {git('rev-parse', '--short=12', 'HEAD', cwd=str(loc))}, tagged {tag}, "
          f"under {ident['name']} <{ident['email']}>; nothing is pushed.")
    print(git("show", "--stat", "--format=", "HEAD", cwd=str(loc)))
    if binary:
        print(f"Exported unscanned, as binary: {', '.join(binary)}")
    print(f"Read every changed line first: git -C {shlex.quote(loc.as_posix())} show HEAD\n"
          f"Then, on the owner's word: git -C {shlex.quote(loc.as_posix())} push --follow-tags")
    return 0


def compared(t: Target, tag: str, loc: Path) -> tuple[Entry | None, dict, list[Find], str]:
    """TAG's entry for T and its files, how the checkout at LOC differs from them, and the older tag
    that already holds them, where the release left them as they were and so wrote no tag."""
    e, files, finds = export_of(tag, t, loc)
    if finds:
        return e, files, finds, ""
    if not git("rev-parse", "-q", "--verify", f"refs/tags/{tag}", cwd=str(loc)):
        if (last := last_export(loc, tag)) and tree_at(loc, f"refs/tags/{last}", e) == files:
            return e, files, [], last
        return e, files, [Find("", 0, "not exported", f"{loc} has no {tag}: not exported yet")], ""
    there = tree_at(loc, f"refs/tags/{tag}", e)
    for p in sorted(p for p in set(files) | set(there) if files.get(p) != there.get(p)):
        rule = "only in the target" if p not in files else "not in the target" if p not in there else "differs"
        finds.append(Find(p, 0, rule, f"{p}: {rule}"))
    return e, files, finds, ""


def export_check(t: Target, tag: str | None) -> tuple[int, str]:
    """(0, the tag) only when the target's commit at the tag is the export of this repo's tag, or it
    has no such tag because the release left its files as they were."""
    loc, why = export_loc(t)
    tag = tag or (latest_tag(release_tags(cwd=str(loc))) if loc else "")
    if not loc or not tag:
        print(f"jig: {why or f'{loc} has no release tag yet: `jig export {shell_word(t.name)}` writes one'}", file=sys.stderr)
        return 2, tag or ""
    e, _, finds, last = compared(t, tag, loc)
    if last:
        print(f"{loc} has no {tag}, and needs none: it is unchanged since {last}")
    elif any(f.rule not in COMPARED for f in finds):
        for f in finds:
            print(f"refused: {f.said}", file=sys.stderr)
        return 2, tag
    elif finds and finds[0].rule == "not exported":
        print(finds[0].said)
    else:
        for f in finds:
            print(f"  {f.said}")
        print(f"{loc} at {tag} " + (f"differs from the export of {tag} in {len(finds)} file{'s' if len(finds) > 1 else ''}"
                                    if finds else f"is the export of {tag}, file for file"))
    return int(bool(finds)), tag


def check_json(root: Path, board: "Board", entries: list[Target], tag: str | None) -> int:
    """`--check --json`: each entry of ENTRIES at TAG (this repo's newest), its target compared and
    its files searched, as other tools read it. It only reads, and no find's text is in it."""
    tag, out = tag or latest_tag(release_tags()), []
    # A list trunk can't be read from has no entry to report, and never reads as no exports.
    raw = show_at(board.trunk, EXPORT)
    if raw and (bad := export_spec(raw, show_at(board.trunk, SYSTEMS))[1]):
        die(f"refused: {'; '.join(bad)}", 2)
    for t in entries:
        loc, why = export_loc(t)
        if not loc or not tag:
            finds = [Find("", 0, "tag" if loc else "target", why)]
        else:
            e, files, finds, _ = compared(t, tag, loc)
            if e:
                finds = [*finds, *forbidden_finds(files, e),
                         *export_finds(files, release_notes_at(board, tag), e, export_terms(root, e))[0]]
        out.append({"name": t.name, "visibility": t.visibility, "target": t.target, "ok": not finds,
                    "findings": [{"file": f.file, "line": f.line, "rule": f.rule} for f in finds]})
    print(json.dumps({"exports": out}, indent=2))
    return int(not all(x["ok"] for x in out))
