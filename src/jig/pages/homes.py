"""The one home of each kind of document: notes, documents, promises and guides."""
from __future__ import annotations

import json
import os
import posixpath
import re
import urllib.parse
from pathlib import Path

from jig.base.paths import (
    DECISIONS, DIR, DOCUMENTS, DOCUMENTS_MAP, LOG, NOTES, PROMISES, RULES_DIR, is_idea, is_record)
from jig.base.git import at_rev, base, git, grep_hits, in_index, matches
from jig.base.files import read_text
from jig.base.markdown import (
    MD_INLINE, MD_REFDEF, clip, heading_slug, link_targets, md_section, page_sections,
    section_items, wraps)
from jig.board.board import Board, is_meta
from jig.board.map import OLD_SYSTEMS, SYSTEMS, read_systems_text, systems_docmap
from jig.family.family import load_meta
from jig.items.items import header_list, unquoted
from jig.systems.owners import TOOL_DIRS, TOOL_EXT, code_endings, system_files, systems_of
from jig.systems.forms import reference_file, same_page
from jig.pages.checks import ROOT_DOCS

# Each section of PROMISES and the letter its ids take.
PROMISE_KINDS = {"Users": "U", "Principles": "P", "Hard rules": "H", "Invariants": "I", "Dependencies": "K"}
PROMISE_ID = re.compile(r"^[-*+][ \t]+\**([UPHIK]\d+)\b\**")
# A page's `## Invariants` entry once the list moved: a pointer, `promises.md` and the ids.
# A template's pointer holds its id as a `<…>` placeholder, which points at nothing until filled.
INVARIANT_POINTER = re.compile(r"^`?(?:[\w./-]*/)?promises\.md`?(?:\s*§)?\s+(?:I\d+(?:\s*,\s*I\d+)*|<[^<>\n]+>)\.?$")
# A guide's header line: the page sections it explains, `docs/<page>.md § <section>`, comma-separated.
DRAWS_ON = re.compile(r"^Draws on:[ \t]*(.*)$", re.M)
# Where a stray goes by its name: simple lists the owner approves, not a reader of its text. A
# word in a file's name or folder names it a note or a report.
NOTE_WORDS = ("setup", "notes", "note", "checklist", "owner", "asks")
REPORT_WORDS = ("report", "reports", "research", "findings", "analysis", "audit", "results")
# The headings that hold promises; outside PROMISES, update proposes moving what is under them.
PROMISE_HEADS = re.compile(r"^ {0,3}#{1,6}[ \t]+(Principles|Hard rules|Invariants|Dependencies|"
                           r"Approved dependencies)[ \t#]*$", re.M | re.I)


def guide_paths(root: Path) -> list[str]:
    """The guides the systems map lists."""
    try:
        sm = json.loads(read_systems_text(root) or "{}")
    except ValueError:
        return []
    g = sm.get("guides") if isinstance(sm, dict) else None
    return [x for x in g if isinstance(x, str)] if isinstance(g, list) else []


def draws_on(text: str) -> list[tuple[str, str]]:
    """A guide's `Draws on:` sources, each (page, section); section '' for a whole page."""
    m = DRAWS_ON.search(text)
    out = []
    for part in (m.group(1).split(",") if m else []):
        page, _, sec = part.strip().strip("`").partition("§")
        page = page.strip().strip("`")
        if page:
            out.append((page, sec.strip().strip("`")))
    return out


GUIDE_DATE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")


