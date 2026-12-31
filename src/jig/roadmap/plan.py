"""The roadmap's file: its records, reading it, and what a phase or scope holds."""
from __future__ import annotations

import copy
import functools
import json
import re
import subprocess
import sys
from pathlib import Path

from jig.base.paths import CONFIG, DIR, GLOSSARY, ROADMAP, RULES_DIR, SPECS, STAGING
from jig.base.git import (
    at_rev, cwd_env, git, is_ancestor, is_main_worktree, main_root, objects_at, read_raw, show_at,
    texts_at)
from jig.base.files import (
    json_error, one_of_each, read_text, rings, same_type, strs, type_said, write_text)
from jig.board.board import Board, config_here, config_of, dotfolder, trunk_show
from jig.family.family import family_loc, load_meta, load_para, meta_checkout, para_of
from jig.family.ask import Answer, ask, is_asked
from jig.items.items import (
    ITEM_ID, REPO_ITEM, after_file, after_names, after_refs, after_repos, header_list, is_item,
    is_item_id, is_spec, item_header, item_id_of)
from jig.items.attachments import staged_files
from jig.pages.glossary import term_owners
from jig.roadmap.states import Family, _FAMILIES, family, family_states, read_once, repo_states
from jig.roadmap.held import carried_items, ended_items, forwarded_items, item_names


def roadmap_raw(rev: str = "", staged: bool = False, cwd: Path | None = None) -> str:
    """The roadmap file's own text: at REV, in the index (STAGED), or in the work tree."""
    if rev:
        return show_at(rev, ROADMAP, cwd)
    if staged:
        return git("show", f":{ROADMAP}")
    p = (cwd or main_root()) / ROADMAP
    return read_text(p, errors="replace") if p.is_file() else ""


def repo_item_state(ref: str) -> str:
    """The state of another repo's item, `<repo>:<item id>`, on that repo's trunk, read there or asked
    of its launcher: `not reached` where the repo isn't on this machine or gave no answer,
    `not found` where its trunk has no such item."""
    repo, item = REPO_ITEM.fullmatch(ref).groups()
    loc = family_loc(repo)
    if loc is None or is_asked(loc) and ask(loc).why:
        return "not reached"
    if is_asked(loc):
        return ask(loc).items.get(item, {}).get("state") or "not found"
    return read_once(repo_states, Snapshot(Board.trunk_name(loc), cwd=loc))(item) or "not found"


def asked_heads(loc: Path, said: Answer) -> dict[str, tuple[str, dict]]:
    """The items of the repo at LOC, which runs another flavor, as item_heads gives a jig repo's: each
    its launcher SAID hasn't ended, and each file in its staging folder, committed or not. An
    `after:` keeps only its waits on other repos' items."""
    flavor = dotfolder(loc)[0]
    out = {i: (f"{e['name']}.md", {"id": i, "after": ", ".join(said.waits.get(i, []))})
           for i, e in said.items.items() if e["state"] not in ("done", "cancelled")}
    folder = STAGING.replace(DIR, flavor, 1)
    for f in sorted((loc / folder).glob("*.md")) if flavor else []:
        if (head := item_header(read_text(f, errors="replace"))[0]).get("id"):
            out[head["id"]] = (f"{folder}/{f.name}", {**head, "after": ", ".join(after_repos(head))})
    return out


def plan_phases(loc: Path) -> set[str]:
    """The phases of the roadmap the repo at LOC plans from: its own, or its metarepo's."""
    raw = trunk_show(loc, ROADMAP)
    if not raw and (para := load_para(Board.trunk_name(loc), loc)) and (meta := meta_checkout(loc, para)):
        raw = trunk_show(meta, ROADMAP)
    return {p["name"] for p in roadmap_phases(raw or "")}


class Snapshot:
    """Where the roadmap's inputs are read from: a commit (trunk), the index (a merge being
    committed, which the view must describe), or the trunk checkout's files (`--write`, which
    a roadmap edit regenerates before it is committed)."""
    def __init__(self, rev: str = "", where: str = "rev", cwd: Path | None = None):
        # CWD: another repo's checkout, read at REV (its trunk), for the one roadmap's states.
        self.rev, self.where, self.cwd = rev, where, cwd

    def ls(self, folder: str) -> list[str]:
        # Tracked files only, in both checkout modes: an untracked spec draft or note isn't
        # work merge or `jig roadmap` would see. An unmerged path is listed once per stage.
        args = (["ls-tree", "-r", "--name-only", self.rev, "--", folder] if self.where == "rev"
                else ["ls-files", "--", folder])
        out = git("-c", "core.quotePath=false", *args, cwd=str(self.cwd or main_root())).splitlines()
        return list(dict.fromkeys(p for p in out if p))

    def show(self, path: str) -> str:
        if self.where == "files":
            p = main_root() / path
            return read_text(p, errors="replace") if p.is_file() else ""
        if self.where == "rev":
            return show_at(self.rev, path, self.cwd)
        return git("show", f":{path}", **({"cwd": str(self.cwd)} if self.cwd else {}))

    def texts(self, paths: list[str]) -> dict[str, str]:
        """Each of PATHS' text as show gives it, in one git call however many there are."""
        if self.where == "files":
            return {p: self.show(p) for p in paths}
        return texts_at(self.rev if self.where == "rev" else ":", paths, self.cwd)

    def landed(self, commits: set[str]) -> set[str]:
        """Those of COMMITS, as notes name them, in this tree's history. Mid-merge that history is
        both parents. `^{commit}` has git resolve a short id, a branch or an annotated tag."""
        found = objects_at([f"{c}^{{commit}}" for c in sorted(commits)], self.cwd)
        ids = {c: found[f"{c}^{{commit}}"][0] for c in commits if f"{c}^{{commit}}" in found}
        if not ids:
            return set()
        if self.where == "rev":
            tips = [self.rev]
        else:
            merge = git("rev-parse", "-q", "--verify", "MERGE_HEAD", cwd=str(main_root()))
            tips = ["HEAD"] + ([merge] if merge else [])
        asked = "".join(f"{i}\n" for i in sorted(set(ids.values()))) + "".join(f"^{t}\n" for t in tips)
        r = subprocess.run(["git", "rev-list", "--stdin"], input=asked.encode(), capture_output=True,
                           cwd=str(self.cwd) if self.cwd else None, env=cwd_env(self.cwd))
        if r.returncode:
            # One commit whose history is damaged fails the whole question: asked one by one, only it does.
            return {c for c, i in ids.items() if any(is_ancestor(i, t, self.cwd) for t in tips)}
        ahead = set(r.stdout.decode().split())
        return {c for c, i in ids.items() if i not in ahead}


