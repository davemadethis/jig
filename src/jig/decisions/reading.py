"""What to read before changing a file, and every copy of a claim."""
from __future__ import annotations

import bisect
import re
from pathlib import Path

from jig.base.paths import (
    DECISIONS, DEFERRED_DIR, DIR, GLOSSARY, IDEAS, PROCESS, RETROS, RULES_DIR, WORKAROUNDS,
    is_record)
from jig.base.git import matches, tracked
from jig.base.files import read_text
from jig.base.markdown import clip, heading_lines, link_spans, unfenced
from jig.board.board import Board
from jig.systems.owners import code_endings, doc_owners, system_index, system_tests, systems_of
from jig.systems.forms import page_forms, same_page
from jig.pages.homes import guides_drawing_on
from jig.pages.pages import flat_page, named_pages, pages_above
from jig.roadmap.plan import ensure_roadmap
from jig.decisions.records import (
    IDEA, REC, file_cite, hold_chain, holds_now, idea_entries, log_entries, log_id_re, norm_id,
    read_entries_text)
from jig.decisions.touches import (
    SELF, entry_touches, live_entries, peers_of, pointer_term, touch_names, touching_entries)

# Under the jig folder, the repo's own text: specs, records and ledgers, and how it is worked.
# The rest is jig's, defining the names, or a handoff recording what was true then.
REPO_TEXT_DIRS = (f"{DIR}/project/specs/", f"{DECISIONS}/", f"{IDEAS}/", f"{WORKAROUNDS}/",
                  f"{DEFERRED_DIR}/", f"{RETROS}/", PROCESS)

# rules-docs.md (Every copy): a spec changing a claim lists every place that states it. jig finds the
# places that name it; a copy in other words is the spec writer's to find.
CLAIM_MARKS = ("home", "pointer", "copy")


def claim_texts(root: Path) -> list[tuple[str, list[str]]]:
    """(path, lines) for each tracked text file in the working tree: a binary or a blob over a
    megabyte holds no claim a reader restates. Under the jig folder only the log, specs and
    ledgers: jig's own files define the names, and a handoff records what was true then."""
    out = []
    for f in tracked(root):
        if f.startswith(f"{DIR}/") and not f.startswith(REPO_TEXT_DIRS):
            continue
        p = root / f
        if not p.is_file() or p.stat().st_size > 1 << 20:
            continue
        data = p.read_bytes()
        if b"\0" in data:
            continue
        out.append((f, data.decode(errors="replace").splitlines()))
    return out


def claim_mark(line: str, pat: re.Pattern, home: str) -> str:
    """pointer when any name PAT finds in LINE is a `§` reference or a link's text whose target
    is HOME's file: a line that points sends its reader home. copy otherwise. The home itself
    is marked by its caller, which knows its line."""
    name = Path(home).name
    # In order and apart, so the one link a name could sit in is the last starting at or before it.
    links = [(a, b) for _, _, a, b, target in link_spans(line) if name in target]
    starts = [a for a, _ in links]
    for m in pat.finditer(line):
        at = bisect.bisect_right(starts, m.start()) - 1
        if at >= 0 and m.start() < links[at][1]:
            return "pointer"
        # Read back from the name, and only as far as the mark needs, never forward from the
        # line's start: on a minified bundle's long runs either is once per name, and never finishes.
        i = m.start()
        while i and line[i - 1] in " \t`":
            i -= 1
        if not i or line[i - 1] != "§":
            continue
        j = i - 1
        while j and line[j - 1] in " \t":
            j -= 1
        if j and line[j - 1] == "`":
            j -= 1
        # The page is the word before the `§`, less "`(" at either end. `other.md § mote` names a
        # heading of another page: only the home's file, or no file, points home. So only its
        # last characters count: does it end in .md, and is its last path part the home's name?
        e = j
        while e and line[e - 1] in "`(":
            e -= 1
        if not e or line[e - 1].isspace() or line[max(0, e - 3):e] != ".md":
            return "pointer"
        st = e - len(name)
        if st >= 0 and line[st:e] == name:
            b = st
            while b and line[b - 1] in "`(":
                b -= 1
            if not b or line[b - 1].isspace() or line[st - 1] == "/":
                return "pointer"
    return "copy"


