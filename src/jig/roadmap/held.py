"""Which entries the roadmap holds, and how one ended."""
from __future__ import annotations

import re
from pathlib import Path

from jig.base.paths import CONFIG, HANDOFFS, ROADMAP, RULES_DIR, STAGING, TEMPLATES
from jig.base.git import added_lines, git, in_index, main_root, matches, read_raw, show_at
from jig.base.files import read_text
from jig.board.board import Board, config_of, docs_only, trunk_show
from jig.family.family import load_para, meta_checkout, unrenamed, unrenamed_head
from jig.items.items import ITEM_ID, STAGED_CITE, is_spec, item_id_of
from jig.roadmap.plan import (
    ENTRY, Snapshot, item_index, phase_key, planned_by, roadmap_holders, roadmap_records)
from jig.roadmap.states import (
    carried_lines, full_notes, names_item, note_carrying, notes_by_age, read_once)


def entries_roadmap(staged: bool = True) -> str:
    """The roadmap the entries are judged in: the index's own, in a repo that keeps one."""
    raw = in_index(ROADMAP, staged)
    return raw if roadmap_records(raw) else ""


def entries_rules(board: "Board", paths: list[str], guarded: list[str]) -> list[str]:
    """On trunk, the roadmap's entries and the files they name say one thing: a tracked staged
    doc is held, a held one is tracked, a held spec is on trunk, merged or open, no entry sits
    twice in a list nor a staged doc in two, and no committed doc cites a staged path, which leaves when its entry follows its work.
    jig's own rulesets and templates name the staging folder's files by pattern, not a doc's work:
    an update that rewrites their paths adds those lines, and they cite nothing."""
    raw = entries_roadmap()
    out: list[str] = []
    not_docs = board.data.get("not_docs") or []
    for f, n, line in added_lines(board.trunk, True, [x for x in paths if x.endswith(".md")
                                                     and not x.startswith((STAGING + "/", HANDOFFS + "/", RULES_DIR + "/", TEMPLATES + "/"))
                                                     and not matches(x, not_docs)]):
        if m := STAGED_CITE.search(line):
            out.append(f"{f} line {n} cites {m.group(0)}: a staged doc moves to its spec or leaves, so "
                       "nothing committed points at it; name the work, or the spec it became")
    if not raw:
        para = planned_by(main_root(), board.trunk)
        staged = {i: f for i, f in item_index(Snapshot(where="index")).items() if not is_spec(f)} if para else {}
        # A pararepo's staged docs are held in its metarepo's roadmap: judged there when it can be
        # reached, and left alone when it can't, so a commit here never waits on another repo.
        hs = plan_holders(main_root(), board.trunk) if staged else None
        held = {e for es in (hs or {}).values() for e in es}
        unheld = [f for i, f in sorted(staged.items()) if i not in held] if hs is not None else []
        if unheld and (head := unrenamed_head(main_root(), board.data)):
            return out + [f"{head}'s roadmap still lists a scope's entries as `holds`, so {', '.join(unheld)} "
                          f"can't be read as held: commit here after {head} has renamed each `holds` to `entries`"]
        out += [f"{f} is tracked, and {para['metarepo']}'s roadmap doesn't hold it: a staged doc is "
                f"untracked until that roadmap holds its id: `git rm --cached` it" for f in unheld]
        return out
    holders = roadmap_holders(raw)
    owner: dict[str, list[str]] = {}
    for h, es in holders.items():
        for e in es:
            owner.setdefault(e, []).append(h)
    snap = Snapshot(where="index")
    index = item_index(snap)
    staged_ids = {i for i, f in index.items() if not is_spec(f)}
    unheld = [index[i] for i in sorted(staged_ids - set(owner))]
    if unheld and unrenamed(raw):
        out.append(f"{ROADMAP} still lists a scope's entries as `holds`, so {', '.join(unheld)} can't be "
                   "read as held: rename each `holds` to `entries` in this commit")
    else:
        out += [f"{f} is tracked, and no roadmap entry holds it: a staged doc is "
                f"untracked until the roadmap holds it (`jig roadmap hold`), or `git rm --cached` it" for f in unheld]
    ended = ended_items(snap, board)
    # A carried item reads as its carrier does; a forwarded one lives in another repo now: neither
    # is a file here.
    carried, forwarded = carried_items(snap), forwarded_items(snap)
    # An item this commit deletes ends by its message, which the commit-msg hook reads.
    leaving = leaving_held(board)
    # Judged by the config this commit leaves, so the commit that makes a head docs-only may hold its members' items.
    meta = docs_only(config_of(in_index(CONFIG, True)) if CONFIG in paths else board.data)
    for e, hs in sorted(owner.items()):
        # A spec may be held by several scopes, once in each; a staged doc, one nascent piece of
        # work, has one place in the plan.
        twice = sorted({h for h in hs if hs.count(h) > 1})
        if twice:
            out.append(f"{ROADMAP}: {', '.join(twice)} holds {e} twice: an entry has one place in a list")
        elif e in staged_ids and len(hs) > 1:
            out.append(f"{ROADMAP}: {e} is held by {', '.join(hs)}: a staged doc has one place in the plan")
        if e in forwarded:
            continue
        # In a metarepo, an item not known here is another repo's, read on its own trunk.
        if e not in index and e not in ended and e not in carried and e not in leaving \
                and not meta:
            out.append(f"{ROADMAP}: {', '.join(hs)} holds {e}, which no item on {board.trunk} carries, "
                       "and no note or commit ended: commit it, or let it go (`jig roadmap unhold`)")
    return out


