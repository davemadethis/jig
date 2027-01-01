"""Each item's state, from the specs and handoff notes on trunk."""
from __future__ import annotations

import concurrent.futures
import copy
import functools
import json
import posixpath
import re
from pathlib import Path
from typing import NamedTuple

from jig.base.paths import DIR, GLOSSARY, HANDOFFS, JOBS, ROADMAP, SPECS
from jig.base.git import git, main_root, show_at
from jig.base.files import read_text
from jig.board.board import Board, config_at, trunk_show
from jig.registry.registry import repo_path
from jig.family.family import FamilyRecord, family_loc, family_record, meta_checkout, meta_of
from jig.family.ask import Answer, ask, is_asked
from jig.items.specs import bug_for, spec_key
from jig.items.items import (
    ITEM_ID, after_repos, is_item_id, is_spec, item_header, item_id_of)
from jig.pages.glossary import glossary_products, term_owners
from jig.roadmap.plan import (
    NO_PHASE, Snapshot, family_item_heads, item_heads, item_index, list_phase, meta_names,
    phase_type, planned_by, product_of, repo_item_state, roadmap_list_items, roadmap_phases,
    roadmap_text, specs_in, waits_left, waits_of)
from jig.roadmap.held import (
    carried_items, carrier_at, ended_items, forwarded_items, item_names, message_successors,
    own_items, ref_label, trunk_messages)
from jig.roadmap.show import entry_names


def spec_waits(board: "Board", text: str) -> list[str]:
    """What the spec TEXT still waits on, one line each saying whose wait it is: its own `after:`,
    its scope's, or its phase's."""
    head = item_header(text)[0]
    snap, fam = Snapshot(board.trunk), family(main_root(), board.trunk)
    phases, items = roadmap_full(snap, fam) or ([], [])
    called = entry_names(phases, items)
    out = {r: "its own `after:`" for r in waits_left(snap, fam, phases, items)(head, item_heads(snap)).values()}
    for n in [n for n in after_repos(head) if n in out]:
        repo, state = n.partition(":")[0], repo_item_state(n)
        loc = family_loc(repo)
        out[n] += f": {state} in {repo}" if state != "not reached" else f": {repo} is not reached, as " + (
            "`jig repos` lists no checkout of it here" if loc is None else ask(loc).why)
    for p in phases:
        for s in p["scopes"]:
            if head.get("id") in [h["entry"] for h in s["entries"]]:
                for r in s["waits"]:
                    out.setdefault(r, f"phase {p['name']}'s `after`" if r in p["waits"] else f"scope {s['id']}'s `after`")
    return [f"{ref_label(r, called)}, by {whose}" for r, whose in out.items()]


def waiting_specs(root: Path, board: "Board") -> dict[str, str]:
    """Specs no job has taken yet, path → text: no open job names it, and no handoff note's
    `Spec:` line names it, by its path or its file name alone, but for a note of another item. A
    spec leaves when it is deleted."""
    named = {spec_key(root, j["spec"]) for j in board.jobs.values() if j.get("spec")}
    noted: list[tuple[str, tuple]] = []
    notes = root / HANDOFFS
    for n in notes.glob("*.md") if notes.is_dir() else []:
        body = read_text(n, errors="replace")
        noted += [(spec_key(root, note_spec(s)), note_items(body)) for s in re.findall(r"^Spec:[ \t]*(\S+)", body, re.M)]
    files = {rel: f for f in sorted((root / SPECS).glob("*.md"))
             if is_spec(rel := f.relative_to(root).as_posix())}
    out = {}
    for rel, f in files.items():
        if rel in named or f.name in named:
            continue
        text = read_text(f, errors="replace")
        if any(s in (rel, f.name) and not other_item(items, text) for s, items in noted):
            continue
        # A bug spec is built in the job it names and reaches trunk only with that job's merge.
        if bug_for(text):
            continue
        out[rel] = text
    return out


NOTE_SPECS_WAS = f"{DIR}/specs/"