def claims_of_id(root: Path, want: str) -> tuple[list[str], list[tuple]]:
    """Notes and (file, line, mark, text, why) hits for a decision record or an idea, WANT: its
    file is its home, a line naming its path or id points to it or copies it."""
    text = read_entries_text(root)
    entries = log_entries(text)
    want = norm_id(want)
    notes = []
    entry = next((e for e in entries if e["id"] == want), None)
    ids = [want]
    # A superseded record hops to its successor, as `jig decision` walks it: a line naming the
    # old one is a copy of a claim the successor now holds. A decided idea hops to its record.
    by = holds_now(want, text, "HEAD", str(root))
    if by:
        ids = hold_chain(want, text, "HEAD", str(root))
    if by and "/" in by:
        # Moved down to a pararepo: its home is there now, and every line here naming it is a copy.
        ids = ids[:-1]
        notes.append(f"{ids[-1]} moved to {by}: lines naming any of {', '.join(ids)} are listed.")
        entry = None
    elif by:
        notes.append(f"{ids[0]} is superseded; what holds now is {by}: lines naming any of "
                     f"{', '.join(ids)} are listed.")
        entry = next((e for e in entries if e["id"] == by), None)
    elif not entry:
        notes.append(f"no record {want} in {DECISIONS}/ or idea in {IDEAS}/, or in their history: "
                     f"lines naming it are listed.")
    if entry and entry["section"] == IDEAS:
        notes.append(f"{entry['id']} is an idea, not decided yet: its home is {entry['file']}.")
    files = {e["id"]: e["file"] for e in entries}

    def id_re(i: str) -> str:
        # D-142 and D-0142 are one record, by number; whole ids only, D-7 is not D-70.
        num = re.fullmatch(rf"({re.escape(REC)}|{re.escape(IDEA)})0*(\d+)", i)
        body = rf"{re.escape(num.group(1))}0*{num.group(2)}" if num else re.escape(i)
        return rf"(?<![\w-]){body}(?![\w?-])"
    home = entry["file"] if entry else None
    hits = [(home, 1, "home", read_text(root / home, errors="replace").split("\n", 1)[0], "")] \
        if home and (root / home).is_file() else []
    for f, lines in claim_texts(root):
        if f == home:
            continue
        named = [file_cite(files[i], f) for i in ids if i in files and "/" in files[i]]
        pat = re.compile("|".join([*(id_re(i) for i in ids), *named]))
        for n, line in enumerate(lines, 1):
            if not pat.search(line):
                continue
            # A record's path sends its reader home: naming it is a pointer, as a link is.
            mark = "pointer" if any(re.search(c, line) for c in named) \
                else claim_mark(line, pat, home or DECISIONS)
            why = "cites it as its source" if re.search(r"(?i)\bsources?\b", line) else ""
            hits.append((f, n, mark, line, why))
    if entry:
        names = touch_names(root, Board.load(root).trunk)
        mine = touching_entries(text, SELF, DECISIONS, names)
        me = next((e for e in mine if e["id"] == entry["id"]), None)
        for o, ptr in peers_of(me, mine) if me else []:
            hits.append((o["file"], o["line"], "copy", f"### {o['id']} {o['title']}", f"peers by Touches on {ptr}"))
    return notes, hits


def claims_of_term(root: Path, term: str) -> tuple[list[str], list[tuple]]:
    """Notes and (file, line, mark, text, why) hits for glossary term TERM."""
    notes, hits = [], []
    key = term.casefold()
    gloss = root / GLOSSARY
    home = None
    if gloss.exists():
        for shown, at in heading_lines(read_text(gloss, errors="replace")).items():
            if shown.casefold() == key:
                home = (GLOSSARY, at[0][0])
                term = shown
    if not home:
        notes.append(f"no entry {term} in {GLOSSARY}: lines using it are listed.")
    word = re.compile(rf"(?<!\w){re.escape(term)}(?!\w)", re.I)
    slug = re.sub(r"[^\w -]", "", term.lower()).replace(" ", "-")
    for f, lines in claim_texts(root):
        # A page or an entry states a term; a spec, a handoff or code only uses it.
        page = is_record(f) or (f.endswith(".md") and not f.startswith(f"{DIR}/"))
        for n, (line, prose) in enumerate(zip(lines, unfenced(lines)), 1):
            if (f, n) == home:
                hits.append((f, n, "home", line, ""))
                continue
            if not prose:
                continue
            m = word.search(line)
            anchor = re.search(rf"glossary\.md#{re.escape(slug)}(?![\w-])", line)
            if m and claim_mark(line, word, GLOSSARY) == "pointer" or anchor:
                hits.append((f, n, "pointer", line, ""))
            elif m and page:
                hits.append((f, n, "copy", line, ""))
    for e in live_entries(read_entries_text(root)):
        if e["section"] != IDEAS and any(pointer_term(p)[1].casefold() == key for p in entry_touches(e["block"]) or []):
            hits.append((e["file"], e["line"], "copy", f"### {e['id']} {e['title']}", "its Touches names it"))
    return notes, hits


# A claim spelt as a word is a glossary term, though `norm_id` would read a bare number as a record.
GLOSSARY_TERMISH = re.compile(r"[A-Za-z][A-Za-z ]*")


