"""The forms a page's path may take."""
from __future__ import annotations

import os
from pathlib import Path

from jig.board.board import config_of, is_meta
from jig.board.map import read_systems_text

# The vendor documents a page leans on (datasheets, a dev board's spec sheet, app notes) sit in
# a folder of this name inside the page's folder; one two pages use sits in the datasheets/ of
# the nearest folder both share, docs/datasheets/ at the top: a per-page copy would drift.
# Reserved at any depth: never a subsystem, never a page's home.
DATASHEETS = "datasheets"


def reference_file(path: str, have: set[str] | None = None) -> bool:
    """Under a datasheets/ folder: a vendor's document, never a page. Given HAVE, only where
    rules-docs.md homes one, in a page's folder or at docs/datasheets/: an orphan datasheets/ folder
    is reported, not invisible. Without HAVE, any datasheets/ folder under docs/, which is
    enough to say a file is no page."""
    parts = path.split("/")
    if parts[0] != "docs" or DATASHEETS not in parts[1:-1]:
        return False
    if have is None:
        return True
    i = parts.index(DATASHEETS, 1)
    return i == 1 or bool(folder_owner("/".join(parts[:i]), have))


# A metarepo's docs tree has one level more than a code repo's: docs/<genre>/<page>, where a
# genre categorizes the ecosystem it defines (rules-docs.md, Genre folders). None in a code
# repo; in a metarepo, the genres systems.json declares, or () when any folder under docs/ is one.
# Set from the repo once, by doc_homes, so the tree helpers below read one layout throughout.
GENRES: tuple[str, ...] | None = None


def load_genres(root: Path) -> None:
    global GENRES
    GENRES = None
    if is_meta(root):
        g = config_of(read_systems_text(root)).get("genres")
        GENRES = tuple(x for x in g if isinstance(x, str)) if isinstance(g, list) else ()


def genre_level(d: str) -> bool:
    """docs/<x> in a metarepo: a genre's place, which holds pages but is no page's folder."""
    return GENRES is not None and d.startswith("docs/") and d.count("/") == 1


def genre_dir(d: str) -> bool:
    """A metarepo's genre folder, declared, or any when systems.json declares none."""
    return genre_level(d) and (not GENRES or d[len("docs/"):] in GENRES)


def page_root(d: str) -> bool:
    """Where a top-level page sits flat: docs/ in a code repo, a genre folder in a metarepo."""
    return genre_dir(d) if GENRES is not None else d == "docs"


def folder_page(path: str) -> bool:
    """docs/<...>/<name>/<name>.md: a page named for its folder, the shape of a page that holds
    other files. A page with nothing else to hold is flat (flat_page)."""
    parts = path.split("/")
    return (parts[0] == "docs" and len(parts) >= 3 and parts[-2] == Path(path).stem
            and not reference_file(path))


def page_folder(path: str) -> str:
    """The folder a page stands for, which the depth rule counts: docs/a/b for docs/a/b/b.md
    and for a flat docs/a/b.md alike."""
    return os.path.dirname(path) if folder_page(path) else path[:-len(".md")]


def folder_owner(d: str, have: set[str]) -> str:
    """The page that folder D stands for, in either form: d/<name>.md, or d.md still flat
    beside the folder it has started to fill (survey says to move it in). Empty for none."""
    name = os.path.basename(d)
    if name == DATASHEETS or "/" not in d or genre_level(d):
        return ""
    return next((p for p in (f"{d}/{name}.md", f"{d}.md") if p in have), "")


def page_forms(path: str) -> tuple[str, ...]:
    """A docs page's two forms, flat and in its folder: one page, whichever the tree holds.
    docmap keys and boards entries name it in either, so a branch can grow the folder with a
    git mv alone, since the systems map is trunk's (R5)."""
    if not (path.startswith("docs/") and path.endswith(".md")) or reference_file(path):
        return (path,)
    d = page_folder(path)
    return (f"{d}.md", f"{d}/{os.path.basename(d)}.md")


def same_page(a: str, b: str) -> bool:
    return a in page_forms(b)