def note_spec(path: str) -> str:
    """A note's `Spec:` path where the spec is: notes are history, never rewritten, and every
    repo holds notes written when the specs folder was `.jig/specs/`."""
    path = posixpath.normpath(path)
    return SPECS + path[len(NOTE_SPECS_WAS):] if path.startswith(NOTE_SPECS_WAS) else path


def note_items(body: str) -> tuple:
    """The ids of the items a handoff note is about, from its header."""
    return tuple(re.findall(r"^Id: (\S+)", note_head(body), re.M))


def other_item(items: tuple, text: str) -> bool:
    """Whether a note about ITEMS is about another item than the spec whose text is TEXT: an earlier
    spec's of the same name. A note or a spec with no id is told by its name alone."""
    return bool(items) and is_item_id(iid := item_id_of(text)) and iid not in items


class Note(NamedTuple):
    """A handoff note as the roadmap and rig read it; SPEC is where the spec is now, "" for none."""
    path: str
    body: str
    spec: str
    date: str
    partial: bool
    landed: bool
    items: tuple = ()


_READ: dict[tuple, object] = {}


def read_once(read, snap: Snapshot):
    """READ(SNAP), once per commit and checkout for the command. Kept under the commit's id, never
    the branch's name, which a commit in the same command moves. The index and the files change
    within a command, so their answer is never kept."""
    commit = ("" if snap.where != "rev" else snap.rev if re.fullmatch(r"[0-9a-f]{40,64}", snap.rev) else
              git("rev-parse", "-q", "--verify", f"{snap.rev}^{{commit}}", cwd=str(snap.cwd) if snap.cwd else None))
    if not commit:
        return read(snap)
    key = (read.__name__, commit, str(snap.cwd or Path.cwd()))
    if key not in _READ:
        _READ[key] = read(Snapshot(commit, cwd=snap.cwd))
    return _READ[key]


def notes_in(snap: Snapshot) -> list[Note]:
    """Every handoff note in SNAP, read in a fixed number of git calls."""
    return read_once(_notes_in, snap)


def _notes_in(snap: Snapshot) -> list[Note]:
    bodies = snap.texts(snap.ls(HANDOFFS))
    found = lambda pattern, body: m.group(1) if (m := re.search(pattern, body, re.M)) else ""
    commits = {n: found(r"^Commit: (\w+)", body) for n, body in bodies.items()}
    landed = snap.landed(set(commits.values()) - {""})
    return [Note(n, body, note_spec(s) if (s := found(r"^Spec: (\S+)", body)) else "",
                 found(r"^Date: (\S+)", body), bool(re.search(r"^Partial: yes", body, re.M)), commits[n] in landed,
                 note_items(body))
            for n, body in bodies.items()]


def notes_by_age(snap: Snapshot) -> list[Note]:
    """Every handoff note in SNAP, oldest first: by `Date:`, then by when each reached trunk (one a
    merge in progress brings is the newest), then by the day's number, -2 after the first, which by
    name alone sorts before it."""
    return read_once(_notes_by_age, snap)


def _notes_by_age(snap: Snapshot) -> list[Note]:
    log = git("-c", "core.quotePath=false", "log", "--first-parent", "-m", "--reverse", "--diff-filter=A", "--no-renames",
              "--format=%x01", "--name-only", snap.rev if snap.where == "rev" else "HEAD", "--", HANDOFFS,
              cwd=str(snap.cwd) if snap.cwd else None)
    came = {f: i for i, files in enumerate(log.split("\x01")) for f in files.splitlines() if f}
    nth = lambda n: int(m.group(1)) if (m := re.search(r"-\d{4}-\d{2}-\d{2}-(\d+)\.md$", n.path)) else 1
    return sorted(notes_in(snap), key=lambda n: (n.date, came.get(n.path, len(came) + 1e9), nth(n), n.path))


def newest_notes(snap: Snapshot) -> dict[str, Note]:
    """Each spec to the newest landed note naming it, which says its state: done, or in flight where
    that note is partial. A note may name its spec by file name alone, so specs go by that."""
    return {Path(n.spec).name: n for n in notes_by_age(snap) if n.landed and n.spec.endswith(".md")}


