"""Designers and sketchers: their folders, pointers and marks."""
from __future__ import annotations

import os
import re
from collections import Counter
from pathlib import Path

from jig.base.paths import INBOX, STAGING
from jig.base.git import die
from jig.base.files import read_text, shell_word, write_text
from jig.registry.registry import (
    checkout_of, host_path, load_repos, name_key, path_map, print_path_map, repo_matches, save_repos,
    shown_path, stored_path, unknown_repo, unreadable, warn_near_duplicates)
from jig.family.family import FamilyRecord, family_record, kind_of, listed_config
from jig.family.names import entry_of
from jig.items.attachments import read_staged, staged_files

DESIGNER_PARTS = ("record", "drafts", "staged")
SKETCH_MARKS = ("taken", "declined", "parked", "staged by the sketcher")
SKETCHER_FILES = ("record.md", "handoff.md")   # the sketcher's own, in its folder: no sketch


def designer_pointers(repos: dict) -> list[tuple[str, str | None, str]]:
    """Every designer pointer in the list: (repo, product or None for the repo's own, folder).
    `designer` is the repo's own and `product_designers` sits beside it."""
    out = []
    for n, e in sorted(repos.items()):
        if isinstance(e.get("designer"), str) and e["designer"]:
            out.append((n, None, e["designer"]))
        pd = e.get("product_designers")
        for p, f in sorted((pd if isinstance(pd, dict) else {}).items()):
            if isinstance(f, str) and f:
                out.append((n, p, f))
    return out


def designer_sharers(repos: dict, name: str, product: str | None, folder: Path) -> list[tuple[str, str | None]]:
    """The other designers whose pointer is FOLDER: a list an older jig wrote may hold two."""
    return [(n, p) for n, p, f in designer_pointers(repos)
            if (n, p) != (name, product) and host_path(f).resolve() == folder.resolve()]


def designer_args(repo: str, product: str | None) -> str:
    return shell_word(repo) + (f" --product {shell_word(product)}" if product else "")


def shared_folder_way_out(name: str, product: str | None, other: tuple[str, str | None]) -> str:
    """One folder, one designer: the two ways out the owner picks between, each as its command."""
    return (f"one should become the other's sketcher (`jig designer {designer_args(name, product)} --drop`, "
            f"then `jig sketcher {designer_args(*other)} --name <slug>`), or take a folder of its own (`jig designer {designer_args(name, product)} --folder <path>`, "
            f"outside every repo)")


def designer_label(repo: str, product: str | None) -> str:
    return f"{repo}'s designer" + (f" for {product}" if product else "")


def product_match(entry: dict, product: str) -> str | None:
    """The product designer a typed name finds on an entry, by the repo name rule: case ignored,
    and a name that matches only without its punctuation refused, naming the near one."""
    pd = entry.get("product_designers")
    names = sorted(pd) if isinstance(pd, dict) else []
    for p in names:
        if p.casefold() == product.casefold():
            return p
    for p in names:
        if name_key(p) == name_key(product):
            die(f"refused: {product!r} isn't a product designer of this repo: did you mean {p}? A name "
                "that matches only without its punctuation is refused", 2)
    return None


def find_repo_entry(typed: str, product: str | None, cmd: str) -> tuple[dict, str]:
    """The repo entry a typed name finds, for `cmd`, whose own name the hint carries: a sketcher
    is never pointed at `jig designer`, which writes user config."""
    repos = load_repos()
    found = repo_matches(typed)
    if len(found) != 1:
        hint = "" if product or found else \
            f"; for something designed inside a repo, `jig {cmd} <repo> --product {typed}`"
        die(f"refused: {unknown_repo(typed)}{hint}", 2)
    return repos, found[0]


def sketch_marks(folder: Path) -> list[tuple[str, str, str]]:
    """The designer's marks, each (path, mark, its date or ""). They live in `record/sketches.md`,
    which only the designer writes, so a live sketcher never races the designer for one file."""
    marks = folder / "record" / "sketches.md"
    if not marks.is_file():
        return []
    line = re.compile(r"^\s*[-*]\s+`?(sketches/[^`]+?)`?\s*:\s*(" + "|".join(SKETCH_MARKS)
                      + r")\b(?:\s+(\d{4}-\d{2}-\d{2})\b)?")
    return [(m.group(1).strip(), m.group(2), m.group(3) or "")
            for m in map(line.match, read_text(marks).splitlines()) if m]


