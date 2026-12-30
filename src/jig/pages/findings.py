"""The findings survey and update list, and the owner's recorded answers."""
from __future__ import annotations

import re
from pathlib import Path

from jig.base.paths import CONFIG, DIR, DOCUMENTS, NOTES, RULES_DIR
from jig.base.git import git, matches
from jig.base.files import read_text
from jig.base.markdown import SEPARATOR, table_cells
from jig.board.map import SYSTEMS, walk_systems
from jig.systems.forms import DATASHEETS, folder_page
from jig.pages.checks import doc_homes, misfiled_seams, page_problems, page_shapes
from jig.pages.pages import flat_page, named_pages
from jig.pages.levels import page_levels

# rules-docs.md (Documentation, The findings record): the owner's answer to each file finding, kept
# on trunk so a yes outlives the chat it was given in. An id is `<kind>:<path>`, the kind as
# survey's --json gives it, so a new kind of finding needs no new record.
REMAP = f"{DIR}/project/redocument.md"
# The kinds survey and update both show with an id, so both count the same findings. A stray
# and a genre go to the remap, not to an answer here.
# A page's level is a finding too when it isn't a subsystem: a section to fold, a page sharing
# another's files, a page the systems map doesn't map.
LEVEL_KINDS = ("section", "shared", "unmapped")
# A guess jig makes about what a thing is, which only proposes: a page line naming a jig path,
# an ending of files no system claims. The owner answers each once,
# by an exception, or for an ending by listing it in code_endings; jig carries none of them out.
GUESS_KINDS = ("process", "ending")
FINDING_KINDS = ("rules", "copy", "reserved", "page", "deep", "shape", "contract", *LEVEL_KINDS, *GUESS_KINDS)
# The findings jig carries out itself on a recorded yes: a rename, never an edit.
MOVE_KINDS = ("shape", "page")


def finding_id(e: dict) -> str:
    """`<kind>:<path>`; a guess's id names what it is about, its `ref` (`process:<page>:<path
    named>`, `ending:.css`), so it outlives an edit above the line."""
    return f"{e['kind']}:{e.get('ref', e['path'])}"


def is_finding(e: dict) -> bool:
    """Whether E is one survey and update show with an id. A page with no destination (a
    metarepo page in no genre) is the remap's: update doesn't list it."""
    if e.get("kind") not in FINDING_KINDS:
        return False
    if e["kind"] == "page":
        return bool(e.get("to"))
    return True


def entry_problem(i: str, v) -> str:
    """Why a findings entry is no answer, or "" when it is one."""
    if not isinstance(v, str):
        return "not a string"
    kind, colon, path = i.partition(":")
    if i != i.strip() or path != path.strip() or not colon:
        return "the id has stray space or no kind: write it as survey prints it, <kind>:<path>"
    if kind not in FINDING_KINDS:
        return (f"no finding has the kind {kind}: survey gives ids only to "
                + ", ".join(FINDING_KINDS))
    v = v.strip()
    if i.startswith("deep:") and v.startswith("exception:"):
        # One exception record per finding: the homes check reads deep_subsystems.
        return f"a deep page's exception is its folder in {SYSTEMS} deep_subsystems, with its rationale"
    if kind in GUESS_KINDS and not (v.startswith("exception:") and v[len("exception:"):].strip()):
        # Nothing is carried out for a guess: it is what the owner says the thing is, or the declaration.
        return ('answered only by "exception: <the owner\'s reason>"'
                + (f", or by listing the ending in {SYSTEMS} code_endings, which replaces jig's default "
                   "list once written: keep those endings that are code" if kind == "ending" else ""))
    if v == "approved" or any(v.startswith(p) and v[len(p):].strip() for p in ("deferred:", "exception:")):
        return ""
    if any(v.startswith(p) for p in ("deferred:", "exception:")):
        return "nothing after its colon: say where, or the owner's reason"
    return 'not "approved", "deferred: <where>" or "exception: <the owner\'s reason>"'


def findings_record(board: dict) -> dict[str, str]:
    """The board's findings entries that count as answers."""
    rec = board.get("findings")
    return ({k: v.strip() for k, v in rec.items() if not entry_problem(k, v)}
            if isinstance(rec, dict) else {})


def outcome_label(outcome: str | None) -> str:
    return "not answered" if outcome is None else "approved, not done" if outcome == "approved" else outcome


def tagged(e: dict, rec: dict) -> dict:
    """E with its id and its recorded outcome, as survey's --json carries them."""
    if not is_finding(e):
        return e
    i = finding_id(e)
    return {**e, "id": i, "outcome": rec.get(i)}


def state_tag(e: dict, rec: dict) -> str:
    return f"  [{finding_id(e)}: {outcome_label(rec.get(finding_id(e)))}]" if is_finding(e) else ""


def level_findings(levels: list[dict], homes: set[str], seams: set[str]) -> list[dict]:
    """The page levels that are findings, as entries of their level's kind: a page with no home
    or a misfiled seam is answered under its own heading, once."""
    return [{**e, "kind": e["level"]} for e in levels
            if e["level"] in LEVEL_KINDS and e["path"] not in homes and e["path"] not in seams]


