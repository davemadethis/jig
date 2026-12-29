"""What a page, a record or a root file may not name."""
from __future__ import annotations

import os
import posixpath
import re
from pathlib import Path

from jig.base.paths import DOCUMENTS_MAP, GLOSSARY, IDEAS, LOG, ROADMAP, is_idea, is_record
from jig.base.git import added_lines, at_rev, changed_paths, exists_at, in_index, main_root, matches
from jig.base.markdown import MD_LINK, clip, page_sections
from jig.items.items import is_item, item_id_of
from jig.pages.homes import document_paths, document_slug, documents_map, product_file
from jig.pages.checks import ROOT_DOCS
from jig.roadmap.plan import NO_PHASE, Snapshot, item_index, roadmap_holders
from jig.roadmap.states import family
from jig.roadmap.held import carried_items, ended_items


def documents_rules(trunk: str, staged: bool, guarded: list[str]) -> list[str]:
    """The hook's check of a document taken in: its map entry's commit holds the document, each
    part's id is an item, and a commit deleting a document adds its entry."""
    out: list[str] = []
    if DOCUMENTS_MAP not in guarded and not any(document_slug(p) for p in guarded):
        return out
    entries, out = documents_map(in_index(DOCUMENTS_MAP, staged))
    had = {e["slug"] for e in documents_map(at_rev(trunk, DOCUMENTS_MAP))[0]}
    known: set[str] | None = None
    for e in (e for e in entries if e["slug"] not in had):
        if not any(exists_at(e["commit"], p) for p in document_paths(e["slug"])):
            out.append(f"{DOCUMENTS_MAP}: {e['slug']}'s commit {e['commit'][:12]} doesn't hold "
                       f"{document_paths(e['slug'])[0]} or {document_paths(e['slug'])[1]}: name the last commit holding it")
        for p in e["parts"]:
            to = p["to"].strip()
            if to == "open" or to.lower().startswith("let go"):
                continue
            if known is None:
                snap = Snapshot(trunk)
                known = set(item_index(snap)) | set(ended_items(snap)) | set(carried_items(snap))
                known |= {item_id_of(in_index(f, staged)) for f in changed_paths(trunk, staged) if is_item(f)}
            if to not in known:
                out.append(f"{DOCUMENTS_MAP}: {e['slug']} part {p['part']!r} is taken by {to}, which "
                           "resolves to no item: an item's id, `open`, or `let go: <the owner's words>`")
    gone = {s for p in guarded if (s := document_slug(p)) and not in_index(p, staged)
            and p in document_paths(s)}
    have = {e["slug"] for e in entries}
    out += [f"{document_paths(s)[0]}: deleting a document adds its entry to {DOCUMENTS_MAP} in the same "
            "commit: its slug, the last commit holding it, and what took each part" for s in sorted(gone - have)]
    return out


# The one project heading survey and update list: jig's own retired `## Undefined`, which no
# product names. `## Status` or `## Roadmap` may be the product's own word (a status call, a
# state machine), so old text is not searched for them: whoever writes a page judges it.
def project_sections(text: str) -> list[str]:
    where = (f"parked work → an item under ## {NO_PHASE} in {ROADMAP} naming this page; "
             f"an open question → an idea in {IDEAS}/")
    return [f"## {name} is the project's: {where}"
            for name, _ in page_sections(text)[1:] if name.lower() == "undefined"]


def project_prose(text: str, sids: list[str] = ()) -> list[str]:
    """Lines naming the plan, outside fenced code, by what the hook refuses on an added line: a
    spec, handoff or roadmap path, or a scope id SIDS holds in code quotes. Old text predates
    the hook, and these are never product text; words that may be ("phase 3", a bare id,
    ROADMAP.md) aren't searched for."""
    out, fence = [], False
    finds = [PROJECT_PATHS, *scope_quoted(list(sids))]
    for n, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence:
            out += [f'line {n}: "{m.group(0).strip("`")}" names the plan: say what the product does '
                    f"today, and leave when to {ROADMAP}" for r in finds for m in r.finditer(line)]
    return out


# The project's files: a page or a decision entry that names one goes stale whenever the plan
# moves, and is released to pararepos as if it were the product (rules-docs.md, Documentation).
# These are never product text, so the hook refuses them, and survey lists them in old text;
# ROADMAP.md may be a product's own word, so nothing searches for it.
PROJECT_PATHS = re.compile(r"\.jig/project/specs/|\.jig/process/handoffs/|\.jig/project/roadmap\.json")

