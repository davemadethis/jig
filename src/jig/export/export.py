"""Building a public repo from a private one, and publishing it."""
from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from jig.base.paths import CONFIG, DIR, EXPORT
from jig.base.git import (
    TAG_PATTERN, as_bytes, as_text, die, git, git_bytes, git_raw, glob_re, in_index, latest_tag,
    main_root, matches, show_at, version_key)
from jig.base.files import plain_env
from jig.board.board import Board
from jig.registry.names import name_in
from jig.registry.registry import checkout_of, load_repos, repo_matches
from jig.family.family import links_of, unmoved_family
from jig.privacy.search import (
    RELEASE_NOTES, blob_text, identity_file, load_identity, privacy_spans, privacy_terms, show_blob)
from jig.reviews.checkouts import end_scratch, remove_checkout, scratch_path

# An export (rules-export.md): the private repo is the source of truth, every file it
# tracks classified public or private per public; each public is what `jig export` writes from a release
# tag, one squashed commit per release, read by the owner before anything is pushed.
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
EXPORT_KEYS = ("root", "public", "private", "allow", "check")
# A public's own instructions. Written by the export, never classified: no private file
# can become them by a glob.
PUBLIC_AGENTS = """# AGENTS.md

This repository is published from a private source. Each release's files are exported from it
as one commit, so a change made here directly is replaced by the next export.

Issues and pull requests are read as input, never applied as they stand: a change someone
proposes is made in the private source, and arrives here with a release.
"""


def export_spec(raw: str) -> tuple[dict[str, dict], list[str]]:
    """export.json's text as {public's name: {root, public, private, allow, check}}, one
    classification per public, and why it can't be read."""
    try:
        d = json.loads(raw) if raw and raw.strip() else None
    except ValueError as e:
        return {}, [f"{EXPORT} is not JSON: {e}"]
    if d is None:
        return {}, [f"a private repo that exports lists every file it tracks under `public` or `private` in "
                    f"{EXPORT}, per public, and there is none"]
    if not isinstance(d, dict) or not all(isinstance(v, dict) for v in d.values()):
        return {}, [f"{EXPORT} must map each public's name to its classification: {', '.join(EXPORT_KEYS)}"]
    strs = lambda v: isinstance(v, list) and all(isinstance(x, str) and x for x in v)
    out, bad = {}, []
    for name, c in d.items():
        at = f"{EXPORT}: {name}"
        bad += [f"{at}: `{k}` is not read; the keys are {', '.join(EXPORT_KEYS)}" for k in c if k not in EXPORT_KEYS]
        bad += [f"{at}: `{k}` must be a list of globs" for k in ("public", "private") if not strs(c.get(k, []))]
        allow = c.get("allow", {})
        if not (isinstance(allow, dict) and all(strs(v) for v in allow.values())):
            bad.append(f"{at}: `allow` maps a path glob to the kinds of find that path may hold, as a list")
            allow = {}
        bad += [f"{at}: allow {g}: {k} is no kind of find; the kinds are {', '.join(FIND_KINDS)}"
                for g, ks in allow.items() for k in ks if k not in FIND_KINDS]
        if "check" in c and not (isinstance(c["check"], str) and c["check"].strip()):
            bad.append(f"{at}: `check` is the command that builds and tests the public, as one string")
        top = c.get("root", "")
        if "root" in c and not (isinstance(top, str) and re.fullmatch(r"[^/\\]+(/[^/\\]+)*/?", top)
                                and not {".", ".."} & set(top.split("/"))):
            bad.append(f"{at}: `root` is a folder of this repo, as a path from its top")
            top = ""
        out[name] = {"root": top.rstrip("/"), "public": c.get("public") or [], "private": c.get("private") or [],
                     "allow": allow, "check": c.get("check") or ""}
    tops = [(n, c["root"]) for n, c in out.items() if c["root"]]
    bad += [f"{EXPORT}: the `root` folders of {a} ({x}) and {b} ({y}) are the same or one inside the other: "
            "each public's is its own"
            for i, (a, x) in enumerate(tops) for b, y in tops[i + 1:]
            if f"{x}/".startswith(f"{y}/") or f"{y}/".startswith(f"{x}/")]
    return ({}, bad) if bad else (out, [])


def spec_for(specs: dict[str, dict], public: str) -> dict | None:
    """PUBLIC's classification in export.json, by its name or an alias; None when it has none,
    which is refused, never defaulted."""
    return next((c for n, c in specs.items() if name_in(n, {public}) or name_in(public, {n})), None)