def full_notes(snap: Snapshot) -> list[tuple[Note, "Note | None"]]:
    """Each landed note that isn't partial, oldest first, with the newer partial note that reopened
    its spec, or None. A later spec of the same name is another item: its note reopens nothing."""
    newest = newest_notes(snap)
    reopened = lambda n, last: last and last.partial and (not n.items or set(n.items) & set(last.items))
    return [(n, last if reopened(n, last := newest.get(Path(n.spec).name)) else None)
            for n in notes_by_age(snap) if n.landed and not n.partial]


def newest_note(notes: dict[str, Note], spec: str, text: str) -> "Note | None":
    """The newest of NOTES (`newest_notes`) about SPEC, whose text is TEXT, or None."""
    n = notes.get(Path(spec).name)
    return None if n and other_item(n.items, text) else n


def in_flight_specs(snap: Snapshot, board: "Board") -> list[tuple[str, str]]:
    """(spec, its newest note) for each spec in the tree whose newest note is partial and that no
    open job names: work begun that nothing is building."""
    held = {Path(j["spec"]).name for j in board.jobs.values() if is_spec(j.get("spec", ""))}
    notes = newest_notes(snap)
    return [(f, n.path) for f, text in specs_in(snap).items()
            if (n := newest_note(notes, f, text)) and n.partial and Path(f).name not in held]


def finished_specs(snap: Snapshot, board: "Board", job: str = "", named: set[str] | None = None) -> list[dict]:
    """The specs whose work is done and that nothing still holds: complete and named by no open
    job, or a `Bug-for:` spec whose job has left the board (a bug spec reaches trunk only with
    its job's merge). Each with its completing note ("" for a bug spec). With JOB, only that
    job's: the specs its notes name (NAMED) and its `Bug-for:` specs."""
    notes = newest_notes(snap)
    held = {posixpath.normpath(j["spec"]) for j in board.jobs.values() if is_spec(j.get("spec", ""))}
    named = {posixpath.normpath(x) for x in named or ()}
    out = []
    for f, text in specs_in(snap).items():
        bug = bug_for(text)
        carry = ""
        if bug:
            if bug in board.jobs or job and bug != job:
                continue
            note = ""
            # Its Scope: and staged marks outlive it on its job's note, as its job's spec's do.
            carry = job_note(snap, bug)
        else:
            last = newest_note(notes, f, text)
            note = last.path if last and not last.partial else ""
            if not note or f in held or Path(f).name in {Path(h).name for h in held}:
                continue
            if job and f not in named and Path(f).name not in named:
                continue
        out.append({"spec": f, "note": note, "carry": carry or note})
    return out


def job_note(snap: Snapshot, job: str) -> str:
    """JOB's newest landed note that isn't partial, by its `# Handoff:` title, or "": what keeps a bug
    spec's id, done with its job though the job's own spec is reopened."""
    # The title on the first line, as handoff_notes reads it: a quoted one in the prose isn't.
    return next((n.path for n, _ in reversed(full_notes(snap))
                 if n.body.split("\n", 1)[0] == f"# Handoff: {job}"), "")


def note_head(text: str) -> str:
    """A handoff note's header, above its first section: where its `Spec:` and `Id:` lines are."""
    return text.split("\n## ", 1)[0]


def names_item(text: str, iid: str) -> bool:
    """TEXT names the item IID as a whole id, not part of a longer one."""
    return bool(iid) and re.search(rf"(?<![\w.?-]){re.escape(iid)}(?![\w.-])", text) is not None


ANY_ITEM = re.compile(rf"(?<![\w.?-]){ITEM_ID}(?![\w.-])")


def carried_lines(text: str, own: str = "") -> list[str]:
    """TEXT's `Source:` lines naming an item other than OWN: the staged files a spec carries."""
    return [l.rstrip() for l in re.findall(r"^Source: .*$", text, re.M)
            if any(m != own for m in ANY_ITEM.findall(l))]