def guide_problems(guide: str, read) -> list[str]:
    """What a guide does against its sources: a `Draws on:` section that isn't there, a figure, a
    constant's name or a quoted limit a source holds (restated, it drifts), and a link whose page
    or anchor isn't there. READ gives a path's text, '' when absent. A diagram the guide links (an
    SVG, a Mermaid file) is read with it, under the same check."""
    text = read(guide)
    srcs = draws_on(text)
    out = [] if srcs else [f"{guide}: a guide's header line is `Draws on:`, the page § sections it explains"]
    body = DRAWS_ON.sub("", text)
    for t in link_targets(guide, text):
        if t.endswith((".svg", ".mmd", ".mermaid")) and read(t):
            body += "\n" + read(t)
    for page, sec in srcs:
        ptext = read(page)
        if not ptext:
            out.append(f"{guide}: draws on {page}, which isn't there")
            continue
        held = ptext if not sec else md_section(ptext, sec)
        if held is None:
            out.append(f"{guide}: draws on {page} § {sec}, a section {page} doesn't have")
            continue
        # A quoted limit (a code span that is a number and its unit, nothing else), a constant's
        # name, and a figure of two digits or more: each the source's to state, which the guide
        # links instead. A command, a path or a date is the guide's to name too: none drifts.
        quoted = {q for q in re.findall(r"`([^`\n]+)`", held)
                  if re.fullmatch(r"\d[\d.,]*\s?[^\s\d]*|[A-Z][A-Z0-9]*_[A-Z0-9_]*", q.strip())}
        figures = set(re.findall(r"(?<![\w.])\d[\d,.]*\d(?![\w.])", GUIDE_DATE.sub(" ", held)))
        for q in sorted(quoted):
            if f"`{q}`" in body:
                out.append(f"{guide}: states `{q}`, which {page}{f' § {sec}' if sec else ''} holds: "
                           "link the section instead of restating it")
        for n in sorted(figures):
            if re.search(rf"(?<![\w.]){re.escape(n)}(?![\w.])", GUIDE_DATE.sub(" ", body)):
                out.append(f"{guide}: states {n}, a figure {page}{f' § {sec}' if sec else ''} holds: "
                           "link the section instead of restating it")
    for raw in MD_INLINE.findall(text) + MD_REFDEF.findall(text):
        target = raw.strip().strip("<>")
        if "://" in target or target.startswith("mailto:") or "#" not in target:
            continue
        path, _, anchor = target.partition("#")
        path = urllib.parse.unquote(path)
        dest = guide if not path else posixpath.normpath(posixpath.join(
            "" if path.startswith("/") else os.path.dirname(guide), path.lstrip("/")))
        dtext = read(dest)
        if not dtext:
            out.append(f"{guide}: links {target}, and {dest} isn't there")
        elif anchor and anchor not in {heading_slug(h) for h in
                                       re.findall(r"^ {0,3}#{1,6}[ \t]+(.*?)[ \t#]*$", dtext, re.M)}:
            out.append(f"{guide}: links {target}, and {dest} has no heading #{anchor}")
    return out


def guides_drawing_on(root: Path, pages: list[str]) -> dict[str, list[str]]:
    """Each guide drawing on one of PAGES, to the `page § section` sources it takes from them."""
    out: dict[str, list[str]] = {}
    for g in guide_paths(root):
        p = root / g
        text = read_text(p, errors="replace") if p.is_file() else ""
        for page, sec in draws_on(text):
            if any(same_page(page, q) for q in pages):
                out.setdefault(g, []).append(f"{page} § {sec}" if sec else page)
    return out


def note_rows(root: Path) -> list[dict]:
    """The owner's notes: each file in NOTES, its title and what it waits on (`Waits on:`)."""
    d = root / NOTES
    out = []
    for f in sorted(d.glob("*.md")) if d.is_dir() else []:
        text = read_text(f, errors="replace")
        title = next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), f.stem)
        w = re.search(r"^Waits on:[ \t]*(.+)$", text, re.M | re.I)
        out.append({"path": f"{NOTES}/{f.name}", "title": title, "waits_on": w.group(1).strip() if w else "you"})
    return out


def document_rows(root: Path) -> list[dict]:
    """The reports here: each document's slug and its path."""
    d = root / DOCUMENTS
    at = lambda slug: next((p for p in document_paths(slug) if (root / p).is_file()), "")
    slugs = sorted({f.stem if f.is_file() else f.name for f in d.iterdir()}) if d.is_dir() else []
    return [{"slug": s, "path": p} for s in slugs if (p := at(s))]


