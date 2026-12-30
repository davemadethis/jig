"""Staged files on disk, and the folder of attachments beside one."""
from __future__ import annotations

import posixpath
import re
import shutil
import tempfile
from pathlib import Path

from jig.base.paths import ROADMAP, STAGING
from jig.base.git import exists_at
from jig.base.files import read_text
from jig.registry.registry import repos_file
from jig.items.items import (
    HEADER_KEYS, KINDS, RETIRED_ITEM_KEYS, is_item_id, item_header, split_values)


def feedback_dir() -> Path:
    """Where a tool report waits when the jig repo isn't in repos.json: beside that list, so
    it survives a cleared temp folder and the same `jig staging` finds it from any repo."""
    return repos_file().parent / "feedback"


def staged_files(root: Path) -> list[Path]:
    d = root / STAGING
    # Markdown only: a .DS_Store or an editor's swap file is not a staged file.
    return sorted(f for f in d.iterdir() if f.is_file() and f.suffix == ".md") if d.exists() else []


# A staged doc `x.md` may carry its attachments (a screenshot, a report) in a folder `x/` beside
# it, as a page holding other files sits in a folder named for it. The folder is no item: it is
# held, landed, forwarded and dropped with its doc, in the same commit.
def attachments_of(path: Path) -> Path | None:
    """The folder of attachments beside the staged doc at PATH, if it has one."""
    d = path.parent / path.stem
    return d if d.is_dir() else None


def orphan_attachments(root: Path) -> list[Path]:
    """Folders in staging with no doc of their name beside them."""
    d = root / STAGING
    return sorted(x for x in d.iterdir() if x.is_dir() and not (d / f"{x.name}.md").is_file()) if d.is_dir() else []


def attachment_links(text: str, old: str, new: str, to: str) -> str:
    """TEXT, the doc landed at TO, with its links into the attachments folder named OLD pointing
    at NEW, the folder's place beside it: a staging path becomes NEW's path, and a link relative
    to the doc (`](x/…)`, `<x/…>`) is made relative to TO."""
    text = text.replace(f"{STAGING}/{old}/", f"{new}/")
    rel = posixpath.relpath(new, posixpath.dirname(to) or ".")
    rel = "" if rel == "." else rel + "/"
    # Inline (`](x/…)`), angle (`<x/…>`) and reference-style (`[a]: x/…`) links.
    return re.sub(rf"(\]\(|<|^ {{0,3}}\[[^\]\n]+\]:[ \t]*)(?:\./)?{re.escape(old)}/", lambda m: m.group(1) + rel, text, flags=re.M)


def attachments_landing(to: str) -> str:
    """Where a doc landed at TO keeps its attachments: a folder named for it beside it, or the
    page's own folder when it already sits in one named for it."""
    d, stem = posixpath.dirname(to), posixpath.splitext(posixpath.basename(to))[0]
    return d if posixpath.basename(d) == stem else posixpath.join(d, stem)


def read_staged(path: Path) -> tuple[dict, str, list[str]]:
    """The header, the body, and what's wrong."""
    head, body, had = item_header(read_text(path, errors="replace"))
    if not had:
        return {}, body, ["no header"]
    bad = [f"no {k}" for k in HEADER_KEYS if not head.get(k)] + split_values(head)
    if head.get("kind") and head["kind"] not in KINDS:
        bad.append(f"kind {head['kind']!r} is not one of {', '.join(KINDS)}")
    if head.get("kind") == "feedback" and not head.get("from"):
        bad.append("no from: a report names the repo it came from")
    if head.get("kind") == "feedback" and not any(v for k, v in head.items() if re.fullmatch(r"[a-z]+_version", k)):
        bad.append("no <flavor>_version (jig_version for jig): a report names the copy of the tool it is on")
    if head.get("change") and head["change"] not in ("new", "update"):
        bad.append(f"change {head['change']!r} is not new or update")
    bad += [f"{k}: an item's folder is its state, so its header never says {k}; delete the line"
            for k in RETIRED_ITEM_KEYS if k in head]
    if head.get("id") and not is_item_id(head["id"]):
        bad.append(f"id {head['id']!r} is no id: delete its `id:` line, then `jig item id` gives the item one")
    if head.get("kind") == "roadmap" and head.get("destination") and head["destination"] != ROADMAP:
        bad.append(f"destination {head['destination']!r}: a roadmap change lands in {ROADMAP} only")
    if "moved-from" in head:
        if not re.fullmatch(r"[\w.-]+", head["moved-from"]):
            bad.append(f"moved-from {head['moved-from']!r} is not a repo's name alone, as `jig repos` prints it")
        if head.get("kind") != "spec" or head.get("change") != "new":
            bad.append("moved-from: what comes from another repo is staged as a new spec (`kind: spec`, `change: new`)")
        if head.get("target") == "this":
            bad.append("moved-from with target this: name this repo, as the sender's spec does to wait on it")
        if not head.get("id"):
            bad.append("moved-from with no id: the sender's spec waits on this one by its id; `jig item id` gives it one")
    if head.get("kind") == "roadmap" and head.get("change") == "new":
        bad.append(f"change new: a roadmap change is `change: update` to {ROADMAP}")
    return head, body, bad


def no_landing(path: Path) -> str:
    return (f"{path.stem}/ holds {path.name}'s attachments, and resolving it lands no doc for them to sit beside: "
            f"move what the work needs beside the page or spec that carries it, delete {path.stem}/ "
            "(`git rm -r` once held), then resolve again")


def attachments_clash(root: Path, att: Path, landing: str) -> str:
    """The first file of ATT that would land on one already at LANDING, from ROOT; "" for none."""
    return next((f"{landing}/{f.relative_to(att).as_posix()}" for f in sorted(att.rglob("*"))
                 if f.is_file() and (root / landing / f.relative_to(att)).exists()), "")


def set_aside(att: Path) -> Path:
    """ATT moved into a new temporary folder, out of the working tree; its new path."""
    out = Path(tempfile.mkdtemp(prefix="jig-attachments-")) / att.name
    shutil.move(str(att), out)
    return out


def in_head(rel: str) -> bool:
    """Whether the last commit has anything at REL."""
    return bool(exists_at("HEAD", rel))


def move_attachments(root: Path, att: Path, landing: str) -> None:
    """ATT's files into LANDING, from ROOT, the folder emptied and gone."""
    for f in sorted(att.rglob("*")):
        if f.is_file():
            out = root / landing / f.relative_to(att)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(f), out)
    shutil.rmtree(att)