def carrier_of(root: Path, iid: str) -> str:
    """The spec in the specs folder, else the landed note, whose `Source:` line names IID: what
    carries a staged file, from the repo's ROOT. "" for none."""
    for f in sorted((root / SPECS).glob("*.md")):
        if any(names_item(l, iid) for l in carried_lines(read_text(f, errors="replace"))):
            return f.relative_to(root).as_posix()
    return note_carrying(Snapshot(Board.trunk_name(root)), iid)


def note_carrying(snap: Snapshot, iid: str) -> str:
    """The landed note that isn't partial whose header names IID on a `Source:` line: a closed spec's
    record of what its job built, a bug spec's too though the job's own is reopened. "" for none."""
    return next((n.path for n, _ in full_notes(snap)
                 if any(names_item(l, iid) for l in carried_lines(note_head(n.body)))), "")


class Family:
    """A metarepo and its pararepos planning from one roadmap, the metarepo's, read live from
    its checkout's trunk and never at a release (R6: "read it live"). A repo with no metarepo, or
    whose metarepo holds no roadmap, plans from its own, and so does a pararepo until its leftover
    one is moved in (leftover_roadmap). Built once per command; every roadmap reader takes it, so no site reads the roadmap its own way.
    CONF, where given, is the repo's config in place of its trunk's."""

    def __init__(self, root: Path, trunk: str, conf: dict | None = None):
        conf = config_at(trunk, root) if conf is None else conf
        self.root, self.trunk = root, trunk
        self.kind, self.meta_loc, self.meta_name = "own", None, ""
        self.text = roadmap_text(Snapshot(trunk, cwd=root))
        # The glossary ideas' labels name terms of: the metarepo's in a family, read where the roadmap
        # is; a repo's own otherwise. None when there is none, or it can't be reached.
        self.glossary: str | None = show_at(trunk, GLOSSARY, root) or None
        self.owners: dict[str, str] = {}
        self.others: list[tuple[str, Snapshot]] = []   # the other reachable jig repos' trunks
        self.asked: list[tuple[str, Path]] = []        # those on another flavor, asked for their items
        self.told: dict[str, str] = {}                 # each item one of them answered for, to its name
        self.unreachable: list[str] = []
        self.rec = FamilyRecord("")    # the family this roadmap is read in: every other repo is found there
        meta, para = meta_of(conf), planned_by(root, trunk)
        if meta is not None:
            self.kind, self.meta_loc = "meta", root
            self.owners = term_owners(self.glossary or "", None if root == main_root() else meta_names(root))
            rec = self.rec = family_record(root, conf)
        elif para is not None:
            self.kind, self.meta_name = "para", para.get("metarepo", "")
            self.meta_loc = meta_checkout(root, para)
            if self.meta_loc is None:
                self.unreachable.append(self.meta_name)
                self.glossary = None
                return
            self.text = trunk_show(self.meta_loc, ROADMAP) or ""
            self.glossary = trunk_show(self.meta_loc, GLOSSARY) or None
            self.owners = term_owners(self.glossary or "", meta_names(self.meta_loc, self.meta_name))
            self.others.append((self.meta_name, Snapshot(Board.trunk_name(self.meta_loc), cwd=self.meta_loc)))
            rec = self.rec = family_record(root, conf)
        else:
            return
        for name in rec.members:
            loc = rec.repos[name]
            if loc.resolve() == root.resolve():
                continue
            if is_asked(loc):
                self.asked.append((name, loc))
            else:
                self.others.append((name, Snapshot(Board.trunk_name(loc), cwd=loc)))
        # No list of members is kept, so a repo missing here is known by the products it owns.
        self.unreachable += sorted({gone for p in self.owners if (gone := self.owner_gone(p))})

    @functools.cached_property
    def answers(self) -> list[Answer]:
        """What each member on another flavor says of its items: asked side by side, and only once an
        entry is in no repo read here, so a family with none held waits on no launcher."""
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            got = list(pool.map(ask, [loc for _, loc in self.asked]))
        self.unreachable += [n for (n, _), a in zip(self.asked, got) if a.why]
        return got

    def asked_state(self, entry: str) -> str:
        """ENTRY's state as the member on another flavor that has it says, "" where none has."""
        said = next((a.items[entry] for a in self.answers if entry in a.items), None)
        if said is None:
            return ""
        self.told[entry] = said["name"]
        return said["state"]

    def phase_terms(self, glossary: str | None = None) -> dict:
        """The product names a phase's name may start with, for its type only: in a repo planning
        from its own roadmap, its own glossary's products (GLOSSARY's text where given, as a commit
        has it), whose `owners` is empty as it has no product level; elsewhere, `owners`."""
        if self.kind != "own":
            return self.owners
        return glossary_products((self.glossary or "") if glossary is None else glossary)

    @property
    def glossary_name(self) -> str:
        """The glossary as a refusal names it: the metarepo's, prefixed, when read from there."""
        return f"{self.meta_name}'s {GLOSSARY}" if self.kind == "para" else GLOSSARY

    @property
    def reads_meta(self) -> bool:
        """The roadmap is the metarepo's, read from another checkout."""
        return self.kind == "para"

    def owner_loc(self, product: str) -> Path | None:
        """Where a product's controlling repo is checked out; the metarepo for one it controls."""
        owner = self.owners.get(product, "")
        if not owner:
            return self.meta_loc
        return self.rec.loc_of(owner)

    def owner_gone(self, product: str) -> str:
        """The repo a product's owner names when it can't be reached here, else ""."""
        owner = self.owners.get(product, "")
        return owner if product and owner and self.owner_loc(product) is None else ""

    def ours(self, product: str) -> bool:
        """Whether this repo builds the work under a heading of PRODUCT ("" for the
        metarepo's own sections): rig offers only that."""
        if self.kind == "own":
            return True
        if self.kind == "meta":
            return not product or self.owners.get(product) == ""
        loc = self.owner_loc(product) if product else None
        return loc is not None and loc.resolve() == self.root.resolve()

    def unknown_owners(self) -> list[tuple[str, str]]:
        """(product, repo) for each product heading whose `Repo:` names no repo jig knows."""
        heads = {p["name"] for p in roadmap_phases(self.text)} | {i["list"] for i in roadmap_list_items(self.text)}
        prods = {product_of(h, self.owners) for h in heads} - {""}
        return sorted((pr, self.owners[pr]) for pr in prods
                      if self.owners[pr] and repo_path(self.owners[pr]) is None)