def is_jig_path(path: str) -> bool:
    return path == DIR or path.startswith(DIR + "/")


def public_path(path: str, spec: dict) -> str | None:
    """Where a public holds the private repo's PATH: below its `root`, or None for a file outside it."""
    top = spec["root"] and spec["root"] + "/"
    return path[len(top):] if path.startswith(top) else None


def classification(files: list[str], spec: dict, at: str = EXPORT) -> list[str]:
    """Why FILES, a private repo's tracked files, aren't each classified once in one public's
    classification, AT. jig's own folder and every file outside `root` are private whatever the
    lists say, and the public's AGENTS.md is the export's to write."""
    pub, priv = spec["public"], spec["private"]
    agents = f"{spec['root']}/AGENTS.md" if spec["root"] else "AGENTS.md"
    out, neither, both, jig_pub = [], [], [], {}
    for f in files:
        if (to := public_path(f, spec)) is None:
            continue
        globs = [g for g in pub if glob_re(g).match(f)]
        if is_jig_path(f) or is_jig_path(to):
            for g in globs:
                jig_pub.setdefault(g, []).append(f)
        elif globs and matches(f, priv):
            both.append(f)
        elif not globs and not matches(f, priv):
            neither.append(f)
    # A root renamed or mistyped would make every file private, and the next export empty the public.
    if spec["root"] and all(public_path(f, spec) is None for f in files):
        out.append(f"{at}: `root` {spec['root']} holds no tracked file")
    for g, fs in jig_pub.items():
        out.append(f"{at}: public glob {g} matches {DIR}/, which is private whatever the lists say "
                   f"({len(fs)} file{'s' if len(fs) > 1 else ''}, {fs[0]} first)")
    if agents in files and matches(agents, pub):
        out.append(f"{at}: {agents} is public, and the export writes the public's own: list it private")
    if neither:
        out.append(f"{len(neither)} tracked file{'s' if len(neither) > 1 else ''} in neither `public` nor "
                   f"`private` of {at}: {', '.join(neither)}")
    if both:
        out.append(f"{len(both)} tracked file{'s' if len(both) > 1 else ''} in both `public` and `private` "
                   f"of {EXPORT}: {', '.join(both)}")
    return out


def classify_rules(staged: bool, publics: tuple[str, ...]) -> list[str]:
    """A private repo's commit leaves every file it tracks classified once for each public it
    exports to, and classifies no public it doesn't (rules-export.md)."""
    specs, bad = export_spec(in_index(EXPORT, staged))
    if bad:
        return bad
    files = [f for f in git_raw("-c", "core.quotePath=false", "ls-files", "-z").split("\0") if f]
    out = [f"{EXPORT}: {n} is no public this repo exports to ({', '.join(publics)}): remove it"
           for n in specs if not any(name_in(n, {p}) or name_in(p, {n}) for p in publics)]
    for p in publics:
        spec = spec_for(specs, p)
        out += ([f"{EXPORT} has no classification for {p}: add one under its name"] if spec is None
                else classification(files, spec, f"{EXPORT}: {p}"))
    return out


def public_entry(public: str) -> tuple[str, Path] | tuple[None, None]:
    """A public's `jig repos` entry: its name and folder."""
    found = repo_matches(public)
    return (found[0], checkout_of(load_repos()[found[0]])) if len(found) == 1 else (None, None)


def export_terms(root: Path, public: str) -> dict:
    """What an export is searched for: the two rules every commit is held to, asked from the
    public's side, since the text becomes the public's; and a private key's header besides.
    Nothing else. A public is in no family, whatever a config an older export left there says, so
    the private repo is another repo there."""
    _, path = public_entry(public)
    terms = privacy_terms(path or root, {})
    return {**terms, "find": [*terms["find"], ("key", "[key]", KEY_HEADER)]}


