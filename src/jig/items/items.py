"""An item's header, id and waits."""
from __future__ import annotations

import re
import secrets
import time
from pathlib import Path

from jig.base.paths import SPECS, STAGING
from jig.base.git import git
from jig.base.files import read_text, write_text

KINDS = ("spec", "doc", "decisions", "user-story", "feature-request", "feedback", "roadmap")
HEADER_KEYS = ("target", "kind", "change", "destination", "source")

# Every staged file and spec is an item: one id from the moment it is written to its end, its
# folder its state (staged in the staging folder, specced in the specs folder). The id is a ULID,
# made where the item is written with no coordination, so it names no repo and is never renumbered.
ULID = r"[0-7][0-9A-HJKMNP-TV-Z]{25}"
# An id: a ULID, or the form before them, a repo name, a dash and five or more digits, read
# (never written) until each repo's items are given ULIDs by hand; ended items keep it in history.
ITEM_ID = rf"(?:{ULID}|[A-Za-z0-9][\w.-]*-\d{{5,}})"
ITEM_KEYS = ("kind", "target", "change", "destination", "source")
# Retired keys: the folder says whether an item is staged, so neither is written or read.
RETIRED_ITEM_KEYS = ("staged", "status")
HEADER_BLOCK = re.compile(r"---\n(.*?)\n---\n?", re.S)


def is_item(path: str) -> bool:
    """A staged file or a spec, by its path from the root."""
    d, _, name = path.rpartition("/")
    return (d == STAGING and name.endswith(".md")) or is_spec(path)


def item_header(text: str) -> tuple[dict, str, bool]:
    """TEXT's header as a dict, the text after it, and whether it has one: the one reader of every
    `---` header jig writes, an item's or a message's. A value is the words after the line's first
    colon, quotes and all. What a key holds over more lines, or in a second line of its own, stays in
    its value after a line break, for split_values to refuse: nothing written is dropped."""
    text = text.replace("\r\n", "\n")
    m = HEADER_BLOCK.match(text)
    if not m:
        return {}, text, False
    head, key = {}, None
    for line in m.group(1).splitlines():
        k, sep, v = line.partition(":")
        if sep and (key is None or not re.match(r"[\s-]", line)):
            key = k.strip()
            head[key] = f"{head[key]}\n{v.strip()}" if key in head else v.strip()
        elif key is not None and line.strip():
            head[key] += "\n" + line
    return head, text[m.end():], True


def split_values(head: dict) -> list[str]:
    """Each key whose value isn't on one line: a block list, a bracket left open, a second line."""
    return [f"{k}: isn't on one line: write `a, b` on one line" for k, v in head.items()
            if "\n" in v or v.startswith("[") and v.count("[") > v.count("]")]


def unquoted(value: str) -> str:
    m = re.fullmatch(r"""(["'])((?:(?!\1).)*)\1""", value)
    return m.group(2) if m else value


def header_list(value: str | None) -> list[str]:
    """A header's list VALUE as its entries, each as written: what one means is the caller's. The
    brackets and quotes a model puts around one or all of them go."""
    return [e for x in re.split(r",|\n(?:\s*-\s)?", value or "") if (e := x.strip(" \t\"'`[]"))]