def sketch_folders(folder: Path) -> list[Path]:
    base = folder / "sketches"
    return [d for d in sorted(base.iterdir()) if d.is_dir() and not d.name.startswith(".")] if base.is_dir() else []


def sketches(folder: Path) -> dict[str, list[str]]:
    """Each sketch folder's unmarked sketches, as paths relative to the designer's folder. A
    sketch is any file under `sketches/<slug>/` but the sketcher's own files and hidden names."""
    marked = {path for path, _, _ in sketch_marks(folder)}
    out: dict[str, list[str]] = {}
    for d in sketch_folders(folder):
        out[d.name] = []
        for f in sorted(d.rglob("*")):
            rel = f.relative_to(d)
            if not f.is_file() or rel.as_posix() in SKETCHER_FILES or any(p.startswith(".") for p in rel.parts):
                continue
            path = f.relative_to(folder).as_posix()
            if path not in marked:
                out[d.name].append(path)
    return out


def print_sketch_folders(folder: Path, skip: str | None = None) -> None:
    open_ = [(s, len(fs)) for s, fs in sketches(folder).items() if fs and s != skip]
    print("sketch folders with an unmarked sketch: " + ("none" if not open_ else ""))
    for s, n in open_:
        print(f"  sketches/{s}/ ({n} unmarked)")


def print_sketcher_staged(folder: Path) -> None:
    """What the sketchers' records list under `## Staged` and the designer hasn't marked. A mark
    answers one line, by its file and date: the same file staged again, or to a second repo the
    same day, is news again. A line in another shape is printed as it is, since the designer has
    no other word of it."""
    seen = Counter((path, day) for path, mark, day in sketch_marks(folder) if mark == "staged by the sketcher")
    lines = []
    for d in sketch_folders(folder):
        record, inside = d / "record.md", False
        for ln in read_text(record).splitlines() if record.is_file() else []:
            if ln.startswith("#"):
                inside = ln.strip().lower() == "## staged"
            elif inside and ln.strip():
                m = re.match(r"^\s*[-*]\s+`?([^`]+?)`?\s*:\s*([^\s:][^:]*?)\s+(\d{4}-\d{2}-\d{2})\b", ln)
                if not m:
                    lines.append(f"  sketches/{d.name}/record.md: not `- <file>: <target> <date>`: {ln.strip()}")
                    continue
                path, day = f"sketches/{d.name}/{m.group(1)}", m.group(3)
                if seen[path, day]:
                    seen[path, day] -= 1
                else:
                    lines.append(f"  {path}: {m.group(2)} {day}")
    print("staged by a sketcher, unmarked: " + ("none" if not lines else ""))
    for ln in lines:
        print(ln)


def print_read_marks(repos: dict, name: str) -> None:
    """Which repos a designer, and its sketchers, may read: its own; with a metarepo, that
    metarepo and its other pararepos; for a metarepo, its pararepos. A repo that isn't here is
    marked unreadable: what it is can't be told."""
    here = checkout_of(repos[name])
    rec = family_record(here) if kind_of(listed_config(name) or {}) != "ortho" else FamilyRecord(name)
    meta_name = rec.head or None
    meta = entry_of(meta_name) if meta_name else None
    paras = set(rec.members)
    print("repos:")
    for n, e in sorted(repos.items()):
        if n == name:
            mark = "yours"
        elif meta and n == meta:
            mark = "reads: its metarepo"
        elif meta and n in paras:
            mark = f"reads: a pararepo of {meta}"
        else:
            mark = "on request"
        if not os.path.isdir(checkout_of(e)):
            mark = ("" if mark == "on request" else f"{mark}, ") + f"unreadable here: {e['path']}"
        print(f"  {n:<24} {mark}")
    if not os.path.isdir(here):
        print(f"  ({name}'s checkout can't be read here, so its family isn't known, and no repo is marked as one it reads)")
    if meta_name and not meta:
        print(f"  ({name}'s metarepo, {meta_name}, isn't a single entry in the list: {unknown_repo(meta_name)})")