def plan_holders(root: Path, trunk: str) -> dict[str, list[str]] | None:
    """Each holder in the roadmap this repo plans from, to the entries it holds: the trunk
    checkout's own, or in a pararepo, which keeps none, the metarepo's trunk. None where that metarepo can't be reached."""
    para = planned_by(main_root(), trunk)
    if para is None:
        raw = read_raw(main_root() / ROADMAP) if (main_root() / ROADMAP).is_file() else ""
        return roadmap_holders(raw) if roadmap_records(raw) else {}
    loc = meta_checkout(root, para)
    if loc is None:
        return None
    return roadmap_holders(trunk_show(loc, ROADMAP) or "")


def unreached_holders(trunk: str, root: Path) -> list[str]:
    """What holds a tracked staged file in a pararepo whose metarepo can't be reached: it tracks
    one only while that roadmap holds it, so tracked is held."""
    return [f"{(load_para(trunk, root) or {}).get('metarepo', 'the metarepo')}'s roadmap"]


def held_in_roadmap(root: Path, path: Path) -> list[str]:
    """The holders of the staged file at PATH in the roadmap this repo plans from; none for a
    file outside the staging folder (a report waiting beside the repos list is never held)."""
    if path.parent.resolve() != (main_root() / STAGING).resolve():
        return []
    i = item_id_of(read_text(path, errors="replace"))
    if not i:
        return []
    trunk = Board.trunk_name(main_root())
    hs = plan_holders(main_root(), trunk)
    if hs is None:
        return unreached_holders(trunk, main_root()) if git("ls-files", "--", f"{STAGING}/{path.name}") else []
    return [h for h, es in hs.items() if i in es]


def drop_entry(data: dict, entry: str) -> list[str]:
    """ENTRY taken off every list in DATA, and every wait on it: its work is cancelled. What it
    let go, said."""
    said = []
    for p in data.get("phases") or []:
        for sc in p.get("scopes") or []:
            if isinstance(sc, dict) and entry in (sc.get("entries") or []):
                sc["entries"] = [x for x in sc["entries"] if x != entry]
                if not sc["entries"]:
                    sc.pop("entries")
                said.append(f"{phase_key(p)}/{sc.get('id')}")
    if "no_phase" in data:
        data["no_phase"] = [r for r in data["no_phase"] if not (isinstance(r, dict) and r.get("entry") == entry)]
    for rec in [p for p in data.get("phases") or [] if isinstance(p, dict)] + \
            [sc for p in data.get("phases") or [] if isinstance(p, dict) for sc in p.get("scopes") or [] if isinstance(sc, dict)]:
        for k in ("after", "needed_by"):
            if isinstance(rec.get(k), list) and any(r == entry or r.endswith(f"/{entry}") for r in rec[k]):
                rec[k] = [r for r in rec[k] if not (r == entry or r.endswith(f"/{entry}"))]
                if not rec[k]:
                    rec.pop(k)
    return said


# The subjects jig writes for an item's end or its leaving, matched whole so a hand-written subject
# that happens to start the same never ends anything: `resolve <file>: <how> (<id>)`, `drop <file>:
# <the owner's words> (<id>)` (the last parenthesis is the id, whatever the words hold), a split's
# or join's `split|join <file> into <ids> (<id>)` body lines (a line from before the file was
# written, `split|join into <ids> (<id>)`, ends its item all the same); a carried resolve, `resolve <file>: carried by <spec> (<id>)`; a forward, `forward
# <file> to <repo> (<id>)`. One a metarepo's trunk holds may lead with `ROADMAP: `
# to lead with what it touches.
END_SUBJECT = re.compile(rf"(?m)^(?:ROADMAP: )?(?:(resolve|drop) [^\s:]+: .*|(split|join) (?:[^\s:()]+ )?into [^()\n]+) \(({ITEM_ID})\)$")
# The file each of those lines names, by the item's id: what an ended item is called.
NAMED_SUBJECT = re.compile(rf"(?m)^(?:ROADMAP: )?(?:(?:resolve|drop) ([^\s:]+): .*|forward (\S+) to \S+"
                           rf"|(?:split|join) ([^\s:()]+) into [^()\n]+) \(({ITEM_ID})\)$")