SCOPE_ID = re.compile(r"[A-Za-z0-9][\w.-]*")

# The one roadmap section that isn't a phase: work with no phase, parked mid-build or not
# started, one place for both, held as entries in order. A spec it holds says `Scope: No
# phase`; it is never current, since a last phase would be ordered and made current. Reserved
# by name, so no phase can be called it.
NO_PHASE = "No phase"
RESERVED = (NO_PHASE.lower(),)


def is_list_heading(name: str, section: str = NO_PHASE) -> bool:
    """`## No phase`, or a product's `## <Product> No phase`: a list, never a phase."""
    n = name.strip().lower()
    return n == section.lower() or (section == NO_PHASE and n.endswith(" " + NO_PHASE.lower()))


def list_phase(items: list[dict]) -> dict:
    """The one list in a phase's shape, so its items are read, checked and given states as
    scopes are. It is never a phase: no phase line, no current, and no ref names it."""
    return {"name": NO_PHASE, "exit": [], "line": 0, "headed": True, "note": [], "after": [],
            "after_line": 0, "scopes": [(i["sid"], i["text"]) for i in items],
            "after_of": {i["sid"]: (i["after"], i["line"]) for i in items if i["after"]}}


def records_in(data: dict, keep=lambda heading: True):
    """Each (heading key, record) of DATA's phases' scopes and its items, in sections KEEP accepts."""
    for p in data.get("phases") or []:
        if isinstance(p, dict) and keep(phase_key(p)):
            for s in p.get("scopes") or []:
                if isinstance(s, dict):
                    yield phase_key(p), s
    for i in data.get("no_phase") or []:
        if isinstance(i, dict) and keep(list_key(str(i.get("product") or ""))):
            yield list_key(str(i.get("product") or "")), i


# The one example of each roadmap record: its fields and their types, said once. `jig update`
# writes each as the repo's template, and the commit check compares every record with it, so a
# field the example lacks, or one of another type, is refused (the owner: "once in jig.py, the
# template a copy").
ROADMAP_RECORDS = {
    "phase": {"product": "Product", "name": "alpha", "note": "What the phase is for, in prose.",
              "exit": [{"text": "What is true when the phase is done", "done": False}],
              "after": ["Product beta/scope"], "needed_by": ["Other alpha/scope"], "scopes": []},
    "scope": {"id": "scope", "text": "What the scope is for",
              "after": ["alpha/other"], "needed_by": ["Other alpha/scope"],
              "entries": ["01KCZ3Q8M2V7H4N6PXRB5TAD9C", "01KCZ3Q8M2V7H4N6PXRB5TAD9D"]},
    "no_phase": {"entry": "01KCZ3Q8M2V7H4N6PXRB5TAD9E", "product": "Product"},
}
ROADMAP_SEED_DATA = {"products": [], "phases": [], "no_phase": []}
# What each record must carry: the rest are left out when empty.
ROADMAP_REQUIRED = {"phase": ("name",), "scope": ("id",), "no_phase": ("entry",)}
# An entry a scope or No phase holds: work it plans, in the order it starts, named by its item's
# id, never its file, so a rename, a resolve or a forward leaves the entry as it is.
ENTRY = re.compile(ITEM_ID)
# What a ref to nothing should have been, for every refusal of one.
NO_REF = ("the roadmap has no phase or scope for: a ref is <phase>/<scope>, <phase>, a No phase entry, "
          "<list>/<entry>, or an entry a scope holds, <phase>/<scope>/<entry>")


def item_index(snap: "Snapshot") -> dict[str, str]:
    """Each item SNAP tracks, its id to its path: the staged files and the specs."""
    return read_once(_item_index, snap)


def _item_index(snap: "Snapshot") -> dict[str, str]:
    return {i: f for i, (f, _) in item_heads(snap).items()}


def item_heads(snap: "Snapshot") -> dict[str, tuple[str, dict]]:
    """Each item SNAP tracks, its id to its path and its header."""
    return read_once(_item_heads, snap)


def _item_heads(snap: "Snapshot") -> dict[str, tuple[str, dict]]:
    out: dict[str, tuple[str, dict]] = {}
    for f, text in snap.texts([f for f in snap.ls(STAGING) + snap.ls(SPECS) if is_item(f)]).items():
        head = item_header(text)[0]
        if head.get("id"):
            out.setdefault(head["id"], (f, head))
    return out


def item_waits(head: dict, phases, heads: dict[str, tuple[str, dict]]) -> list[tuple[str, str]]:
    """Each thing the item with HEAD waits on by its own `after:`, as (written, key): KEY is a
    phase's or scope's ref as written, or an item's id, which a wait follows wherever the roadmap
    holds the item. A file's name is each item HEADS has under it now, none once it is gone."""
    out = []
    for n in after_refs(head, phases):
        at, _, last = n.rpartition("/")
        out.append((n, last if n not in phases and (held_scope(n) or is_list_heading(at) and is_item_id(last)) else n))
    for n in after_names(head, phases):
        out += [(n, i) for i, (f, _) in heads.items() if Path(f).name == n and i != head.get("id")]
    return out


def family_item_heads(snap: "Snapshot", fam: "Family | None") -> dict[str, tuple[str, dict, dict]]:
    """Every item the roadmap may hold, its id to its path, its header and its repo's items: this
    repo's read at SNAP, each other family repo's at its trunk."""
    out: dict[str, tuple[str, dict, dict]] = {}
    for sn in [sn for _, sn in reversed(fam.others if fam is not None else [])] + [snap]:
        heads = item_heads(sn)
        out.update({i: (f, head, heads) for i, (f, head) in heads.items()})
    return out