def cmd_designer(args) -> int:
    """Make the calling session a designer: the repo's own, or with --product the designer of one
    thing designed in it. Its folder lives outside every repo, the pointer to it on the repo's
    entry in the owner's list; this prints the facts the list and folders give. How a designer
    works is its skill's."""
    print_path_map()
    repos, name = find_repo_entry(args.repo, args.product, "designer")
    entry = repos[name]
    warn_near_duplicates(repos, name)
    product = None
    if args.product is not None:
        if not args.product.strip():
            die("refused: --product needs a name", 2)
        product = product_match(entry, args.product) or args.product.strip()
    current = entry.get("designer") if product is None else (entry.get("product_designers") or {}).get(product)
    if args.drop:
        return drop_designer(repos, name, product, current, bool(args.folder))
    # STORED is what the list holds, FOLDER where this host keeps it.
    if args.folder:
        folder = host_path(args.folder).resolve()
        stored = stored_path(folder)
    elif isinstance(current, str) and current:
        stored = Path(current).as_posix()
        folder = host_path(stored)
    else:
        # Beside the others, so the designers' parent folder is named once, by the first --folder.
        others = sorted({Path(f).parent for _, _, f in designer_pointers(repos)})
        if not others:
            die(f"refused: no designer folder is set for any repo yet: pass --folder <path>, outside "
                "every repo", 2)
        stored = (others[0] / (f"{name}-{product}" if product else name)).as_posix()
        folder = host_path(stored)
    for n, e in sorted(repos.items()):
        # The stored paths too: a checkout this host can't read is still one.
        if any(f == repo or repo in f.parents for f, repo in ((folder, checkout_of(e).resolve()),
                                                              (Path(stored), Path(e["path"])))):
            die(f"refused: {stored} is inside {n}'s checkout; a designer's folder lives outside every repo", 2)
    # One folder, one designer: a second pointer to it would hand one record to two sessions.
    # A pair an older jig wrote is refused from either side, naming both and the way out.
    shared = isinstance(current, str) and current and host_path(current).resolve() == folder.resolve()
    for n, p in designer_sharers(repos, name, product, folder):
        # Only a pointer already on the shared folder is one to drop: another --folder is no clash.
        die(f"refused: {stored} is {designer_label(n, p)}'s folder"
            + (f" and {designer_label(name, product)}'s too; each designer has its own: "
               f"{shared_folder_way_out(name, product, (n, p))}" if shared else "; each designer has its own"), 2)
    paired = Path(stored).expanduser().as_posix() in (s for s, _ in path_map())
    if not args.folder and not os.path.isdir(folder if paired else folder.parent):
        # Made fresh, it would be an empty folder on this host in place of the owner's.
        die(f"refused: nothing is made: {unreadable(stored)}", 2)
    made = []
    for part in DESIGNER_PARTS:
        if not (folder / part).is_dir():
            (folder / part).mkdir(parents=True, exist_ok=True)
            made.append(f"{part}/")
    if not (folder / "handoff.md").exists():
        write_text(folder / "handoff.md", f"# Handoff: {designer_label(name, product)}\n")
        made.append("handoff.md")
    if product is None:
        entry["designer"] = stored
    else:
        pd = entry.get("product_designers")
        entry["product_designers"] = {**(pd if isinstance(pd, dict) else {}), product: stored}
    save_repos(repos)
    print(f"designer for {name}" + (f", product {product}" if product else "") + f": {shown_path(stored)}")
    print(f"  holds: {', '.join(sorted(p.name + ('/' if p.is_dir() else '') for p in folder.iterdir()))}")
    print(f"  created: {', '.join(made) if made else 'nothing (all there already)'}")
    print(f"  names itself in source: and from: as {designer_label(name, product)}")
    others = [(p, f) for n, p, f in designer_pointers(repos) if n == name and p != product]
    print(f"{name}'s other designers: " + ("none" if not others else ""))
    for p, f in others:
        print(f"  {designer_label(name, p):<32} {shown_path(f)}")
    print_sketch_folders(folder)
    print_sketcher_staged(folder)
    print_read_marks(repos, name)
    here = checkout_of(entry).resolve()
    if not os.path.isdir(here):
        print(f"staged in {name}, and whether it has {STAGING}/ and {INBOX}/: not known, {unreadable(entry['path'])}")
        return 0
    staged = staged_files(here)
    print(f"staged in {name}: " + ("nothing" if not staged else ""))
    for f in staged:
        print(f"  {f.name:<32} source: {read_staged(f)[0].get('source') or '(none)'}")
    print(f"{name} has {STAGING}/: {'yes' if (here / STAGING).is_dir() else 'no (`jig update` there adds it)'}; "
          f"{INBOX}/: {'yes' if (here / INBOX).is_dir() else 'no (`jig update` there adds it)'}")
    return 0