def document_paths(slug: str) -> tuple[str, str]:
    """Where document SLUG's report sits: alone, or in its folder with its data."""
    return f"{DOCUMENTS}/{slug}.md", f"{DOCUMENTS}/{slug}/{slug}.md"


def document_slug(path: str) -> str:
    """The document a path under DOCUMENTS is part of, '' for the map or a path outside."""
    if not path.startswith(f"{DOCUMENTS}/") or path == DOCUMENTS_MAP:
        return ""
    rest = path[len(DOCUMENTS) + 1:]
    return rest.split("/", 1)[0] if "/" in rest else (rest[:-3] if rest.endswith(".md") else "")


def documents_map(raw: str) -> tuple[list[dict], list[str]]:
    """DOCUMENTS_MAP's entries and what is wrong with its shape: a list of {slug, commit, parts},
    each part {part, to}, `to` an item's id, `open`, or `let go: <the owner's words>`."""
    if not raw.strip():
        return [], []
    try:
        data = json.loads(raw)
    except ValueError as e:
        return [], [f"{DOCUMENTS_MAP} is not JSON: {e}"]
    if not isinstance(data, list):
        return [], [f"{DOCUMENTS_MAP} is a list of entries, one per document taken in"]
    out, entries = [], []
    for n, e in enumerate(data, 1):
        if not (isinstance(e, dict) and isinstance(e.get("slug"), str) and isinstance(e.get("commit"), str)
                and isinstance(e.get("parts"), list) and e["parts"]
                and all(isinstance(p, dict) and isinstance(p.get("part"), str) and isinstance(p.get("to"), str)
                        for p in e["parts"])):
            out.append(f"{DOCUMENTS_MAP}: entry {n} needs `slug`, `commit` and `parts`, each part "
                       "{\"part\", \"to\"}")
            continue
        entries.append(e)
        for p in e["parts"]:
            to = p["to"].strip()
            if to.lower().startswith("let go") and not to.partition(":")[2].strip():
                out.append(f"{DOCUMENTS_MAP}: {e['slug']} part {p['part']!r} is let go with no words: "
                           "`let go: <the owner's words>`")
    return entries, out


def promise_entries(text: str) -> list[dict]:
    """PROMISES' entries: {id, kind, system, line, text}. KIND is the section, SYSTEM the
    `### <system>` an invariant sits under."""
    out, kind, system, fence, open_ = [], "", "", False, False
    for n, line in enumerate(text.splitlines(), 1):
        # An entry is read whole, its indented lines joined, so a "Held by" that wraps is read.
        if line.lstrip().startswith(("```", "~~~")):
            fence, open_ = not fence, False
            continue
        if fence:
            continue
        if m := re.match(r"^ {0,3}##[ \t]+(.*?)[ \t#]*$", line):
            kind = next((k for k in PROMISE_KINDS if k.lower() == m.group(1).strip().lower()), "")
            system, open_ = "", False
        elif m := re.match(r"^ {0,3}###[ \t]+(.*?)[ \t#]*$", line):
            system, open_ = m.group(1).strip(), False
        elif open_ and wraps(line):
            out[-1]["text"] += " " + line.strip()
        else:
            open_ = False
            if kind and (m := PROMISE_ID.match(line)):
                out.append({"id": m.group(1), "kind": kind, "system": system, "line": n, "text": line.rstrip()})
                open_ = True
    return out