def pending_items() -> list[tuple[str, str]]:
    """Each item file on this machine that trunk may not have yet, as (its name, its id): those in the
    trunk checkout's staging and specs folders, and those an open job's worktree has added there since
    its branch left trunk, committed or not. One the branch only kept is left out: trunk may have
    closed it since."""
    root = main_root()
    board = Board.load(root, working_tree=True)
    files = [p for d in (STAGING, SPECS) for p in (root / d).glob("*.md")]
    for at in [root / board.worktree(job) for job in board.open_jobs()]:
        if at.is_dir():
            files += [at / f for f in git(
                "-c", "core.quotePath=false", "diff", "--name-only", "--merge-base", "--no-renames", "--diff-filter=A",
                board.trunk, "--", STAGING, SPECS, cwd=str(at)).splitlines() if is_item(f)]
    return [(p.name, item_id_of(read_text(p, errors="replace"))) for p in files if p.is_file()]


def waits_left(snap: "Snapshot", fam: "Family | None", phases: list[dict], items: list[dict]):
    """A reader of what an item still waits on by its own `after:`, given its header and its
    repo's items: each wait's key, as item_waits gives it, to the wait as the roadmap refs it, or
    as written where the roadmap holds it nowhere. A name or an id trunk lacks still waits while
    one of pending_items has it, for this repo's items alone: another's files are not here. PHASES
    and ITEMS are the roadmap's, with their states. Another repo's item frees its wait only when
    done: one dropped there may be a move turned down, whose other end is deleted here."""
    names = {p["name"] for p in phases}
    done = {p["name"] for p in phases if p.get("done") or p.get("state") == "done"} \
        | {s["id"] for p in phases for s in p["scopes"] if s["state"] == "done"}
    at = {h["entry"]: f"{s['id']}/{h['entry']}" for p in phases for s in p["scopes"] for h in s["entries"]}
    at.update({i["entry"]: i["id"] for i in items})
    state_of, here = family_states(snap, fam), item_heads(snap)
    tracked, pending = {Path(f).name for f, _ in here.values()}, functools.cache(pending_items)

    def over(k: str, ours: bool) -> bool:
        if k in names or not is_item_id(k):
            return k in done
        state = state_of(k)
        # With no record of its end, an id trunk never had reads as cancelled.
        return state == "done" or state == "cancelled" and not (
            ours and k not in ended_items(snap) and k in {i for _, i in pending()})

    def left(head: dict, heads: dict) -> dict[str, str]:
        ours, waits = heads == here, item_waits(head, names, heads)
        if ours and (gone := [n for n in after_names(head, names) if n not in tracked]):
            waits += [(n, i or n) for n in gone for f, i in pending() if f == n and (not i or i != head.get("id"))]
        return {k: at.get(k, n) for n, k in waits if not over(k, ours)} \
            | {n: n for n in after_repos(head) if repo_item_state(n) != "done"}
    return left


def entry_path(entry: str, snap: "Snapshot | None" = None) -> str:
    """The file an entry's item is now, from the repo's root; "" for an item that has ended or
    lives in another repo."""
    return item_index(snap or Snapshot(where="files")).get(entry, "")


def roadmap_dumps(data: dict) -> str:
    """The roadmap file as jig writes it: one form, so two writes of one plan are one text."""
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def roadmap_parse(raw: str) -> dict | None:
    """RAW's roadmap, parsed: None where it isn't a JSON object (or one repeats a key)."""
    try:
        data = json.loads(raw, object_pairs_hook=one_of_each)
    except ValueError:
        return None
    return data if isinstance(data, dict) else None


# Each roadmap file's records, parsed once per command and shared by every reader: keyed by the
# file's text, so the trunk's, the index's and a metarepo's are each read once, and a writer's
# new text is a new key.
_RECORDS: dict[str, dict | None] = {}


def roadmap_records(raw: str) -> dict | None:
    """RAW's records, shared: readers never change them (a writer takes roadmap_load's copy)."""
    if raw not in _RECORDS:
        _RECORDS[raw] = roadmap_parse(raw)
    return _RECORDS[raw]


def roadmap_load(raw: str) -> dict | None:
    """RAW's records as a writer's own copy, or None where it isn't a JSON object."""
    data = roadmap_records(raw)
    return copy.deepcopy(data) if data is not None else None


def phase_key(p: dict) -> str:
    """A phase's name as a ref and a heading say it: `<product> <name>`, or its name alone."""
    return " ".join(x for x in (str(p.get("product") or ""), str(p.get("name") or "")) if x)


def list_key(product: str) -> str:
    """A product's No phase list as an id's first part says it: `<product> No phase`."""
    return f"{product} {NO_PHASE}" if product else NO_PHASE


def roadmap_phases(raw: str, problems: list[str] | None = None) -> list[dict]:
    """The roadmap file RAW's phases, read from its records, in the shape every reader takes:
    {name (the phase's key), product, exit: [(ticked, text)], scopes: [(id, what)], note: [lines],
    after, needed, after_of, needed_of, entries_of}. A scope's WHAT is its text.
    Each duplicate or reserved name is added to PROBLEMS by the phase, scope or item it names."""
    problems = [] if problems is None else problems
    data = roadmap_records(raw) or {}
    phases: list[dict] = []
    ids: set[str] = set()
    for p in data.get("phases") or []:
        if not isinstance(p, dict):
            continue
        key = phase_key(p)
        if key.lower() in RESERVED or is_list_heading(key):
            problems.append(f"## {key} is a reserved section, not a phase: rename the phase")
            continue
        if any(q["name"] == key for q in phases):
            problems.append(f"phase {key} appears twice")
        after, needed = strs(p.get("after")), strs(p.get("needed_by"))
        ph = {"name": key, "product": str(p.get("product") or ""), "line": 0, "headed": True,
              "exit": [(bool(e.get("done")), str(e.get("text") or "")) for e in p.get("exit") or []
                       if isinstance(e, dict)],
              "note": str(p.get("note") or "").split("\n") if p.get("note") else [],
              "after": after, "after_line": 1 if after else 0, "needed": needed,
              "scopes": [], "after_of": {}, "needed_of": {}, "entries_of": {}}
        for s in p.get("scopes") or []:
            if not isinstance(s, dict) or not s.get("id"):
                continue
            sid = f"{key}/{s['id']}"
            if sid in ids:
                problems.append(f"scope {sid} appears twice")
            ids.add(sid)
            ph["scopes"].append((sid, str(s.get("text") or "").strip()))
            ph["entries_of"][sid] = [e for e in strs(s.get("entries")) if ENTRY.fullmatch(e)]
            if s.get("after"):
                ph["after_of"][sid] = (strs(s["after"]), 1)
            if s.get("needed_by"):
                ph["needed_of"][sid] = strs(s["needed_by"])
        phases.append(ph)
    return phases