def new_item_id() -> str:
    """A ULID: 48 bits of the time in milliseconds, then 80 random, in Crockford base32."""
    n = (time.time_ns() // 1_000_000) << 80 | secrets.randbits(80)
    return "".join("0123456789ABCDEFGHJKMNPQRSTVWXYZ"[(n >> s) & 31] for s in range(125, -1, -5))


def is_item_id(item: str | None) -> bool:
    return bool(item) and bool(re.fullmatch(ITEM_ID, item))


def item_id_of(text: str) -> str:
    """The item's id, its header's; an item with none has none."""
    return item_header(text)[0].get("id", "")


def with_item_header(text: str, updates: dict) -> str:
    """TEXT with UPDATES set in its header, `id` first, other keys in place; a text with no header
    gets one. A key set to None is removed. What a key holds over more lines is written back as
    item_header read it, a second line of the key's own as one, for split_values to refuse still."""
    head, body, had = item_header(text)
    keys = list(head)
    for k, v in updates.items():
        if v is None:
            head.pop(k, None)
        else:
            head[k] = v
            if k not in keys:
                keys.append(k)
    order = (["id"] if "id" in head else []) + [k for k in keys if k != "id" and k in head]
    lines = []
    for k in order:
        first, *more = head[k].split("\n")
        lines += [f"{k}: {first}", *(x if re.match(r"[\s-]", x) else f"{k}: {x}" for x in more)]
    return "---\n" + "".join(f"{x}\n" for x in lines) + "---\n" + (body if had else text)


def spec_item_defaults(path: str, text: str) -> dict:
    """The header a spec written with none gets: a spec for this repo, landed where it is, its
    source its first `Source:` line's words."""
    m = re.search(r"(?m)^Source:[ \t]*(.*)$", text)
    return {"kind": "spec", "target": "this", "change": "new", "destination": path,
            "source": (m.group(1).strip() if m else "") or "this repo"}


def id_items(root: Path, paths: list[str]) -> list[tuple[str, str]]:
    """A ULID for each item at PATHS (from ROOT) with no id; a spec with no header gets the spec's
    whole. Returns (path, new id) for each given."""
    out = []
    for p in sorted(paths):
        f = root / p
        if not f.is_file():
            continue
        text = read_text(f)
        head, _, had = item_header(text)
        if head.get("id"):
            continue
        new = new_item_id()
        updates = {"id": new}
        if not had and is_spec(p):
            updates.update(spec_item_defaults(p, text))
        write_text(f, with_item_header(text, updates))
        out.append((p, new))
    return out


def item_renames(staged: bool) -> dict[str, str]:
    """Each item the change moves, new path to old: git's rename detection, so a staged file
    moved into the specs folder and filled in is still one item."""
    args = ["--cached"] if staged else []
    out = {}
    for line in git("-c", "core.quotePath=false", "diff", "-M", "--name-status", *args, "HEAD").splitlines():
        st, *ps = line.split("\t")
        if st.startswith("R") and len(ps) == 2:
            out[ps[1]] = ps[0]
    return out


def body_top(text: str) -> str:
    """TEXT above its first `## ` section: where a spec's header lines are, not its prose."""
    return text.split("\n## ", 1)[0]


def bare_path(dest: str) -> bool:
    """A header's destination is a path and nothing else: prose around it is never guessed at.
    A space counts as prose: "see docs/x.md" would otherwise land as a file of that name."""
    return dest.endswith(".md") and not re.search(r"[\s:,;]", dest)


# Another repo's item as an `after:` names it, `<repo>:<item id>`: the colon tells it from a
# roadmap ref, whose parts a `/` joins.
REPO_ITEM = re.compile(rf"([^\s:/]+):({ITEM_ID})")


def after_file(name: str, phases=()) -> bool:
    """Whether an `after:` entry is a file's name rather than a roadmap ref, an item's id or
    another repo's item: a ref is one of PHASES or holds a `/`. One holding a `:` is never a file,
    and one holding a space only when it ends in `.md`, so words after a name, or another repo's file,
    are refused as a ref to nothing instead of waiting for no file."""
    return ":" not in name and (name.endswith(".md")
                                or not (name in phases or re.search(r"[/\s]", name) or re.fullmatch(ULID, name)))


def after_names(head: dict, phases=()) -> list[str]:
    """The files this item waits for, `a` read as `a.md` since items are Markdown."""
    return [Path(n).name.removesuffix(".md") + ".md"
            for n in header_list(head.get("after")) if after_file(n, phases)]


def after_repos(head: dict) -> list[str]:
    """The other repos' items this item waits for, `<repo>:<item id>`, as written."""
    return [n for n in header_list(head.get("after")) if REPO_ITEM.fullmatch(n)]


def after_refs(head: dict, phases=()) -> list[str]:
    """The roadmap refs and item ids this item's `after:` names, as written."""
    return [n for n in header_list(head.get("after")) if not after_file(n, phases) and not REPO_ITEM.fullmatch(n)]


def after_strays(head: dict, phases) -> list[str]:
    """Each `after:` entry that can be neither a file nor a ref: words with a space naming no phase."""
    return [n for n in after_refs(head, phases) if n not in phases and "/" not in n and not re.fullmatch(ULID, n)]


STAGED_CITE = re.compile(rf"{re.escape(STAGING)}/[A-Za-z0-9][\w.-]*")


def is_spec(path: str) -> bool:
    # _template.md is the shape a spec starts from, not a task: its placeholder takes nothing.
    # Directly in the folder: a spec's attachments (`specs/x/report.md`) are no spec.
    return path.startswith(SPECS) and "/" not in path[len(SPECS):] and path.endswith(".md") \
        and not Path(path).name.startswith("_")


OLD_ENTRY_IN_JSON = re.compile(r'(?<=["/])(staged|spec):([A-Za-z0-9][\w.-]*)(?=")')