def promise_holder(entry: dict, check_text: str, test_text, records: set[str] | None = None) -> str:
    """Why ENTRY's holder holds nothing, '' when it holds: a hard rule or an invariant names a
    test, a step of the check script, or the hook, and the named one is in the repo; in a
    metarepo (RECORDS, the numbers of its records in force) an invariant may name a decision
    record in force instead, since the family's facts are what its records decide; a principle
    is held by review against what it rules out; a user by the owner's word. A dependency's holder
    is its section's, read apart. TEST_TEXT(name) says whether the repo has a test NAME."""
    m = re.search(r"\bheld by:?\s*(.*)$", entry["text"], re.I)
    held = m.group(1) if m else ""
    if entry["kind"] == "Users":
        return "" if "owner" in held.lower() else "held by the owner's word: say so"
    if entry["kind"] == "Principles":
        return "" if "rules out" in entry["text"].lower() else "a principle names what it rules out, which review holds it to"
    if entry["kind"] not in ("Hard rules", "Invariants"):
        return ""
    named = re.findall(r"\b(?:decision|record)\s+(\d{4})\b", held, re.I)
    if records is not None and entry["kind"] == "Invariants" and named:
        gone = [n for n in named if n not in records]
        return f"names record {', '.join(gone)}, which isn't in force" if gone else ""
    tests = re.findall(r"\btests?\s+`([^`]+)`", held)
    steps = re.findall(r"\bstep\s+`([^`]+)`|`([^`]+)`\s+step\b", held)
    steps = [a or b for a, b in steps]
    if not tests and not steps and not re.search(r"\bthe hook\b", held, re.I):
        return ("held only by prose: name a test (test `name`), a step of the check script (step `name`), "
                + ("a decision record in force (record `NNNN`), " if records is not None and entry["kind"] == "Invariants" else "")
                + "or the hook")
    missing = [f"test `{t}`" for t in tests if not test_text(t)]
    missing += [f"step `{s}`" for s in steps if s not in check_text]
    return f"names {', '.join(missing)}, which isn't in the repo" if missing else ""


def promises_findings(root: Path, files: list[str], data: dict) -> list[dict]:
    """Each promise whose holder holds nothing, as {id, line, why}; and Dependencies with no
    check step named that reads the lockfile. DATA is the board, whose lists say what is code."""
    p = root / PROMISES
    if not p.is_file():
        return []
    text = read_text(p, errors="replace")
    chk = root / DIR / "process" / "scripts" / "check.sh"
    check_text = read_text(chk, errors="replace") if chk.is_file() else ""

    systems = data.get("systems") if isinstance(data.get("systems"), dict) else {}
    claimed, ends = system_files(systems), (*code_endings(data), *TOOL_EXT)

    def test_text(name: str) -> bool:
        # A test a system lists by name, a test file by its path, or a test written in a file the
        # repo's lists call code or a test: a page naming it holds nothing.
        return name in claimed or (name in files and not name.endswith(".md")) or any(
            f != f"{DIR}/jig.py" and (f.endswith(ends) or matches(f, claimed))
            for f, _, _ in grep_hits("-I", "-F", "-w", "-e", name, "--", ".", f":!{PROMISES}", cwd=root))
    records = None
    if is_meta(root):
        records = {f.name[:4] for f in (root / DECISIONS).glob("[0-9][0-9][0-9][0-9]-*.md")
                   if re.search(r"^- \*\*Status:\*\*\s*in force\s*$", read_text(f, errors="replace"), re.M)}
    # An entry still holding the template's `<…>` placeholders is unwritten: nothing to hold yet.
    unwritten = re.compile(r"<[^<>\n]+>")
    out = [{"id": e["id"], "line": e["line"], "why": why}
           for e in promise_entries(text) if not unwritten.search(e["text"])
           and (why := promise_holder(e, check_text, test_text, records))]
    deps = md_section(text, "Dependencies")
    if deps is not None and any(PROMISE_ID.match(l) and not unwritten.search(l) for l in deps.splitlines()):
        m = re.search(r"\bheld by:?.*?\bstep\s+`([^`]+)`", deps, re.I | re.S)
        if not m:
            out.append({"id": "Dependencies", "line": 0, "why": "held by a step of the repo's check that reads "
                        "its lockfile: name it (`Held by: step `name``)"})
        elif m.group(1) not in check_text:
            out.append({"id": "Dependencies", "line": 0, "why": f"names step `{m.group(1)}`, which isn't in the check script"})
    return out