def roadmap_list_items(raw: str, problems: list[str] | None = None) -> list[dict]:
    """The roadmap file RAW's No phase entries, read from its records, each {id (the entry),
    sid (`<list>/<entry>`, jig's own key), list (its list's key, the holder `jig roadmap hold`
    names), entry, what, text, after, needed, line}.
    An entry carries no text and no waits: the work is the doc or spec it names. The
    list's order is the order its work starts in."""
    problems = [] if problems is None else problems
    data = roadmap_records(raw) or {}
    items: list[dict] = []
    for i in data.get("no_phase") or []:
        if not isinstance(i, dict) or not isinstance(i.get("entry"), str) or not ENTRY.fullmatch(i["entry"]):
            continue
        at = list_key(str(i.get("product") or ""))
        sid = f"{at}/{i['entry']}"
        items.append({"id": i["entry"], "sid": sid, "list": at, "entry": i["entry"], "what": i["entry"],
                      "text": i["entry"], "after": [], "needed": [], "line": 0})
    return items


def roadmap_holders(raw: str) -> dict[str, list[str]]:
    """{holder: its entries, in order}: each scope's id, and each No phase list's key (`No phase`,
    `<Product> No phase`). Every list a product of `products` may have is a holder, held or not,
    so `jig roadmap hold` may put an item in it before its first entry."""
    out = {sid: p["entries_of"].get(sid, []) for p in roadmap_phases(raw) for sid, _ in p["scopes"]}
    data = roadmap_records(raw) or {}
    out.setdefault(NO_PHASE, [])
    for pr in data.get("products") or []:
        if isinstance(pr, str):
            out.setdefault(list_key(pr), [])
    for i in roadmap_list_items(raw):
        out.setdefault(i["list"], []).append(i["entry"])
    return out


def section_records(raw: str) -> list[tuple[str, list]]:
    """(key, records) for each section of RAW, in order: "" holding `products`, each phase (one
    record, its scopes in it), each No phase list (its items)."""
    data = roadmap_records(raw) or {}
    out: list[tuple[str, list]] = [("", [list(data.get("products") or [])])]
    out += [(phase_key(p), [p]) for p in data.get("phases") or [] if isinstance(p, dict)]
    lists: dict[str, list] = {}
    for i in data.get("no_phase") or []:
        if isinstance(i, dict):
            lists.setdefault(list_key(str(i.get("product") or "")), []).append(i)
    return out + list(lists.items())


def same_roadmap(a: str, b: str) -> bool:
    """Whether two roadmap files hold the same records, however each is spaced."""
    return roadmap_records(a) == roadmap_records(b)


def roadmap_shape(data, where: str = ROADMAP) -> list[str]:
    """Each field of DATA the example records don't have, or of another type, and each product
    a record names that `products` doesn't include."""
    if not isinstance(data, dict):
        return [f"{where} is not a JSON object"]
    fields = list(ROADMAP_SEED_DATA)
    out = [f"{where}: `{k}` is not a roadmap field; it holds only {', '.join(fields)}"
           for k in data if k not in fields]
    for k in fields:
        if k in data and not isinstance(data[k], list):
            out.append(f"{where}: `{k}` must be a list")
    products = data.get("products") if isinstance(data.get("products"), list) else []
    if any(not isinstance(p, str) for p in products):
        out.append(f"{where}: `products` holds the glossary's product terms, each a string")

    def check(r, kind: str, at: str) -> None:
        if not isinstance(r, dict):
            out.append(f"{where}: {at} is not a {kind.replace('_', ' ')} record")
            return
        example = ROADMAP_RECORDS[kind]
        for k, v in r.items():
            if k not in example:
                out.append(f"{where}: {at} has `{k}`, which a {kind.replace('_', ' ')} record doesn't: "
                           f"it holds {', '.join(example)}")
            elif not same_type(v, example[k]):
                out.append(f"{where}: {at}'s `{k}` must be {type_said(example[k])}")
        for k in ROADMAP_REQUIRED[kind]:
            if not r.get(k):
                out.append(f"{where}: {at} has no `{k}`")
        if kind == "phase" and "exit" not in r and "scopes" not in r:
            out.append(f"{where}: {at} has neither `exit` nor `scopes`: a phase carries one or both, "
                       "either an empty list")
        if kind == "phase" and isinstance(r.get("exit"), list):
            check_box = ROADMAP_RECORDS["phase"]["exit"][0]
            for c, e in enumerate(r["exit"], 1):
                if not isinstance(e, dict):
                    continue
                said = f"{at}'s `exit` check {json.dumps(e['text'], ensure_ascii=False) if 'text' in e else c}"
                out.extend(f"{where}: {said} has `{k}`, which an exit check doesn't: it holds text and done"
                           for k in e if k not in check_box)
                out.extend(f"{where}: {said} has no `{k}`" for k in check_box if k not in e)
                out.extend(f"{where}: {said}'s `{k}` must be {type_said(check_box[k])}"
                           for k in check_box if k in e and not same_type(e[k], check_box[k]))
        # An id is written `<phase>/<id>` on one line in specs: no space and no `/` in it.
        if kind != "phase" and isinstance(r.get("id"), str) and r["id"] and not SCOPE_ID.fullmatch(r["id"]):
            out.append(f"{where}: {at}'s `id` holds a space or a /: an id is one word")
        for e in ([r["entry"]] if kind == "no_phase" and isinstance(r.get("entry"), str) else
                  r["entries"] if kind == "scope" and isinstance(r.get("entries"), list) else []):
            if isinstance(e, str) and not ENTRY.fullmatch(e):
                out.append(f"{where}: {at} holds {json.dumps(e, ensure_ascii=False)}: an entry is "
                           "an item's id, a ULID")
        prod = r.get("product")
        if isinstance(prod, str) and prod and prod not in products:
            out.append(f"{where}: {at} names product {prod}, which `products` doesn't include")
    for n, p in enumerate(data.get("phases") or [] if isinstance(data.get("phases"), list) else [], 1):
        at = f"phase {p.get('name') if isinstance(p, dict) and p.get('name') else n}"
        check(p, "phase", at)
        if isinstance(p, dict) and isinstance(p.get("scopes"), list):
            for s in p["scopes"]:
                check(s, "scope", f"{at} scope {s.get('id') if isinstance(s, dict) else '?'}")
    for n, i in enumerate(data.get("no_phase") or [] if isinstance(data.get("no_phase"), list) else [], 1):
        check(i, "no_phase", f"{NO_PHASE} entry {i.get('entry') if isinstance(i, dict) and i.get('entry') else n}")
    return out