_FAMILIES: dict[tuple[str, str], "Family"] = {}


def family(root: Path | None = None, trunk: str = "") -> "Family":
    """This repo's family, built once per command: every roadmap reader asks for it. Keyed on
    the trunk checkout, whatever worktree asks, so a job's worktree never sees its own repo
    as another one."""
    root = main_root()
    trunk = trunk or Board.trunk_name(root)
    key = (str(root.resolve()), trunk)
    if key not in _FAMILIES:
        _FAMILIES[key] = Family(root, trunk)
    return _FAMILIES[key]


def repo_states(snap: Snapshot) -> "Callable[[str], str]":
    """A reader of each item's state in SNAP's repo, as another repo asks it: "" for an id that repo
    never had. An item split or joined there keeps the id asked by, so it reads under way until
    each item it became has ended, then done only if all of them are: a piece dropped landed nowhere,
    and a split naming no ids says nothing landed.
    One its trunk doesn't know yet is a staged file still to do."""
    state = entry_states(snap)
    known = own_items(snap)
    became = message_successors(trunk_messages(snap))

    def read(entry: str) -> str:
        if entry not in known:
            return ""
        said = state(entry)
        if said != "cancelled" or entry not in became:
            return said
        into = [read(i) for i in became[entry]]
        return "under way" if any(x not in ("done", "cancelled") for x in into) else "done" if into and "cancelled" not in into else said
    return read