def stated_invariants(text: str) -> list[str]:
    """A page's `## Invariants` items that state an invariant instead of pointing to one."""
    return [i for name, lines in page_sections(text) if name == "Invariants"
            for i in section_items(lines) if not INVARIANT_POINTER.match(i.strip())]


def invariants_rules(trunk: str, staged: bool, paths: list[str], pages: set[str]) -> list[str]:
    """The hook's refusal of an invariant added to a page: it goes in PROMISES, and the page points."""
    out = []
    # A moved page brings its entries: they are judged against the page at its old path.
    moved = {}
    for line in git("-c", "core.quotePath=false", "diff", "-M", "--name-status", "--diff-filter=R", base(trunk),
                    *(["--cached"] if staged else [])).splitlines():
        parts = line.split("\t")
        if len(parts) == 3:
            moved[parts[2]] = parts[1]
    for f in (f for f in paths if f in pages or (f.startswith("docs/") and f.endswith(".md"))):
        now = in_index(f, staged)
        if "## Invariants" not in now:
            continue
        was = set(stated_invariants(at_rev(trunk, moved.get(f, f))))
        out += [f"{f}: an invariant stated on a page goes in {PROMISES} under `### <system>`, and the page's "
                f"Invariants points to it (`promises.md` I<n>): {clip(i)}"
                for i in stated_invariants(now) if i not in was]
    return out


def homes_rules(trunk: str, staged: bool, paths: list[str]) -> list[str]:
    """The hook's guide and invariant checks on what the change writes."""
    raw = in_index(SYSTEMS, staged) if SYSTEMS in paths else at_rev(trunk, SYSTEMS)
    try:
        sm = json.loads(raw) if raw.strip() else {}
    except ValueError:
        sm = {}
    sm = sm if isinstance(sm, dict) else {}
    guides = [g for g in sm.get("guides") or [] if isinstance(g, str)]
    pages = set(systems_docmap(sm.get("systems")))

    def read(f: str) -> str:
        # What the commit would hold: a staged file as staged, any other as the checkout has it.
        return in_index(f, staged) if f in paths else (read_text(Path(f), errors="replace") if Path(f).is_file() else "")
    out = []
    for g in guides:
        srcs = {p for p, _ in draws_on(read(g))}
        if g in paths or SYSTEMS in paths or any(any(same_page(p, f) for f in paths) for p in srcs):
            out += guide_problems(g, read)
    return out + invariants_rules(trunk, staged, paths, pages)


def stray_home(path: str) -> str:
    """Where a stray goes by its name: NOTES for a note, DOCUMENTS for a report or its data, '' else."""
    words = set(re.split(r"[^a-z]+", path.lower()))
    if words & set(REPORT_WORDS):
        return f"{DOCUMENTS}/"
    if words & set(NOTE_WORDS):
        return f"{NOTES}/"
    return ""