def export_tree(tag: str, spec: dict, at: str = EXPORT) -> tuple[dict[str, tuple[str, bytes]], list[str]]:
    """A public's files as TAG makes them, {path in the public: (mode, bytes)}, and why they can't
    be: each public file but jig's own and AGENTS.md, at its path below `root`, its private spans
    cut from markdown, beside the export's AGENTS.md and a config that says only that it is public."""
    rows = as_text(git_bytes("-c", "core.quotePath=false", "ls-tree", "-r", "-z", "--full-tree", tag)).split("\0")
    files, paths, problems = {}, [], []
    for row in filter(None, rows):
        meta, path = row.split("\t", 1)
        mode, kind, sha = meta.split()
        paths.append(path)
        to = public_path(path, spec)
        if kind != "blob" or to is None or is_jig_path(path) or is_jig_path(to) or to == "AGENTS.md" \
                or not matches(path, spec["public"]):
            continue
        data = git_bytes("cat-file", "blob", sha)
        # A markdown file is read as text whatever bytes it holds: a NUL never makes it unscanned.
        if is_markdown(path):
            text, left = cut_private(as_text(data))
            problems += [f"{path}:{n}: a private mark the export can't cut, or a comment naming private that isn't one: a "
                         f"span opens with {MARKS[0]} and closes with {MARKS[1]}, in code or not; a doc that shows "
                         "a mark writes it so it isn't one"
                         for n in left]
            data = as_bytes(text)
        elif b"\0" not in data[:8000] and (m := PRIVATE_LIKE.search(text := as_text(data))):
            problems.append(f"{path}:{text[:m.start()].count(chr(10)) + 1}: a private mark outside markdown, where "
                            "nothing cuts it: list the file private, or take the mark out")
        files[to] = (mode, data)
    problems = classification(paths, spec, at) + problems
    files["AGENTS.md"] = ("100644", PUBLIC_AGENTS.encode())
    files[CONFIG] = ("100644", (json.dumps({"visibility": "public"}, indent=2) + "\n").encode())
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


def export_finds(files: dict, notes: list[tuple[str, str]], spec: dict, terms: dict) -> tuple[list[str], list[str]]:
    """Each find in the exported files' names and text and in the release's notes that `allow`
    doesn't exempt, and the binary files, which go out unscanned. A find and an `allow` glob name
    the file as the private repo does, where it is fixed; the name searched is the public's."""
    finds, binary = [], []
    top = f"{spec['root']}/" if spec.get("root") else ""

    def look(where: str, path: str, text: str) -> None:
        for a, b, kind, _ in privacy_spans(text, terms):
            if not any(kind in ks and glob_re(g).match(path) for g, ks in spec["allow"].items()):
                finds.append(f"{where}: {text[a:b]} ({kind})")
    def whole_text(path: str, text: str) -> None:
        for n, line in enumerate(text.split("\n"), 1):
            look(f"{path}:{n}", path, line)
    for path, (_, data) in sorted(files.items()):
        look(f"the file name {top}{path}", top + path, path)
        text = as_text(data) if is_markdown(path) else blob_text(data)[0]
        if text is None:
            binary.append(path)
            continue
        whole_text(top + path, text)
    for path, text in notes:
        whole_text(path, text)
    return finds, binary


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


def export_build(files: dict, check: str) -> tuple[int, str]:
    """Run CHECK in a bare copy of the exported tree, in a folder outside both checkouts and in
    no repo, so a public that needs a private file fails to build."""
    tmp = Path(tempfile.mkdtemp(prefix="jig-export-"))
    try:
        tree = tmp / "public"
        tree.mkdir()
        write_tree(tree, files)
        p = subprocess.run(check, shell=True, cwd=tree, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=plain_env(GIT_CEILING_DIRECTORIES=str(tmp)))
        return p.returncode, p.stdout + p.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def export_setup(root: Path, public: str | None) -> tuple["Board", str, str, Path]:
    """A private repo's board, the public it exports to (PUBLIC, or the only one), its `jig repos`
    name, and the public clone's folder; dies otherwise."""
    board = Board.load(root)
    if unmoved := unmoved_family(board.data):
        die(f"refused: {unmoved}", 2)
    publics = links_of(board.data).exports
    if not publics:
        die(f"this repo exports to no public: {CONFIG} on {board.trunk} says visibility "
            f"{links_of(board.data).visibility or 'unset'} and lists none (rules-export.md)", 2)
    if public is None and len(publics) > 1:
        die(f"this repo exports to {', '.join(publics)}: name the one, `jig export <public> [<tag>]`", 2)
    want = public or publics[0]
    pub = next((p for p in publics if name_in(p, {want}) or name_in(want, {p})), None)
    if pub is None:
        die(f"{want} is no public this repo exports to: {', '.join(publics)}", 2)
    name, loc = public_entry(pub)
    if not loc:
        die(f"`jig repos` lists no one repo for {pub}: `jig repos add {pub} <folder of the public clone>`", 2)
    if not (loc / ".git").exists():
        die(f"{loc} is no git clone: clone the public there, then export", 2)
    return board, name, pub, loc


def release_tags(cwd=None) -> list[str]:
    pat = re.compile(TAG_PATTERN)
    return [t for t in git("tag", "--list", cwd=cwd).splitlines() if pat.match(t)]