def family_states(snap: Snapshot, fam: "Family | None") -> "Callable[[str], str]":
    """Each entry's state, read live: this repo's items at SNAP, another family repo's at its trunk
    (FAM's snapshots) or as its launcher says, `not reached` where no repo of the family on this
    machine has the item."""
    # A pararepo's split leaves the old id in the metarepo's roadmap, so its own reader follows it too.
    own = (repo_states if fam is not None and fam.kind == "para" else entry_states)(snap)
    # An id names no repo: each repo is asked whether it has the item.
    here = set(item_index(snap)) | set(ended_items(snap)) | set(carried_items(snap))
    others = [read_once(repo_states, sn) for _, sn in (fam.others if fam is not None else [])]

    def state(entry: str) -> str:
        if fam is None or fam.kind == "own" or entry in here:
            return own(entry)
        return next((x for read in others if (x := read(entry))), "") or fam.asked_state(entry) or "not reached"
    return state


def family_item_names(snap: Snapshot, fam: "Family | None") -> dict[str, str]:
    """Each item's name, as family_states gives its state: this repo's items read at SNAP, another
    family repo's at its trunk (FAM's snapshots). An id names no repo, so this repo's name wins."""
    out: dict[str, str] = {}
    for _, sn in reversed(fam.others if fam is not None else []):
        out.update(item_names(sn))
    out.update(item_names(snap))
    return out


_FULL: dict[tuple, object] = {}


def roadmap_full(snap: Snapshot, fam: "Family | None" = None) -> tuple[list[dict], list[dict]] | None:
    """roadmap_state's reading, once per commit and family for the command: rig and the hooks
    ask for it several times, and each read pulls every repo the family reaches. Callers get
    their own copy, since some annotate what they read."""
    key = (snap.rev, str(snap.cwd), id(fam)) if snap.where == "rev" else None
    if key is None:
        return _roadmap_full(snap, fam)
    if key not in _FULL:
        _FULL[key] = _roadmap_full(snap, fam)
    return copy.deepcopy(_FULL[key])


def _roadmap_full(snap: Snapshot, fam: "Family | None" = None) -> tuple[list[dict], list[dict]] | None:
    """(phases, the one list's items), every scope and item with its specs and state, every
    phase with its state; None when there is no roadmap. The list is given states as a
    phase's scopes are, and is never a phase: it has no state, and is never current. With a
    family FAM, the roadmap is the metarepo's, its states pulled from every repo FAM reaches,
    each product with a current phase of its own; a product whose owner can't be reached
    reads `unknown`."""
    text = fam.text if fam is not None and fam.reads_meta else snap.show(ROADMAP)
    if not text:
        return None
    owners = fam.owners if fam is not None else {}
    terms = fam.phase_terms() if fam is not None else {}
    phases = roadmap_phases(text)
    items = roadmap_list_items(text)
    lp = list_phase(items)
    for p in phases:
        p["product"] = product_of(p["name"], owners)
        p["type"] = phase_type(p["name"], p["product"], terms)
    state_of = family_states(snap, fam)
    own = item_index(snap)
    names = family_item_names(snap, fam)

    def hold(e: str) -> dict:
        state = state_of(e)     # first: asking for it is what tells a name read nowhere here
        return {"entry": e, "name": names.get(e) or (fam.told.get(e) if fam is not None else "") or e,
                "state": state, "path": own.get(e, "")}
    for p in phases + [lp]:
        p["scopes"] = [{"id": sid, "what": what,
                        "after": waits_of(p, sid),
                        "entries": [hold(e) for e in p.get("entries_of", {}).get(sid, [])]}
                       for sid, what in p["scopes"]]
        for s in p["scopes"]:
            s["product"] = p.get("product", "")
            # A scope is taken only by what it holds: one holding nothing is open.
            s["state"] = entries_state(s["entries"]) if s["entries"] else "open"
        # A phase with nothing in it has nothing to finish, so it is never done: it would
        # otherwise read as finished work.
        p["empty"] = not p["scopes"] and not p["exit"]
        p["done"] = not p["empty"] and all(s["state"] == "done" for s in p["scopes"]) and all(t for t, _ in p["exit"])
    # A No phase entry is its own work: its state is the entry's (waiting, under way or done).
    for s, i in zip(lp["scopes"], items):
        s.update(item=i["id"], line=0, entry=i["entry"],
                 list=i["list"], state=state_of(i["entry"]), entries=[hold(i["entry"])],
                 product=product_of(i["list"].rsplit(" ", 2)[0] if i["list"] != NO_PHASE else "", owners))
    # Specs and notes are read from every repo reached; a product's owner out of reach may hold
    # the one that takes a scope, so its state is unknown rather than open.
    gone = {pr for pr in owners if fam is not None and fam.owner_gone(pr)}
    for x in [sc for p in phases for sc in p["scopes"]] + lp["scopes"]:
        if x["product"] in gone and x["state"] != "done":
            x["state"] = "unknown"
    # Blocked is derived from refs, as states are from specs: a qualifier, never a fourth state.
    # An item its own repo cancelled holds nothing up, as a done one doesn't.
    over = ("done", "cancelled")
    done = {p["name"] for p in phases if p["done"]} | {s["id"] for p in phases + [lp] for s in p["scopes"]
                                                       if s["state"] in over} \
        | {f"{s['id']}/{h['entry']}" for p in phases for s in p["scopes"] for h in s["entries"] if h["state"] in over}
    left, heads = waits_left(snap, fam, phases, lp["scopes"]), family_item_heads(snap, fam)
    for h in [h for p in phases + [lp] for s in p["scopes"] for h in s["entries"]
              if h["entry"] in heads and h["state"] not in ("done", "cancelled")]:
        if waits := left(*heads[h["entry"]][1:]):
            h["waits"] = list(dict.fromkeys(waits.values()))
    for s in lp["scopes"]:
        s["after"] = s["waits"] = s["entries"][0].get("waits", [])
    lp.pop("done", None)
    # Each product's phases are ordered among themselves in file order, and so are the repo's
    # own: nothing orders one product after another but an (after …).
    current: set[str] = set()
    for p in phases:
        p["waits"] = [r for r in p["after"] if r not in done]
        for s in p["scopes"]:
            s["waits"] = [r for r in s["after"] if r not in done]
        # A phase still waiting on another isn't current work: the next one that can be is.
        if p.pop("done"):
            p["state"] = "done"
        elif p["product"] not in current and not p["waits"]:
            p["state"] = "current"
            current.add(p["product"])
        else:
            p["state"] = "next"
    return phases, lp["scopes"]