def homes_findings(root: Path, files: list[str], data: dict, read) -> list[tuple[str, str]]:
    """Each file that breaks the homes, with where it goes: the map at its old path, a report's
    data (a file the repo's lists call neither code nor a test), promises held outside PROMISES, a
    promise held by nothing, and a document not yet committed. Notes and reports outside their homes are survey's strays."""
    out: list[tuple[str, str]] = []
    not_docs, ends = data.get("not_docs") or [], (*code_endings(data), *TOOL_EXT)
    if OLD_SYSTEMS in files or (root / OLD_SYSTEMS).is_file():
        out.append((OLD_SYSTEMS, f"the systems map is the product's: `git mv {OLD_SYSTEMS} {SYSTEMS}`, "
                    "in one trunk commit; every command reads it there"))
    for f in files:
        if (f.endswith(".md") or f.startswith(TOOL_DIRS) or matches(f, not_docs) or "/" not in f):
            continue
        folders = set(re.split(r"[^a-z]+", os.path.dirname(f).lower()))
        # What the repo's own lists call code or a test is that, whatever its folder is named:
        # src/reports/ or tests/results/ is no report's data.
        if folders & set(REPORT_WORDS) and not f.endswith(ends) and not systems_of(data, f):
            out.append((f, f"a report's data: with its report in {DOCUMENTS}/<slug>/ until specs take it in, "
                        "then in git alone"))
    pages = [f for f in files if f.endswith(".md") and not f.startswith(TOOL_DIRS) and not matches(f, not_docs)
             and f not in ROOT_DOCS]
    for f in pages:
        text = read(f)
        heads = sorted({h.title() for h in PROMISE_HEADS.findall(text)})
        if f.startswith("docs/") and "/principles/" in f"/{f}":
            heads = sorted(set(heads) | {"Principles"})
        if "Invariants" in heads and not stated_invariants(text):
            heads.remove("Invariants")
        if heads:
            out.append((f, f"holds {', '.join(heads).lower()}: the repo's promises are one file, {PROMISES} "
                        f"({RULES_DIR}/rules-docs.md, Homes); move each entry there and leave a pointer"))
    for e in promises_findings(root, files, data):
        out.append((f"{PROMISES} {e['id']}", e["why"]))
    loose = git("ls-files", "--others", "--exclude-standard", "--", DOCUMENTS, cwd=str(root)).splitlines()
    out += [(f, "a document is committed when it lands, so its full text is always in git") for f in loose if f]
    return out


# A metarepo holds a set of repos' shared definitions, decisions and conventions: docs only.
# Everything here is off unless the config says docs_only.
# The files C2 asks a change line for: jig's fixed set, never a setting.
ENTRY_PAGES = "docs/**/*.md"


def is_entry(path: str) -> bool:
    """A metarepo's entry files: its decision records, its ideas, and every page under docs/,
    the glossary included. jig's other files never count, or C2 would ask the hubnode's trunk
    bookkeeping for a change line that M4 then refuses on trunk; README.md is no page."""
    return is_record(path) or is_idea(path) or matches(path, [ENTRY_PAGES])


def product_file(path: str, meta: dict | None = None) -> bool:
    """A file that describes the product only: a docs page, the changelog, a decision record or an
    idea, or a metarepo's entry file."""
    return (path == LOG or is_record(path) or is_idea(path) or (path.startswith("docs/") and path.endswith(".md") and not reference_file(path))
            or (meta is not None and is_entry(path)))


def rows_in(text: str, prefix: str | None) -> list[str]:
    """A register's decision rows, `| <PREFIX>N |`: with PREFIX None, any uppercase prefix, since a
    register kept before jig numbers its rows its own way (ADR-7, DEC-12)."""
    p = re.escape(prefix) if prefix else r"[A-Z][A-Z0-9]*-"
    rx = re.compile(rf"^\s*\|\s*{p}\d+\s*\|")
    return [l.rstrip() for l in text.splitlines() if rx.match(l)]


# A folder of decision records: one Markdown file per decision, the ADR layout adr-tools and
# MADR write, `<n>-<slug>.md` in one folder with a status in each.
ADR_FILE = re.compile(r"(?i)^(?:adr-)?(\d+)-[^/]*\.md$")
# The status phrases a record may open with. `in force` and `approved` are accepted, as the
# owner ruled (2026-11-17); any other word is refused, naming the record, rather than guessed.
ADR_STATUS = re.compile(r"(?i)^(accepted|in force|approved|proposed|draft|open|rejected|deprecated|super[sc]eded)\b")
RECORD_KINDS = {"accepted": "accepted", "in force": "accepted", "approved": "accepted",
                "proposed": "proposed", "draft": "proposed", "open": "open",
                "rejected": "left", "deprecated": "left", "superseded": "superseded", "superceded": "superseded"}
# A `Key: value` line, bold or not, bare or as a list item: `- **Status:** in force`.
ADR_FIELD = re.compile(r"^\s*(?:[-*+]\s+)?[*_]{0,2}([A-Za-z][A-Za-z -]{0,30}?)[*_]{0,2}\s*:[*_]{0,2}(?:\s+(.*?))?\s*$")