CARRIED_SUBJECT = re.compile(rf"(?m)^(?:ROADMAP: )?resolve [^\s:]+: carried by (\S+) \(({ITEM_ID})\)$")
FORWARD_SUBJECT = re.compile(rf"(?m)^(?:ROADMAP: )?forward [^\s:]+ to (\S+) \(({ITEM_ID})\)$")


def message_ends(text: str) -> dict[str, str]:
    """Each id commit messages TEXT end, to how: resolve done, drop, split or join cancelled. A
    carried resolve is no end (its carrier's work is), nor is a forward (the item lives on in
    another repo). The first to name an id says."""
    out: dict[str, str] = {}
    for m in END_SUBJECT.finditer(text):
        if m.group(1) == "resolve" and CARRIED_SUBJECT.match(m.group(0)):
            continue
        out.setdefault(m.group(3), "done" if m.group(1) == "resolve" else "cancelled")
    return out


def message_successors(text: str) -> dict[str, list[str]]:
    """Each id commit messages TEXT split or joined, to the ids it became."""
    out: dict[str, list[str]] = {}
    for m in END_SUBJECT.finditer(text):
        if m.group(2):
            out.setdefault(m.group(3), re.findall(ITEM_ID, m.group(0).rpartition(" into ")[2].rpartition(" (")[0]))
    return out


def message_carried(text: str) -> dict[str, str]:
    """Each id commit messages TEXT resolved as carried, to the spec or note that carries it."""
    out: dict[str, str] = {}
    for m in CARRIED_SUBJECT.finditer(text):
        out.setdefault(m.group(2), m.group(1))
    return out


def message_forwards(text: str) -> dict[str, str]:
    """Each id commit messages TEXT forwarded, to the repo it went to."""
    out: dict[str, str] = {}
    for m in FORWARD_SUBJECT.finditer(text):
        out.setdefault(m.group(2), m.group(1))
    return out


def trunk_messages(snap: "Snapshot") -> str:
    """Every message on the first-parent line of SNAP's commit (HEAD for the index or files)."""
    return read_once(_trunk_messages, snap)


def _trunk_messages(snap: "Snapshot") -> str:
    rev = snap.rev if snap.where == "rev" else "HEAD"
    cwd = str(snap.cwd) if snap.cwd else None
    return git("log", "--first-parent", "--format=%B%x00", rev, cwd=cwd) \
        if git("rev-parse", "-q", "--verify", rev, cwd=cwd) else ""


def carried_items(snap: "Snapshot") -> set[str]:
    """Each item SNAP's trunk resolved as carried: read as its carrier is, found by its id
    (`carrier_at`), never by the path the subject named, which a rename or a join leaves behind."""
    return set(message_carried(trunk_messages(snap)))


def carrier_at(snap: "Snapshot", iid: str) -> tuple[str, str]:
    """What carries IID at SNAP, by `carrier_of`'s rule: ("spec", its id) for the spec whose
    `Source:` line names it, else ("note", its path) for the note `note_carrying` finds; ("", "")
    for none."""
    for i, f in sorted(item_index(snap).items(), key=lambda x: x[1]):
        if is_spec(f) and any(names_item(l, iid) for l in carried_lines(snap.show(f) or "")):
            return "spec", i
    note = note_carrying(snap, iid)
    return ("note", note) if note else ("", "")


def forwarded_items(snap: "Snapshot") -> dict[str, str]:
    """Each item SNAP's trunk forwarded to another repo, to that repo: its id keeps this repo's
    prefix, and its state is read there."""
    return message_forwards(trunk_messages(snap))


def known_items(snap: "Snapshot") -> set[str]:
    """Each item SNAP's trunk has, or says what became of."""
    return read_once(_known_items, snap)


def _known_items(snap: "Snapshot") -> set[str]:
    return own_items(snap) | set(forwarded_items(snap))


def own_items(snap: "Snapshot") -> set[str]:
    """Each item whose state SNAP's trunk can say: one it has, ended or carried. One it only
    forwarded is the other repo's."""
    return read_once(_own_items, snap)