def roadmap_file_problems(raw: str, owners: dict[str, str], glossary: str = GLOSSARY) -> list[str]:
    """What the roadmap file RAW holds that jig refuses before reading it: not JSON, a field or a
    type the example records don't have, or a product that isn't one of the glossary's product
    terms (OWNERS), or that `products` doesn't include."""
    data = roadmap_load(raw)
    if data is None:
        return [f"{ROADMAP} is not a JSON object" + (": " + json_error(raw) if raw.strip() else "")]
    out = roadmap_shape(data)
    out += [f"{ROADMAP}: product {p} is no product of {glossary}: a product there carries its repo"
            for p in data.get("products") or [] if isinstance(p, str) and p not in owners]
    return out


def unline(problem: str) -> str:
    """PROBLEM without a `line <n>: ` put first: roadmap.json's readers name the phase, scope or
    item, and a check shared with the old parser may still give a line."""
    return re.sub(r"^line \d+: ", "", problem)


OLD_ROADMAP_VIEW = "ROADMAP.md"


def head_plans(root: Path, para: dict) -> bool:
    """Whether the family of the pararepo at ROOT plans from one roadmap: its metarepo's trunk holds
    one, or that checkout isn't on this machine to ask."""
    loc = meta_checkout(root, para)
    return loc is None or trunk_show(loc, ROADMAP) is not None


def planned_by(root: Path, trunk: str) -> dict | None:
    """The pararepo settings of the repo at ROOT when it plans from its metarepo's roadmap; None for
    one planning from its own: it holds one, or no docs-only head of its holds one. The one test of it."""
    para = load_para(trunk, root)
    return para if para is not None and not trunk_show(root, ROADMAP) and head_plans(root, para) else None


def leftover_roadmap(root: Path, trunk: str) -> str:
    """The hand step for a pararepo still holding a roadmap file where its metarepo has the family's
    one, or ""."""
    para = load_para(trunk, root)
    loc = meta_checkout(root, para) if para is not None and trunk_show(root, ROADMAP) else None
    if loc is None or trunk_show(loc, ROADMAP) is None:
        return ""
    return (f"left over: {para['metarepo']}'s roadmap is the whole family's. Stage this repo's product and phases "
            f"there, then remove this file on trunk ({RULES_DIR}/rules-roadmap.md, A roadmap moves by hand)")


def roadmap_owners(fam: "Family", glossary: str | None = None) -> dict[str, str]:
    """The owners a roadmap file's products are placed and judged by: a metarepo's glossary
    (GLOSSARY's text where given, else Family's), and none in any other repo, a pararepo keeping
    its own roadmap included."""
    if fam.kind != "meta":
        return {}
    return term_owners(glossary) if glossary is not None else fam.owners


def waits_of(p: dict, sid: str) -> list[str]:
    """What scope SID of phase P waits on: its own refs, then its phase's."""
    own = p["after_of"].get(sid, ([], 0))[0]
    return own + [r for r in p["after"] if r not in own]


def held_scope(ref: str) -> str | None:
    """The scope a ref `<phase>/<scope>/<id>` names an entry of, None for any other ref: no phase
    or scope id holds a `/`."""
    parts = ref.split("/")
    return "/".join(parts[:2]) if len(parts) == 3 and ENTRY.fullmatch(parts[2]) else None