def record_number(name: str) -> int | None:
    m = ADR_FILE.match(name)
    return int(m.group(1)) if m and "template" not in name.lower() else None


def parse_record(text: str) -> dict:
    """A record's title, its fields in order (front matter and the `Key: value` lines above its
    first section), and its status as written."""
    lines = text.splitlines()
    fields: list[list[str]] = []
    i = 0
    if lines and lines[0].strip() == "---":
        end = next((j for j in range(1, len(lines)) if lines[j].strip() in ("---", "...")), None)
        if end is not None:
            for l in lines[1:end]:
                if m := re.match(r"^([A-Za-z][\w -]*):\s*(.*?)\s*$", l):
                    v = m.group(2)
                    fields.append([m.group(1), ", ".join(header_list(v)) if v.startswith("[") else unquoted(v)])
                elif fields and (li := re.match(r"^\s+-\s+(.*?)\s*$", l)):
                    fields[-1][1] = ", ".join(x for x in (fields[-1][1], unquoted(li.group(1))) if x)
            i = end + 1
    title, head, status, fence = "", True, "", False
    in_status = False
    for l in lines[i:]:
        if re.match(r"\s*(`{3,}|~{3,})", l):
            fence = not fence
        heading = None if fence else re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", l)
        if heading and not title and len(heading.group(1)) == 1:
            title = heading.group(2)
            continue
        if heading:
            head = False
            in_status = heading.group(2).strip().lower() == "status" and not status
        elif in_status and l.strip():
            # The first line under a `## Status` heading is the status: adr-tools' layout.
            status, in_status = l.strip(), False
        elif head and title and (m := ADR_FIELD.match(l)) and m.group(2):
            fields.append([m.group(1).strip(), m.group(2)])
    named = {k.lower(): v for k, v in fields}
    return {"title": title, "fields": fields, "status": named.get("status") or status}


def record_folders(root: Path, files: list[str], read=None) -> dict[str, dict]:
    """Each folder outside the tool folders that directly holds two or more record files: a
    numbered name and a status. A name says nothing of what a folder holds, so the files are
    read: a guide's numbered chapters carry no status. {folder: {records: [(n, path)], other}}"""
    read = read or (lambda f: read_text(root / f, errors="replace") if (root / f).is_file() else "")
    by: dict[str, list[str]] = {}
    for f in files:
        if f.endswith(".md") and "/" in f and not f.startswith(TOOL_DIRS):
            by.setdefault(os.path.dirname(f), []).append(f)
    out = {}
    for d, fs in sorted(by.items()):
        numbered = [(n, f) for f in fs if (n := record_number(os.path.basename(f))) is not None]
        kinds = [RECORD_KINDS[m.group(1).lower()] for _, f in numbered
                 if (m := ADR_STATUS.match(re.sub(r"^[*_\s]+", "", parse_record(read(f))["status"])))]
        # Two statuses jig reads, one of them decided: a migration's `applied` is no decision,
        # and a book's chapters in `draft` decide nothing. Inside a folder that is one, an
        # unknown word is refused at the merge, not a reason to pass the folder by.
        if len(kinds) >= 2 and any(k in ("accepted", "superseded", "left") for k in kinds):
            out[d] = {"records": sorted(numbered), "other": sorted(set(fs) - {f for _, f in numbered})}
    return out


def product_pages(root: Path, files: list[str]) -> list[str]:
    """The files that describe the product, as survey and update read them for the project: docs
    pages, the decision records and a metarepo's entry files, less what not_docs sets aside."""
    try:
        not_docs = Board.load(root).data.get("not_docs") or []
    except SystemExit:
        not_docs = []
    meta = load_meta(Board.trunk_name(root))
    return [f for f in files if f.endswith(".md") and product_file(f, meta)
            and not matches(f, not_docs)]