def export_of(root: Path, tag: str, public: str) -> tuple[dict, dict, list[str]]:
    """TAG's classification for PUBLIC and its tree, and every reason it can't be exported as it stands."""
    if not git("rev-parse", "-q", "--verify", f"refs/tags/{tag}"):
        die(f"no tag {tag} here", 2)
    specs, bad = export_spec(show_at(tag, EXPORT))
    if bad:
        return {}, {}, bad
    spec = spec_for(specs, public)
    if spec is None:
        return {}, {}, [f"{EXPORT} at {tag} has no classification for {public}"]
    files, problems = export_tree(tag, spec, f"{EXPORT}: {public}")
    return spec, files, problems


def tree_at(loc: Path, ref: str) -> dict[str, tuple[str, bytes]]:
    """The files the public's clone LOC holds at REF, as export_tree gives a public's."""
    out = {}
    for row in as_text(git_bytes("-c", "core.quotePath=false", "ls-tree", "-r", "-z", "--full-tree", ref,
                                 cwd=loc)).split("\0"):
        if row:
            meta, path = row.split("\t", 1)
            mode, _, sha = meta.split()
            out[path] = (mode, git_bytes("cat-file", "blob", sha, cwd=loc))
    return out


def last_export(loc: Path, tag: str) -> str:
    """The newest release tag the public's clone LOC holds from before TAG, or "": a release that
    leaves a public's files as they were writes it no tag."""
    return latest_tag([t for t in release_tags(cwd=str(loc)) if version_key(t) < version_key(tag)])


def cmd_export(root: Path, args) -> int:
    root = main_root()
    words = list(args.words or [])
    if len(words) > 2:
        die("jig export [<public>] [<tag>]: at most a public and a tag", 2)
    tag = next((w for w in words if re.match(TAG_PATTERN, w)), None)
    rest = [w for w in words if w != tag]
    public = rest[0] if rest else None
    if len(rest) > 1:
        die(f"jig export [<public>] [<tag>]: {rest[1]} is no release tag", 2)
    if args.check:
        publics = links_of(Board.load(root).data).exports
        worst, tags = 0, set()
        if public is not None or len(publics) < 2:
            worst, at = export_check(root, public, tag)
            tags.add(at)
        elif not tag:
            die(f"this repo exports to {', '.join(publics)}: name the tag, `jig export --check <tag>`", 2)
        else:
            # Every public is checked and reported, one stopping short (no folder, no tag) included.
            for p in publics:
                print(f"{p}:", flush=True)
                try:
                    code, at = export_check(root, p, tag)
                    tags.add(at)
                except SystemExit as stop:
                    code = stop.code if isinstance(stop.code, int) else 1
                worst = max(worst, code)
        # The publisher's last step passing is the record that ends its checkout: after the last
        # public, since this may run from inside it.
        for at in tags if not worst else ():
            end_publish(at)
        return worst
    return export_write(root, public, tag)


def end_publish(tag: str) -> None:
    where = main_root() / scratch_path("publisher", tag)
    if not where.exists():
        return
    if Path(git("rev-parse", "--show-toplevel") or ".").resolve() == where.resolve():
        end_scratch(where, f"{tag} checked")
    elif problem := remove_checkout(where, scratch_path("publisher", tag)):
        die(f"{tag} checked, but {problem}")