def entry_states(snap: Snapshot):
    """A reader of each entry's state at SNAP, from where its item is: *done* once a landed note
    names its id or a commit resolved it; *staged* in the staging folder; *under way* while an
    open job's spec is it; *specced* in the specs folder otherwise; *cancelled* once dropped,
    split or joined (or gone with no record of its end)."""
    index = item_index(snap)
    ended = ended_items(snap)
    try:
        jobs = json.loads(snap.show(JOBS) or "{}")
    except ValueError:
        jobs = {}
    building = {posixpath.normpath(j["spec"]) for j in jobs.values() if isinstance(j, dict) and is_spec(j.get("spec") or "")}

    carried, forwarded = carried_items(snap), forwarded_items(snap)

    def state(entry: str, seen: frozenset = frozenset()) -> str:
        if ended.get(entry) == "done":
            return "done"
        f = index.get(entry)
        if f is None and entry in carried and entry not in seen:
            # Carried into a spec: its work is the carrier's, found by the id its `Source:` names,
            # done once that spec's note lands. With no carrier found, what became of it is unknown.
            kind, c = carrier_at(snap, entry)
            return "done" if kind == "note" else state(c, seen | {entry}) if kind == "spec" else "unknown"
        if f is None and entry in forwarded:
            # Its work went to another repo, read there; from here alone it is unknown.
            return "unknown"
        if f is None:
            return ended.get(entry, "cancelled")
        if not is_spec(f):
            return "staged"
        return "under way" if f in building else "specced"
    return state


def entries_state(entries: list[dict]) -> str:
    """A scope's state from what it holds: done when every entry has ended; open while it holds
    only staged items, none of its work specced yet; taken otherwise (the owner: a scope is a
    container, and its specs are its work)."""
    states = [h["state"] for h in entries]
    if all(x in ("done", "cancelled") for x in states):
        return "done"
    return "open" if all(x in ("staged", "cancelled") for x in states) else "taken"