def file_findings(root: Path, files: list[str], board: dict, read) -> dict[str, dict]:
    """Every file finding survey and update show with an id, by id: the homes, the shapes and
    the page contract, judged on FILES as READ gives them."""
    not_docs = board.get("not_docs") or []
    deep = board.get("deep_subsystems") if isinstance(board.get("deep_subsystems"), dict) else {}
    docmap = named_pages(board)
    homes = doc_homes(root, files, not_docs, read, deep, docmap)
    out = {finding_id(h): h for h in homes if is_finding(h)}
    # A page that is a section of its parent is one page twice, folded, not moved: as update reads it.
    levels = page_levels(root, files, board, read)
    sections = frozenset(e["path"] for e in levels if e["level"] == "section")
    out.update({finding_id(e): e for e in page_shapes(root, files, not_docs, docmap,
                                                      {h["path"] for h in homes}, read, sections)})
    out.update({finding_id(e): e for e in level_findings(
        levels, {h["path"] for h in homes}, {e["path"] for e in misfiled_seams(files, board)})})
    at, have = {h["path"]: h for h in homes}, set(files)
    for f in files:
        if (f.endswith(".md") and (folder_page(f) or flat_page(f, have, docmap, read))
                and (f not in at or at[f]["kind"] == "deep") and not matches(f, not_docs)):
            e = {"path": f, "kind": "contract", "problems": page_problems(read(f))}
            if is_finding(e):
                out[finding_id(e)] = e
    return out


def remap_rows(text: str) -> list[tuple[list[str], list[str]]]:
    """The remap table's rows as (old paths, new paths), read by its `Old path(s)` and `New
    path` columns: `same` keeps each old path where it is."""
    cols, out = None, []
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            cols = None
            continue
        cells = table_cells(line)
        if cols is None:
            low = [c.lower() for c in cells]
            o = next((i for i, c in enumerate(low) if c.startswith("old path")), None)
            n = next((i for i, c in enumerate(low) if c.startswith("new path")), None)
            cols = (o, n) if o is not None and n is not None else False
            continue
        if not cols or SEPARATOR.match(line.strip()) or len(cells) <= max(cols):
            continue
        olds = re.findall(r"`([^`]+)`", cells[cols[0]])
        new = cells[cols[1]]
        out.append((olds, olds if new.strip().lower() == "same" else re.findall(r"`([^`]+)`", new)))
    return out


def remap_end(root: Path, files: list[str], rows: list) -> tuple[list[str], "callable"]:
    """The tracked files as the remap will leave them, and a reader for them: a row's old paths
    give way to its new ones, and a new page reads as its one old page did. A page alone in its
    folder today may get company from another row, which makes its folder form right."""
    gone, born = set(), {}
    for olds, news in rows:
        if olds == news:
            continue
        gone.update(o for o in olds if o not in news)
        for n in news:
            if n not in files:
                born.setdefault(n, olds[0] if len(olds) == 1 else "")
    end = [f for f in files if f not in gone] + [n for n in born if n not in files]

    def read(f: str) -> str:
        p = root / (born.get(f) or f)
        return read_text(p, errors="replace") if born.get(f, f) and p.is_file() else ""
    return end, read


def remap_contradictions(root: Path, files: list[str], board: dict, text: str) -> list[dict]:
    """Each page the remap keeps at a path survey moves it from, judged on the tree the remap
    leaves, with no exception recorded."""
    rows = remap_rows(text)
    kept = [p for olds, news in rows for p in news if p in olds or p in files]
    if not kept:
        return []
    end, read = remap_end(root, files, rows)
    found, rec, out = file_findings(root, end, board, read), findings_record(board), []
    for p in dict.fromkeys(kept):
        for kind in MOVE_KINDS:
            e = found.get(f"{kind}:{p}")
            if e and e.get("to") and not rec.get(f"{kind}:{p}", "").startswith("exception:"):
                out.append({"id": f"{kind}:{p}", "path": p, "to": e["to"]})
    return out


def contradiction_fix(c: dict, trunk: str) -> str:
    return (f"{REMAP} keeps {c['path']} where it is, and survey moves it to {c['to']}: move it "
            f"in the remap, or record the owner's exception on {trunk} in {CONFIG} findings, "
            f"\"{c['id']}\": \"exception: <the owner's reason>\"")