def ref_problems(phases: list[dict], items: list[dict] = (), waits: dict[str, tuple[str, list]] | None = None,
                 known=(), changed: bool = True) -> list[str]:
    """Each `(after …)` ref the roadmap can't honour, by line: one naming nothing it has, one
    naming itself (a scope its own phase, too, which waits on it), and each ring once, with all
    its members. A ring never opens on its own: every member waits on another forever. No ref
    names the one list of ITEMS itself. WAITS is each item's own, its id to its path and its
    item_waits; an item whose path is "" is in a ring but reported for no ref, and one in KNOWN
    ended. Where the roadmap isn't CHANGED, only a ring through an item with a path is reported."""
    waits = waits or {}
    names = {p["name"] for p in phases}
    # An entry a scope holds is a ref too, `<phase>/<scope>/<entry>`: a wait kept on a No phase
    # entry when it was placed. It waits on the entry alone, inside its scope.
    held = {f"{sid}/{e}": sid for p in phases for sid, es in p.get("entries_of", {}).items() for e in es}
    phases = phases + [list_phase(list(items))]
    scopes = {sid: p for p in phases for sid, _ in p["scopes"]}
    out: list[str] = []
    edges: dict[str, list[str]] = {}
    lines: dict[str, int] = {}
    entry = {i["sid"]: i["entry"] for i in items}
    for p in phases:
        waiters = [(p["name"], p["after"], p["after_line"])] if p["after_line"] else []
        waiters += [(sid, refs, n) for sid, (refs, n) in p["after_of"].items()]
        if p["after_line"]:
            lines[p["name"]] = p["after_line"]
        # A phase is done when its scopes are, so it waits on each of them.
        edges[p["name"]] = [sid for sid, _ in p["scopes"]]
        for who, refs, n in waiters:
            lines.setdefault(who, n)
            for r in refs:
                if r in held:
                    # A scope waiting on an entry it holds, or a phase on one its scope holds,
                    # waits on its own work: it never starts. The entry's order says it instead.
                    if held[r] == who:
                        out.append(f"line {n}: {who} waits on {r}, an entry it holds itself: "
                                   "put the entry first in its `entries` instead")
                    elif scopes.get(held[r], {}).get("name") == who:
                        out.append(f"line {n}: phase {who} waits on {r}, which one of its own scopes "
                                   "holds, so it waits on itself: put the entry first in that scope's `entries`")
                    else:
                        edges.setdefault(who, []).append(r.rsplit("/", 1)[1])
                    continue
                if r not in scopes and r not in names:
                    out.append(f"line {n}: {who} waits on {r}, which {NO_REF}")
                elif r == who or (who in scopes and r == scopes[who]["name"]):
                    out.append(f"line {n}: {who} waits on {r}, "
                               + ("itself" if r == who else "its own phase, which waits on it"))
                else:
                    edges.setdefault(who, []).append(r)
    for p in phases:
        for sid, _ in p["scopes"]:
            # A phase's wait is each of its scopes' wait.
            for r in p["after"]:
                if r == sid:
                    out.append(f"line {p['after_line']}: phase {p['name']} waits on {r}, one of its "
                               "own scopes, which then waits on itself")
                elif (r in scopes or r in names) and r != p["name"] or r in held and scopes[held[r]] is not p:
                    edges.setdefault(sid, []).append(r.rsplit("/", 1)[1] if r in held else r)
                    lines.setdefault(sid, p["after_line"])
    # An item starts once its scope's waits and its own are done, and its scope is done once it is.
    at: dict[str, str] = {}
    for ref, sid in held.items():
        e = ref.rsplit("/", 1)[1]
        at.setdefault(e, ref)
        edges.setdefault(e, []).extend(edges.get(sid, []))
    for ref, sid in held.items():
        edges.setdefault(sid, []).append(ref.rsplit("/", 1)[1])
    for sid, e in entry.items():
        at.setdefault(e, sid)
        edges.setdefault(sid, []).append(e)
    for i, (path, refs) in waits.items():
        for written, k in refs:
            if k == i:
                out += [f"{path} waits on {written}, itself"] if path else []
            elif k in scopes or k in names or k in at or k in waits:
                edges.setdefault(i, []).append(k)
            elif path and k not in known:
                out.append(f"{path} waits on {written}, which {NO_REF}, or an item's id or file name")
    mine = {i for i, (path, _) in waits.items() if path}
    for ring in rings(edges):
        if not changed and not ring & mine:
            continue
        # A ring the roadmap writes a wait of is reported at the first line that does.
        first = min((x for x in ring if x in lines), key=lambda x: (lines[x], x), default=None)
        said = sorted(at.get(x) or waits.get(x, ("",))[0] or x for x in ring if x not in entry)
        out.append((f"line {lines[first]}: " if first else "") + f"a ring: {', '.join(said)} wait on each "
                   "other, so none can start: drop one `after` ref")
    return out


def wait_problems(text: str, fam: "Family", snap: "Snapshot", trunk: str, written=None) -> list[str]:
    """ref_problems for roadmap TEXT with every item's own waits, this repo's items read at SNAP.
    WRITTEN is the items a commit that leaves the roadmap alone writes: only theirs are judged."""
    phases, items = roadmap_phases(text), roadmap_list_items(text)
    old = at_rev(trunk, ROADMAP)
    # A phase trunk had is still a ref, so one this change removes is refused, not read as a file.
    names = {p["name"] for p in phases + roadmap_phases(old)}
    own = item_heads(snap)
    waits = {i: (f if i in own and (written is None or f in written) else "", item_waits(head, names, heads))
             for i, (f, head, heads) in family_item_heads(snap, fam).items()}
    known: set[str] = set()
    if any(k not in waits for _, refs in waits.values() for _, k in refs):
        # An item that ended is no wait, whatever became of its place in the roadmap; one this
        # commit ends has its place in the old one.
        tip = Snapshot(trunk)
        known = set(item_index(tip)) | set(ended_items(tip)) | set(carried_items(tip)) | set(forwarded_items(tip)) \
            | {e for es in roadmap_holders(old).values() for e in es}
    out = ref_problems(phases, items, waits, known, changed=written is None)
    # A bare word that is no phase reads as a file's name, so one no item has or had is a ref to
    # nothing: a phase misspelt would wait for no file. `x.md` says it is a file, and may be gone.
    # One trunk has already passed here, so its file going later refuses no other change.
    had = {i: header_list(head.get("after")) for i, (_, head) in item_heads(Snapshot(trunk)).items()}
    bare = [(f, n) for i, (f, _) in waits.items() if f for n in header_list(own[i][1].get("after"))
            if after_file(n, names) and not n.endswith(".md") and n not in had.get(i, [])]
    if bare:
        files = {Path(f).stem for f, _ in own.values()} | {f.stem for f in staged_files(main_root())} \
            | set(item_names(Snapshot(trunk)).values())
        out += [f"{f} waits on {n}, which {NO_REF}, or an item's id or file name: a file that is gone is {n}.md"
                for f, n in bare if n not in files]
    return out


def wait_line(problem: str) -> str:
    """A wait's PROBLEM as a commit's refusal says it: led by the roadmap, or by its item's path."""
    return unline(problem) if problem.startswith(f"{DIR}/") else f"{ROADMAP} {unline(problem)}"