def print_claims(root: Path, claims: list[str]) -> int:
    """`reading-list --claims`: for each decision id or glossary term, every tracked place
    naming it, marked home, pointer or copy."""
    for i, claim in enumerate(claims):
        is_id = re.fullmatch(log_id_re(), norm_id(claim)) and not GLOSSARY_TERMISH.fullmatch(claim)
        notes, hits = (claims_of_id if is_id else claims_of_term)(root, claim)
        print(("\n" if i else "") + f"Every copy of {claim}:")
        for note in notes:
            print(f"  ({note})")
        seen: dict[tuple[str, int], int] = {}
        rows = []
        for f, n, mark, line, why in hits:
            # One line once: a peer entry naming the id, say, is listed with both reasons.
            if (f, n) in seen:
                row = rows[seen[(f, n)]]
                if why and why not in row[4]:
                    row[4] = f"{row[4]}; {why}" if row[4] else why
                continue
            seen[(f, n)] = len(rows)
            rows.append([f, n, mark, line, why])
        rows.sort(key=lambda r: (CLAIM_MARKS.index(r[2]), r[0], r[1]))
        for f, n, mark, line, why in rows:
            print(f"  {mark:<8} {f}:{n}  {clip(line.strip())}" + (f"   ({why})" if why else ""))
        if not rows:
            print("  (no tracked line names it)")
    print("\nThese are the places that name each claim. One stated in other words is yours to find.")
    return 0


def cmd_reading_list(root: Path, args) -> int:
    """Given the files a task will touch, print the systems they belong to, with their pages and
    tests, then the pages to read first, each with its scopes, ideas and records in force."""
    if args.claims:
        return print_claims(root, args.paths)
    board = Board.load(root)
    ensure_roadmap(root, board.trunk)
    want, unowned, touched = [], [], []
    for pattern in args.paths:
        hits = [f for f in tracked(root) if matches(f, [pattern])] or [pattern]
        for f in hits:
            # A docmap key names the page in either form; list the one on disk.
            # A docmap page named itself is the page a task takes on: it is read too.
            pages = doc_owners(board, f) + [p for p in board.data.get("docmap") or {} if same_page(f, p)]
            owners = [q for p in dict.fromkeys(pages)
                      if (q := next((g for g in page_forms(p) if (root / g).exists()), ""))]
            want += [p for p in owners if p not in want]
            touched += [n for n in systems_of(board.data, f) if n not in touched]
            if not owners and f.endswith(code_endings(board.data)):
                unowned.append(f)
    if touched:
        # The systems first: a change is described, tested and documented by the systems it touches.
        idx = system_index(board.data)
        print("Systems:")
        for n in touched:
            tests = system_tests(board.data, [n])
            print(f"  {n}: page {idx[n].get('page') or '(none)'}; tests "
                  + (", ".join(tests) if tests else "none listed"))
        print()
    print("Read first:")
    for core in ("AGENTS.md", RULES_DIR):
        if (root / core).exists():
            print(f"  {core}/" if core == RULES_DIR else f"  {core}")
    # A subsystem's page names only its own files in docmap, so its system page, where the
    # shared facts live, is reached by the docs tree, not the globs.
    have = set(tracked(root))
    deep = board.data.get("deep_subsystems")
    deep = deep if isinstance(deep, dict) else {}
    shown: set[str] = set()
    # A flat page in a system's folder is that system's, so it climbs like any subsystem's page. A seam's
    # page lives in the nearest folder both its systems share, docs/ for two, with none above.
    named = named_pages(board.data)
    flat = frozenset(p for p in want if flat_page(
        p, have, named, lambda f: read_text(root / f, errors="replace")))
    # The research still open on a page: a spec taking a page sees what is undecided there.
    log = read_entries_text(root)
    ideas = [(e, [pointer_term(t)[0] for t in entry_touches(e["block"]) or []])
             for e in idea_entries(log)]
    # And what is already decided on it, so a spec reads the rulings before asking the owner.
    records = [(e, [pointer_term(t)[0] for t in entry_touches(e["block"]) or []])
               for e in live_entries(log) if e["section"] != IDEAS]

    def show(page: str, line: str) -> None:
        """Print PAGE once, wherever it first appears, with the ideas and records that name it."""
        if page in shown:
            return
        print(line)
        shown.add(page)
        for e, touches in ideas:
            if any(same_page(t, page) for t in touches):
                print(f"      idea {e['id']}: {e['title']}   ({e['file']})")
        for e, touches in records:
            if any(same_page(t, page) for t in touches):
                print(f"      record {e['id']}: {e['title']}   ({e['file']})")
    for page in want:
        show(page, f"  {page}")
        for up, below in pages_above(page, have, deep, flat):
            # a page that covers a named file needs no reason to be listed
            show(up, f"  {up}" if up in want else f"  {up}   (parent of {below})")
    if not want:
        print("  (no documentation page covers these files)")
    # A guide is never always-loaded: listed only when the task reaches a page it draws on.
    if drawing := guides_drawing_on(root, want):
        print("\nGuides drawing on these pages (still true after the change?):")
        for g, srcs in sorted(drawing.items()):
            print(f"  {g}   (draws on {', '.join(srcs)})")
    if unowned:
        print("\nNot covered by any page — the work may be undocumented:")
        for f in sorted(set(unowned)):
            print(f"  {f}")
    return 0