def drop_designer(repos: dict, name: str, product: str | None, current, folder_too: bool) -> int:
    """Remove one designer's pointer, leaving its folder and files where they are: a designer that
    becomes another's sketcher frees the folder they shared for the one that stays."""
    if folder_too:
        die("refused: --drop removes the pointer, and --folder sets one: pass one of them", 2)
    label = designer_label(name, product)
    if not (isinstance(current, str) and current):
        die(f"refused: {label} has no folder to drop", 2)
    entry = repos[name]
    if product is None:
        del entry["designer"]
    else:
        pd = dict(entry.get("product_designers") or {})
        pd.pop(product, None)
        if pd:
            entry["product_designers"] = pd
        else:
            entry.pop("product_designers", None)
    save_repos(repos)
    print(f"dropped {label}: its pointer is gone, and {current} is left as it was")
    return 0


def cmd_sketcher(args) -> int:
    """Make the calling session a sketcher for one designer: its own sub-folder of the designer's
    folder. It finds the designer by the designer's lookup and writes nothing to the repos list:
    a sketcher exists only on disk, so a session may start one from a sentence."""
    print_path_map()
    repos, name = find_repo_entry(args.repo, args.product, "sketcher")
    entry = repos[name]
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", args.name or ""):
        die(f"refused: {args.name!r} isn't one folder name: letters, digits, '.', '_' and '-', "
            "starting with a letter or digit", 2)
    product = product_match(entry, args.product) if args.product else None
    folder = entry.get("designer") if not args.product else \
        (entry.get("product_designers") or {}).get(product) if product else None
    if not (isinstance(folder, str) and folder):
        cmd = f"/jig:designer {name}" + (f" --product {args.product}" if args.product else "")
        named = [p for n, p, _ in designer_pointers(repos) if n == name and p]
        also = f"; {name}'s product designers: {', '.join(named)} (`--product <name>`)" if named else ""
        die(f"refused: {designer_label(name, args.product)} isn't set up: start the designer first: `{cmd}`{also}", 2)
    stored, folder = Path(folder).as_posix(), host_path(folder)
    if not os.path.isdir(folder):
        die(f"refused: nothing is made: {unreadable(stored)}", 2)
    sketch = folder / "sketches" / args.name
    made = []
    if not sketch.is_dir():
        sketch.mkdir(parents=True)
        made.append(f"sketches/{args.name}/")
    who = f"sketcher {args.name} for {designer_label(name, product)}"
    for f, text in zip(SKETCHER_FILES, (
            f"# Record: {who}\n\n## Made\n\n## The owner's words, confirmed\n\n## Open\n\n## Staged\n\n## Change log\n",
            f"# Handoff: {who}\n")):
        if not (sketch / f).exists():
            write_text(sketch / f, text)
            made.append(f"sketches/{args.name}/{f}")
    print(f"{who}: {shown_path(f'{stored}/sketches/{args.name}')}")
    print(f"  created: {', '.join(made) if made else 'nothing (all there already)'}")
    print(f"designer's folder: {shown_path(stored)} (read its record/; write only in your own folder)")
    print_sketch_folders(folder, skip=args.name)
    print_read_marks(repos, name)
    return 0