def unconfirmed(text: str, owners: dict[str, str]) -> list[tuple[str, str]]:
    """(waiter, ref) for each `(after …)` naming another product's scope or phase whose section
    doesn't confirm it with `(needed by <waiter>)`, on the scope, its phase, or the phase named:
    a wait one product's plan makes on another's, for the owner to rule on. It blocks nothing."""
    phases, items = roadmap_phases(text), roadmap_list_items(text)
    product: dict[str, str] = {}
    needs: dict[str, list[str]] = {}
    for p in phases:
        product[p["name"]] = product_of(p["name"], owners)
        needs[p["name"]] = p["needed"]
        for sid, _ in p["scopes"]:
            product[sid] = product[p["name"]]
            needs[sid] = p["needed_of"].get(sid, []) + p["needed"]
    for i in items:
        product[i["sid"]] = product_of(i["list"].removesuffix(" " + NO_PHASE), owners)
        needs[i["sid"]] = i["needed"]
    waits = [(p["name"], r) for p in phases for r in p["after"]]
    waits += [(sid, r) for p in phases for sid, (refs, _) in p["after_of"].items() for r in refs]
    waits += [(i["sid"], r) for i in items for r in i["after"]]
    out = []
    for who, r in waits:
        # A wait on an entry a scope holds is a wait on that scope's work.
        ref = held_scope(r) or r
        if ref not in product or not product[ref] or product[ref] == product.get(who):
            continue
        phase_of = who.rsplit("/", 1)[0] if "/" in who else who
        if not ({who, phase_of} & set(needs.get(ref, []))):
            out.append((who, r))
    return out


def roadmap_text(snap: Snapshot) -> str:
    """The roadmap file's text in SNAP."""
    return read_once(_roadmap_text, snap)


def _roadmap_text(snap: Snapshot) -> str:
    return snap.show(ROADMAP)


def specs_in(snap: Snapshot) -> dict[str, str]:
    """Every spec in SNAP, path to text, read in a fixed number of git calls."""
    return read_once(_specs_in, snap)


def _specs_in(snap: Snapshot) -> dict[str, str]:
    return snap.texts([f for f in snap.ls(SPECS) if is_spec(f)])


def meta_names(loc: Path | None, name: str = "") -> set[str]:
    """The names the metarepo checked out at LOC goes by, NAME and its config's `name`: whose
    glossary a pararepo reads, so its products controlled there read "" in term_owners."""
    own = config_of(trunk_show(loc, CONFIG) or "").get("name") or "" if loc is not None else ""
    return {name, own} - {""}


def product_of(heading: str, owners: dict) -> str:
    """The product a roadmap heading belongs to: the longest term of OWNERS its leading words
    are, case folded; "" for one of the repo's own phases or its own list."""
    h = heading.casefold()
    hits = [t for t in owners if h == t.casefold() or h.startswith(t.casefold() + " ")]
    return max(hits, key=len) if hits else ""


# A phase's type is read from its name, as the owner named the types, so no marker can
# disagree with the name: Greek letters are Prototype, `Pilot <letter>` is Pilot, and any other
# name is Production, its name the owner's choice. Types run in this order within a product.
PHASE_TYPES = ("Prototype", "Pilot", "Production")
GREEK = {"alpha", "beta", "gamma", "delta", "epsilon", "zeta", "eta", "theta", "iota", "kappa",
         "lambda", "mu", "nu", "xi", "omicron", "pi", "rho", "sigma", "tau", "upsilon", "phi",
         "chi", "psi", "omega"}


def phase_type(heading: str, product: str, terms: dict) -> str:
    """The type of phase HEADING, read from its name after PRODUCT's term, case folded. The term
    of TERMS it starts with (Family.phase_terms) is taken off only when the name reads Production
    with it on, so a product named `Beta` or `Pilot` never changes a phase named `Beta` or `Pilot A`."""
    for term in (product, product_of(heading, terms)):
        name = heading[len(term):].strip()
        if name.casefold() in GREEK:
            return "Prototype"
        if re.fullmatch(r"(?i)pilot\s+[a-z]", name):
            return "Pilot"
    return "Production"


def type_problems(phases: list[dict], owners: dict[str, str], terms: dict) -> list[str]:
    """Each phase, by line, whose type comes before the type of a phase above it in its
    product (the repo's own phases are one product): a pilot after launch reads as going back.
    OWNERS says whose phase it is, TERMS which product names its type is read after."""
    out, top = [], {}
    for p in phases:
        product = product_of(p["name"], owners)
        kind = phase_type(p["name"], product, terms)
        rank = PHASE_TYPES.index(kind)
        if product in top and rank < top[product][0]:
            out.append(f"line {p['line']}: phase {p['name']} ({kind}) comes after {top[product][1]} "
                       f"({PHASE_TYPES[top[product][0]]}): within a product, types run "
                       f"{', then '.join(PHASE_TYPES)}")
        if product not in top or rank > top[product][0]:
            top[product] = (rank, p["name"])
    return out


# What `jig init` writes, `jig update` adds and a command finding none commits.
ROADMAP_SEED = roadmap_dumps(ROADMAP_SEED_DATA)
SEED_SUBJECT = "roadmap: the empty structure jig init writes"


def roadmap_withheld(here: Path, trunk: str = "") -> str:
    """Why no roadmap is written here, or "": a pararepo plans from its metarepo's where that has
    one, and a root ROADMAP.md that is the repo's own is a roadmap for the owner to move in first."""
    if (para := para_of(config_here(here)) or (load_para(trunk) if trunk else None)) and head_plans(here, para):
        return "para"
    if not (here / ROADMAP).exists() and ((here / OLD_ROADMAP_VIEW).is_file() or trunk and at_rev(trunk, OLD_ROADMAP_VIEW)):
        return (f"{OLD_ROADMAP_VIEW} is the repo's own: move what it holds into {ROADMAP} first, "
                "with `jig roadmap draft` and `jig roadmap edit` (`jig update` lists it)")
    return ""