# The root documents, which docs never name (rules-docs.md, Documentation): the README is for
# outsiders and may point into docs/, and the rules files are agents', so the arrow runs one
# way. A path, with or without `§`: another repo's (`app/README.md`) or a folder's own README
# is no root document, so nothing may come before the name but `../`.
ROOT_DOC_NAMES = r"(?:README|AGENTS|CLAUDE|GEMINI|CHANGELOG)"
ROOT_DOC_PATH = re.compile(rf"(?<![\w./:-])(?:\.\./)*{ROOT_DOC_NAMES}\.md(?![\w/-])")
# Prose that names one without a path ("listed in the root README"): a hook can't judge it,
# so survey lists it.
ROOT_DOC_WORD = re.compile(rf"(?<![\w/-]){ROOT_DOC_NAMES}\b(?!\.md)")


def root_doc_named(path: str, line: str) -> str:
    """The root document LINE, in file PATH, names as a path, as written; '' for none. A
    Markdown link is relative to its file, so a page's link to its own folder's README.md names
    no root document; any other path is from the repo's root, as jig's pointers are."""
    spans = []
    for m in MD_LINK.finditer(line):
        spans.append(m.span("target"))
        target = m.group("target").split("#")[0]
        if target and "://" not in target and \
                posixpath.normpath(posixpath.join(os.path.dirname(path), target)) in ROOT_DOCS:
            return m.group("target")
    return next((m.group(0) for m in ROOT_DOC_PATH.finditer(line)
                 if not any(a <= m.start() < b for a, b in spans)), "")


def root_doc_mentions(path: str, text: str, frozen: set[int] = frozenset()) -> list[tuple[int, str]]:
    """(line number, line) for each line of TEXT, file PATH, that names a root document, as a
    path or in prose, but the FROZEN ones (0-based): a released change line can't be edited."""
    return [(n, line) for n, line in enumerate(text.splitlines(), 1)
            if n - 1 not in frozen and (root_doc_named(path, line) or ROOT_DOC_WORD.search(line))]


def scope_ids(text: str) -> list[str]:
    """Every holder `jig roadmap hold` may name: each scope, and each No phase list."""
    return list(roadmap_holders(text))


def scope_quoted(sids: list[str]) -> list[re.Pattern]:
    """A scope id in code quotes, which no product sentence writes: `alpha/screen`. Bare, the
    words may be the product's ("the v1/api endpoint"), so nothing searches for those."""
    return [re.compile(rf"`{re.escape(sid)}`") for sid in sids]


def root_doc_refusal(at: str, n: int, named: str, text: str) -> str:
    what = "the changelog" if at == LOG else "a decision record" if is_record(at) or is_idea(at) else "a page"
    return (f"{at} line {n} names {named}, a root document: {what} points only at docs, and the "
            f"root documents may point into docs/, never the other way"
            + (f"; a term is {GLOSSARY} § <term>" if "README.md" in named else "")
            + f": {clip(text.strip())}")


def boundary_rules(trunk: str, branch: str, staged: bool, paths: list[str],
                   meta: dict | None, not_docs: list[str] = ()) -> list[str]:
    """References run one way: a page or a decision record never names a spec, a handoff, the
    roadmap, or a scope of it. A roadmap is .jig/project/roadmap.json's, never a page."""
    out = []
    for f in paths:
        if f == ROADMAP or Path(f).name.lower() not in ("roadmap.md", "roadmap.json"):
            continue
        if f.startswith("docs/"):
            out.append(f"{f} is a roadmap among the product's pages: phases, scopes and parked work "
                       f"are the project's, and live in {ROADMAP} only")
    files = [f for f in paths if product_file(f, meta)]
    if not files:
        return out
    # On trunk the commit's own roadmap counts too, so a scope added with its page is known.
    fam = family(main_root(), trunk)
    # A pararepo planning from the metarepo's roadmap names its scopes no more than its own.
    sids = (scope_ids(fam.text) if fam.reads_meta else scope_ids(at_rev(trunk, ROADMAP))) \
        + (scope_ids(in_index(ROADMAP, staged)) if branch == trunk else [])
    names = scope_quoted(sids)
    for at, n, text in added_lines(trunk, staged, files):
        hit = PROJECT_PATHS.search(text) or next((m for r in names if (m := r.search(text))), None)
        if hit:
            what = "the changelog" if at == LOG else "a decision record" if is_record(at) or is_idea(at) else "a page"
            out.append(f"{at} line {n} names {hit.group(0)}, the project's: {what} describes the "
                       f"product, and a spec, a handoff or the roadmap cites it, never the other "
                       f"way: {clip(text.strip())}")
        elif (at == LOG or is_record(at) or is_idea(at) or (at.startswith("docs/") and not matches(at, not_docs))) \
                and (named := root_doc_named(at, text)):
            out.append(root_doc_refusal(at, n, named, text))
    return out