def export_write(root: Path, public: str | None, tag: str | None) -> int:
    """Build a public from a release tag, scan it, build it, and commit it in the public clone,
    tagged; never push (rules-export.md, The export)."""
    board, name, pub, loc = export_setup(root, public)
    tag = tag or latest_tag(release_tags())
    if not tag:
        die("no release tag to export: `jig release` makes one", 2)
    ident = load_identity()
    if not ident:
        die(f"no {identity_file().as_posix()}: the export commits under the GitHub name and no-reply address "
            "`jig privacy identity --apply` saves", 2)
    spec, files, problems = export_of(root, tag, pub)
    if not problems and not spec["check"]:
        problems.append(f"{EXPORT}: {pub} has no `check`: the command that builds and tests the public")
    if git("status", "--porcelain", cwd=str(loc)):
        problems.append(f"{loc} has changes of its own: the export replaces every tracked file there")
    if git("rev-parse", "-q", "--verify", f"refs/tags/{tag}", cwd=str(loc)):
        problems.append(f"{loc} already has {tag}: `jig export --check {pub} {tag}` compares it")
    if problems:
        for p in problems:
            print(f"refused: {p}", file=sys.stderr)
        print("Nothing is written.", file=sys.stderr)
        return 2
    # HEAD too: a commit made by hand since the last export is still replaced.
    if (last := last_export(loc, tag)) and all(tree_at(loc, ref) == files for ref in (f"refs/tags/{last}", "HEAD")):
        print(f"{pub} is unchanged since {last}: {tag} gives it no commit and no tag.")
        return 0
    notes_rel = ((board.data.get("release") or {}).get("notes") or RELEASE_NOTES).replace("{version}", tag.lstrip("v"))
    notes = [(notes_rel, as_text(raw))] if (raw := show_blob(tag, notes_rel)) else []
    finds, binary = export_finds(files, notes, spec, export_terms(root, pub))
    if finds:
        print(f"refused: the export of {tag} holds what isn't for {pub}, and nothing is written:", file=sys.stderr)
        for f in finds:
            print(f"  {f}", file=sys.stderr)
        print(f"Cut it from the private repo (a private span, or the file listed private), or exempt "
              f"the path from that kind of find in {EXPORT}'s `allow` for {pub}, then release again.", file=sys.stderr)
        return 2
    rc, said = export_build(files, spec["check"])
    if rc:
        print(said.rstrip()[-4000:], file=sys.stderr)
        print(f"refused: `{spec['check']}` exited {rc} in a bare copy of the export of {tag}: {pub} "
              "doesn't build on its own. Nothing is written.", file=sys.stderr)
        return 2
    for f in [f for f in git_raw("-c", "core.quotePath=false", "ls-files", "-z", cwd=loc).split("\0") if f]:
        (loc / f).unlink(missing_ok=True)
    write_tree(loc, files)
    who = {"GIT_AUTHOR_NAME": ident["name"], "GIT_AUTHOR_EMAIL": ident["email"],
           "GIT_COMMITTER_NAME": ident["name"], "GIT_COMMITTER_EMAIL": ident["email"]}
    env = plain_env(**who)
    # Unsigned: a signature made with the owner's own key can carry their real address.
    unsigned = ["-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false"]
    for cmd in (["git", "add", "-A"], ["git", *unsigned, "commit", "-q", "--allow-empty", "-m", f"release {tag}"],
                ["git", *unsigned, "tag", "-a", tag, "-m", tag]):
        p = subprocess.run(cmd, cwd=loc, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode:
            die(f"{' '.join(cmd[:2])} in {loc}: {p.stderr.strip()}", 2)
    print(f"exported {tag} to {loc} as {git('rev-parse', '--short=12', 'HEAD', cwd=str(loc))}, tagged {tag}, "
          f"under {ident['name']} <{ident['email']}>; nothing is pushed.")
    print(git("show", "--stat", "--format=", "HEAD", cwd=str(loc)))
    if binary:
        print(f"Exported unscanned, as binary: {', '.join(binary)}")
    print(f"Read every changed line first: git -C {shlex.quote(loc.as_posix())} show HEAD\n"
          f"Then, on the owner's word: git -C {shlex.quote(loc.as_posix())} push --follow-tags")
    return 0


def export_check(root: Path, public: str | None, tag: str | None) -> tuple[int, str]:
    """(0, the tag) only when the public clone's commit at the tag is the export of the private tag,
    or it has no such tag because the release left its files as they were."""
    _, _, pub, loc = export_setup(root, public)
    tag = tag or latest_tag(release_tags(cwd=str(loc)))
    if not tag:
        die(f"{loc} has no release tag yet: `jig export {pub}` writes one", 2)
    _, files, problems = export_of(root, tag, pub)
    if problems:
        for p in problems:
            print(f"refused: {p}", file=sys.stderr)
        return 2, tag
    if not git("rev-parse", "-q", "--verify", f"refs/tags/{tag}", cwd=str(loc)):
        if (last := last_export(loc, tag)) and tree_at(loc, f"refs/tags/{last}") == files:
            print(f"{loc} has no {tag}, and needs none: it is unchanged since {last}")
            return 0, tag
        print(f"{loc} has no {tag}: not exported yet")
        return 1, tag
    there = tree_at(loc, f"refs/tags/{tag}")
    differ = sorted(p for p in set(files) | set(there) if files.get(p) != there.get(p))
    for p in differ:
        why = "only in the public" if p not in files else "not in the public" if p not in there else "differs"
        print(f"  {p}: {why}")
    print(f"{loc} at {tag} " + (f"differs from the export of {tag} in {len(differ)} file{'s' if len(differ) > 1 else ''}"
                                if differ else f"is the export of {tag}, file for file"))
    return int(bool(differ)), tag