def empty_roadmap(raw: str) -> bool:
    """A roadmap holding no phase and no item: the seed, or one emptied since."""
    return not roadmap_phases(raw) and not roadmap_list_items(raw)


def write_seed(here: Path) -> None:
    (here / ROADMAP).parent.mkdir(parents=True, exist_ok=True)
    write_text(here / ROADMAP, ROADMAP_SEED)


def ensure_roadmap(root: Path, trunk: str = "", *, init: bool = False, write: bool = True) -> None:
    """The roadmap's empty structure where a repo planning from its own has none. INIT: in
    ROOT's files, left uncommitted like the rest of init. Otherwise trunk's: committed alone
    in the trunk checkout on trunk with nothing staged (R5, and `merge` and `rig --close`
    refuse a dirty tree), and anywhere else, or without WRITE, one line saying where it is
    written. Lines go to stderr, so `--json` stays parseable."""
    if init:
        if (para := para_of(config_here(root))) and head_plans(root, para) \
                and (root / ROADMAP).is_file() and empty_roadmap(read_raw(root / ROADMAP)):
            # An init before the config named a docs-only head wrote the seed: a pararepo plans from its
            # metarepo's, and an empty structure holds nothing.
            if git("ls-files", "--", ROADMAP, cwd=str(root)):
                git("rm", "-q", "-f", "--", ROADMAP, check=True, cwd=str(root))
            else:
                (root / ROADMAP).unlink(missing_ok=True)
            print(f"removed {ROADMAP}, the empty structure: a pararepo plans from its metarepo's roadmap")
            return
        why = "" if (root / ROADMAP).exists() else roadmap_withheld(root)
        if (root / ROADMAP).exists() or why == "para":
            return
        if why:
            print(f"{ROADMAP} not written: {why}")
            return
        write_seed(root)
        print(f"wrote {ROADMAP}, the roadmap's empty structure")
        return
    main = main_root()
    trunk = trunk or Board.trunk_name(main)
    # A metarepo with none has families whose repos each keep their own: only its owner starts one.
    if at_rev(trunk, ROADMAP) or load_meta(trunk) is not None:
        return
    why = roadmap_withheld(main, trunk)
    if why == "para":
        return
    if why:
        print(f"jig: {trunk} has no {ROADMAP}: {why}", file=sys.stderr)
        return
    held = seed_held(root, main, trunk, write)
    if held:
        print(f"jig: {trunk} has no {ROADMAP}: {held}", file=sys.stderr)
        return
    write_seed(main)
    git("add", "--", ROADMAP, check=True, cwd=str(main))
    subject = SEED_SUBJECT
    # The pathspec commits this file alone, whatever else the index holds.
    if subprocess.run(["git", "commit", "-q", "-m", subject, "--", ROADMAP],
                      cwd=str(main)).returncode:
        print(f"jig: {ROADMAP} is written and staged but not committed: fix what the hook refused, "
              "then `git commit`", file=sys.stderr)
        return
    _FAMILIES.clear()
    print(f"jig: committed {ROADMAP} on {trunk}: {subject}", file=sys.stderr)


def in_progress(where: Path) -> str:
    """The git operation under way in WHERE's checkout, or "": a commit jig makes there by itself
    would otherwise become that merge's or pick's commit, under jig's subject. A clean tree
    doesn't show it: a clean `git merge --no-commit` stages nothing a status reports."""
    return next((what for ref, what in (("MERGE_HEAD", "a merge"), ("CHERRY_PICK_HEAD", "a cherry-pick"),
                                         ("REVERT_HEAD", "a revert"), ("rebase-apply", "a rebase or `git am`"),
                                         ("rebase-merge", "a rebase"))
                 if Path(git("rev-parse", "--path-format=absolute", "--git-path", ref, cwd=str(where))).exists()),
                "")


def seed_held(root: Path, main: Path, trunk: str, write: bool) -> str:
    """Why the seed isn't committed here, said as what to do, or "" when it may be: its commit
    is the trunk checkout's own, and never lands inside someone's merge or staged work."""
    later = f"`jig roadmap` in the {trunk} checkout writes it"
    if not is_main_worktree(root):
        return f"this is a worktree, not the {trunk} checkout: {later}"
    if not write:
        return later
    if git("branch", "--show-current") != trunk:
        return f"the {trunk} checkout is on another branch: {later} once it is back on {trunk}"
    state = in_progress(main)
    if state:
        return f"{state} is in progress here: finish it, then {later}"
    if (main / ROADMAP).exists():
        return (f"{ROADMAP} is here but not on {trunk}, perhaps left staged by a refused commit: "
                "commit it, or remove it and run `jig roadmap` again")
    if git("diff", "--cached", "--name-only", cwd=str(main)):
        return f"changes are staged here: commit or unstage them, then {later}"
    return ""


def roadmap_problems(text: str, fam: "Family", trunk: str, snap: "Snapshot | None" = None) -> list[str]:
    """Each thing in roadmap TEXT jig refuses or reports, by line: its shape, its refs,
    an owner jig doesn't know.
    `jig roadmap` prints them; `jig roadmap edit` refuses a draft holding any."""
    problems: list[str] = []
    parsed = roadmap_phases(text, problems)
    roadmap_list_items(text, problems)
    problems += wait_problems(text, fam, snap or Snapshot(trunk), trunk)
    problems += type_problems(parsed, fam.owners, fam.phase_terms())
    problems += [f"product {pr}: its Repo: names {o}, which `jig repos` doesn't know"
                 for pr, o in fam.unknown_owners()]
    return [unline(x) for x in problems]


def scopes_holding(board: "Board") -> dict[str, list[str]]:
    """{id: each scope or No phase list holding it}, in the roadmap this repo plans from: trunk's,
    or in a pararepo its metarepo's trunk, read from its local checkout."""
    fam = family(main_root(), board.trunk)
    raw = fam.text if fam.reads_meta else roadmap_text(Snapshot(board.trunk))
    out: dict[str, list[str]] = {}
    for h, es in roadmap_holders(raw or "").items():
        for e in es:
            out.setdefault(e, []).append(h)
    return out