def approved_moves(root: Path, files: list[str], board: dict,
                   read) -> tuple[list[dict], list[str], list[str]]:
    """The approved moves jig can carry out now; the approvals and deferrals whose finding no
    longer fires; and the approved moves held back, each with why. A kind this jig doesn't
    compute is never dropped: another jig may."""
    raw = board.get("findings") if isinstance(board.get("findings"), dict) else {}
    if not raw:
        return [], [], []
    rec, found = findings_record(board), file_findings(root, files, board, read)
    moves, held, dests = [], [], {}
    for i, e in found.items():
        if not (rec.get(i) == "approved" and e["kind"] in MOVE_KINDS and e.get("to")
                and not e.get("fold") and not (root / e["to"]).exists()):
            continue
        # Two pages approved onto one path: the first goes, the next would find it taken.
        # Case folded: on a case-insensitive disk docs/B.md and docs/b.md are one path.
        dest = e["to"].casefold()
        if dest in dests:
            held.append(f"{i}: {e['to']} is also {dests[dest]}'s destination, which moves first; "
                        "this one stays recorded: answer it again once that move is committed")
            continue
        dests[dest] = i
        moves.append(e)
    # jig changes an entry only where it acted itself: its own move (carry_out), or an approval
    # or deferral whose finding no longer fires, which is settled. An exception is the owner's
    # reason, which no tree can rebuild: it stays until the owner drops it or records it again
    # at the page's new path, and survey lists it while it answers nothing.
    # An entry survey lists as no answer stays listed: dropping it would hide the typo.
    gone = [i for i, v in raw.items() if i.partition(":")[0] in FINDING_KINDS and i not in found
            and not entry_problem(i, v) and not v.strip().startswith("exception:")]
    return moves, gone, held


def move_entries(rec: dict, moves: list[dict]) -> list[str]:
    """Move each moved page's other entries in REC to its new path, never onto an id already
    recorded: one answer never overwrites another. Returns the entries left at their old id."""
    kept = []
    for e in moves:
        moved = {k: f"{k.partition(':')[0]}:{e['to']}" for k in rec
                 if k.partition(":")[2] == e["path"] and k != finding_id(e)}
        for k, n in moved.items():
            if n in rec:
                kept.append(f"{k}: left at its old id, since {n} is already recorded; drop one on trunk")
            else:
                rec[n] = rec.pop(k)
    return kept


def settle(rec: dict, moves: list[dict], gone: list[str]) -> list[str]:
    """The record as --apply leaves it, in REC: each move's own entry and each gone one dropped,
    then the moved pages' other entries moved. Shared by --apply and its dry run, so the two
    say the same. Returns the entries left at their old id."""
    for i in [finding_id(e) for e in moves] + gone:
        rec.pop(i, None)
    return move_entries(rec, moves)


def carry_out(root: Path, board: dict, moves: list[dict], gone: list[str]) -> list[str]:
    """Make each approved move with git mv, rename the board keys naming it, drop its entry and
    every gone one from BOARD, and move the other entries on its old path to its new one, so an
    exception recorded for the page goes with it. Returns the entries it left at their old id
    because the new one was taken: one answer never overwrites another."""
    rec = board.get("findings") if isinstance(board.get("findings"), dict) else {}
    kept = settle(rec, moves, gone)
    for e in moves:
        (root / e["to"]).parent.mkdir(parents=True, exist_ok=True)
        git("mv", e["path"], e["to"], check=True)
        for d in (root / e["path"]).parents:
            if d == root or any(d.iterdir()):
                break
            d.rmdir()
        if isinstance(board.get("docmap"), dict) and e["path"] in board["docmap"]:
            board["docmap"] = {(e["to"] if k == e["path"] else k): v for k, v in board["docmap"].items()}
        for _, sy in walk_systems(board.get("systems")):
            if sy.get("page") == e["path"]:
                sy["page"] = e["to"]
        if isinstance(board.get("boards"), list):
            board["boards"] = [e["to"] if b == e["path"] else b for b in board["boards"]]
    if rec:
        board["findings"] = rec
    else:
        board.pop("findings", None)
    return kept


def stray_fix(to: str) -> str:
    """Why a stray with a home goes there, shared by survey and update."""
    if to == f"{NOTES}/":
        return (f"a note for the owner: {NOTES}/<slug>.md, tracked, until the owner deletes it "
                f"({RULES_DIR}/rules-docs.md, Homes)")
    if to == f"{DOCUMENTS}/":
        return (f"a report the owner rules from: {DOCUMENTS}/<slug>.md, or {DOCUMENTS}/<slug>/ with its "
                f"data, until specs take it in ({RULES_DIR}/rules-docs.md, Homes)")
    return f"a repo's terms are a section of its README, one ### heading per term ({RULES_DIR}/rules-docs.md, Documentation)"


def home_fix(h: dict) -> str:
    """What to do with a rules file or a copy, shared by survey and update."""
    at = ", ".join(h["named_at"]) or "nothing"
    if h["kind"] == "reserved":
        return (f"a page under the reserved name {DATASHEETS}/, which holds vendor documents: "
                f"rename its folder, and repoint what names it ({at})")
    if h["kind"] == "rules":
        return ("a second rulebook: sort it line by line by the test in "
                f"{RULES_DIR}/rules-docs.md (Homes): a rule every task needs into AGENTS.md, the rest of how "
                f"the repo is worked into {DIR}/process/process.md, and only a fact the product must keep "
                f"into its page's Invariants; repoint what names it ({at}), then delete it. A package's own rules file may "
                "stay on the owner's word: ask, don't presume the delete")
    return (f"a copy of jig's rules in {RULES_DIR}/, which update keeps current: delete it, and point what "
            f"names it ({at}) at the ruleset in {RULES_DIR}/ that holds it")