def _own_items(snap: "Snapshot") -> set[str]:
    return set(item_index(snap)) | set(ended_items(snap)) | set(carried_items(snap))


def leaving_held(board: "Board") -> dict[str, str]:
    """Each held item this commit deletes from trunk that nothing has ended yet, its id to its
    file: its end is the commit's message, read by the commit-msg hook."""
    if not git("rev-parse", "-q", "--verify", "HEAD"):
        return {}
    before, now = item_index(Snapshot("HEAD")), item_index(Snapshot(where="index"))
    if planned_by(main_root(), board.trunk) is None:
        raw = entries_roadmap()
        held = {e for es in roadmap_holders(raw).values() for e in es} if raw else set()
    else:
        # A pararepo's items are held in its metarepo's roadmap; out of reach, a tracked staged
        # file is held, as only a held one is tracked there.
        hs = plan_holders(main_root(), board.trunk)
        held = {i for i, f in before.items() if f.startswith(STAGING + "/")} if hs is None \
            else {e for es in hs.values() for e in es}
    if not held:
        return {}
    ended = ended_items(Snapshot(where="index"), board)
    return {i: f for i, f in before.items() if i in held and i not in now and i not in ended}


def held_end_problems(board: "Board", message: str) -> list[str]:
    """A commit on trunk deleting a held item names how it ended in its message: resolve, drop,
    split or join, `(<id>)`. `jig staging resolve|drop` and `jig item split|join` write it."""
    if git("branch", "--show-current") != board.trunk:
        return []
    text = "\n".join(l for l in message.splitlines() if not l.startswith("#"))
    named = set(message_ends(text)) | set(message_carried(text)) | set(message_forwards(text))
    return [f"this commit deletes {f}, which the roadmap holds as {i}, and its message doesn't say how "
            f"it ended: `jig staging resolve` or `drop` it, or let it go first (`jig roadmap unhold`)"
            for i, f in sorted(leaving_held(board).items()) if i not in named]


def ended_items(snap: "Snapshot", board: "Board | None" = None) -> dict[str, str]:
    """Each item SNAP's history ended, to how: `done` once a landed note that isn't partial names
    its id (`Id:`), or a trunk commit resolved it into a page, a record or the roadmap;
    `cancelled` once one dropped it, or split or joined it into new items."""
    out: dict[str, str] = {}
    # Trunk's own line: each end is a commit there.
    out.update(message_ends(trunk_messages(snap)))
    for n, again in full_notes(snap):
        # A reopened note may hold a bug spec's id too, which stays done.
        out.update({i: "done" for i in n.items if not (again and i in again.items)})
    return out


def item_names(snap: "Snapshot") -> dict[str, str]:
    """Each item SNAP's trunk knows, its id to its name: its file's stem while the file is here;
    once it has gone, the stem of the `Spec:` path on the newest note carrying its id, else of the
    file its end, carry or forward line names. An id no record names has no entry here."""
    return read_once(_item_names, snap)


def _item_names(snap: "Snapshot") -> dict[str, str]:
    out: dict[str, str] = {}
    # The log is newest first: the first line naming an id names it.
    for m in NAMED_SUBJECT.finditer(trunk_messages(snap)):
        f = m.group(1) or m.group(2) or m.group(3)
        out.setdefault(m.group(4), Path(f).stem)
    for n in (n for n in notes_by_age(snap) if n.spec):
        out.update(dict.fromkeys(n.items, Path(n.spec).stem))
    out.update({i: Path(f).stem for i, f in item_index(snap).items()})
    return out


def name_labels(ids, names: dict[str, str]) -> dict[str, str]:
    """Each of IDS, named for one output by NAMES (an id no record names is its own name): where
    two of them share a name, each is followed by its id, so the two can be told apart."""
    ids = list(dict.fromkeys(ids))
    count: dict[str, int] = {}
    for i in ids:
        count[names.get(i, i)] = count.get(names.get(i, i), 0) + 1
    return {i: names.get(i, i) if count[names.get(i, i)] == 1 or names.get(i, i) == i
            else f"{names[i]} ({i})" for i in ids}


def ref_label(ref: str, labels: dict[str, str]) -> str:
    """A wait REF as a person reads it: a held entry's id, alone or after its scope, by its name."""
    head, _, last = ref.rpartition("/")
    return f"{head + '/' if head else ''}{labels.get(last, last)}" if ENTRY.fullmatch(last) else ref


def scope_entries(trunk: str, scope: str) -> list[str] | None:
    """The entries SCOPE holds on TRUNK, in order; None for no such scope."""
    return roadmap_holders(show_at(trunk, ROADMAP)).get(scope)
