"""The picture of what can start, what waits, and what waits on the owner."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from jig.base.paths import DECISIONS, ROADMAP, SPECS, STAGING
from jig.base.git import die, git, git_common, is_main_worktree, main_root
from jig.base.files import read_text, shell_word, write_text
from jig.board.board import Board
from jig.registry.names import REPO_TOKEN, token_names
from jig.family.family import family_line, family_record
from jig.family.names import addressed_here, with_names
from jig.items.specs import spec_key, spec_name, touches_spans
from jig.items.items import after_names, is_spec, item_id_of
from jig.items.attachments import read_staged, staged_files
from jig.systems.owners import allow_frozen, frozen_reached
from jig.pages.homes import note_rows
from jig.pages.tuneup import tuneup_advisory, tuneup_line
from jig.roadmap.plan import (
    NO_PHASE, Snapshot, ensure_roadmap, entry_path, held_scope, in_progress, item_heads,
    plan_phases, roadmap_text, scopes_holding, unconfirmed, waits_left)
from jig.roadmap.states import (
    Family, carried_lines, family, finished_specs, in_flight_specs, names_item, newest_note,
    newest_notes, roadmap_full, waiting_specs)
from jig.roadmap.held import ref_label
from jig.roadmap.show import entry_names
from jig.decisions.records import log_entries, render_entry
from jig.decisions.touches import entry_touches
from jig.family.ask import unanswered, unreached
from jig.cites.links import links_line, links_report, links_text, reach_of
from jig.staging.staging import built_by, cmd_staging, quiet_resolve, staged_records
from jig.reviews.handoff import close_specs
from jig.reviews.steps import in_flight_line, next_line, next_step
from jig.rig.wave import WAVE_PER_JOB, wave_shared

# The order every list in `jig rig` keeps, so the same state prints the same bytes.
RIG_KINDS = ("spec", "staged", "feedback", "next-step")


def rig_store() -> Path:
    """The skill's open/ready calls, kept in the git dir: local to this clone, never committed."""
    return git_common() / "jig" / "rig.json"


def rig_load_store() -> dict:
    try:
        data = json.loads(read_text(rig_store()))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def rig_key(item: dict, board: "Board", roadmap: str) -> str:
    """A judgment holds while what it was made from is as it was. A staged file and a report are
    judged from their own text: what waits on or carries them is computed on every run. The
    roadmap's next step and a No phase entry are weighed against the ROADMAP and the file they
    name, the next step against the open jobs too."""
    made = [item["content"]]
    if item["kind"] == "next-step":
        f = entry_path(item["entry"]) if item.get("entry") else ""
        made += [roadmap, read_text(main_root() / f, errors="replace") if f else ""]
        if not item.get("placement"):
            made.append(json.dumps({n: j.get("spec", "") for n, j in board.open_jobs().items()}, sort_keys=True))
    return hashlib.sha256("\0".join(made).encode()).hexdigest()[:16]


def built_after(text: str) -> list[str]:
    """The names a spec says it builds after, by its `Build after` lines, each as its spec_name."""
    out = []
    for m in re.finditer(r"^[ \t]*(?:[-*][ \t]*)?Build after (.+)$", text, re.M):
        out += [spec_name(n) for n in re.findall(r"`([^`\n]+)`", m.group(1))]
    return out


def rig_items(root: Path, board: "Board") -> list[dict]:
    """Every waiting spec, every staged file and the roadmap's next step, unjudged, in kind
    then path order. A staged file's open or ready is the skill's call, read back from the store."""
    items = []
    at, listed = rig_order(board)
    holding = scopes_holding(board)
    specs = waiting_specs(root, board)
    for path, text in specs.items():
        iid = item_id_of(text)
        items.append({"kind": "spec", "id": spec_name(path), "path": path, "content": text,
                      "touches": touches_spans(text), "after": built_after(text), "item": iid,
                      "scopes": holding.get(iid, [])})
        if iid in listed:
            # A spec No phase holds is asked once, as its placement: start it now, or place it.
            # It stays an item, so what builds after it still sees it.
            items[-1]["placement"] = iid
    # A staged file a spec in flight names, by its id as `resolve` finds it, is that
    # spec's work: it waits on it, or on the job building it, and is never offered again. In
    # flight is a waiting spec, an open job's, or one whose newest note is partial. Only what
    # the tree holds now counts: nothing is read from history.
    snap = Snapshot(board.trunk)
    notes = newest_notes(snap)
    carriers = [(f"spec {path}", text) for path, text in specs.items()]
    carriers += [(f"spec {f.relative_to(root).as_posix()}", text)
                 for f in sorted((root / SPECS).glob("*.md"))
                 if f.relative_to(root).as_posix() not in specs
                 and (n := newest_note(notes, f.name, text := read_text(f, errors="replace"))) and n.partial]
    for name, job in sorted(board.open_jobs().items()):
        spec = job.get("spec", "")
        f = root / spec_key(root, spec) if spec.endswith(".md") else None
        carriers.append((f"job {name}", read_text(f, errors="replace") if f and f.is_file() else spec))
    # Feedback is `/jig:fix`'s in the jig repo, so rig starts that there; elsewhere it is staged.
    jig_here = addressed_here("jig", root)
    phases = plan_phases(main_root())
    finished = finished_specs(snap, board)
    for f in staged_files(main_root()):
        head, body, _ = read_staged(f)
        iid = head.get("id", "")
        by = sorted(w for w, text in carriers if any(names_item(l, iid) for l in carried_lines(text)))
        # Built: a finished spec still in the tree names it, and `resolve` would land it writing
        # nothing. `jig rig --close` resolves it.
        carrier = "" if by else built_by(root, board, iid, finished)
        built = carrier if quiet_resolve(root, f, carrier) else ""
        kind = "feedback" if not by and not built and jig_here and head.get("kind") == "feedback" else "staged"
        item = {"kind": kind, "id": f.name, "path": f"{STAGING}/{f.name}",
                "content": read_text(f, errors="replace"), "header": head,
                "touches": decisions_touches(body) if head.get("kind") == "decisions" else touches_spans(body),
                "after": [] if kind == "feedback" else [spec_name(n) for n in after_names(head, phases)],
                "scopes": holding.get(iid, []), "item": iid}
        placed = not by and not built and not carrier and iid in listed
        if placed and kind != "feedback":
            # A No phase doc is one question, its placement's: start it now, or place it.
            continue
        if placed:
            # A report No phase holds is still feedback, `/jig:fix`'s: its one question is
            # whether to fix it now or place it on the roadmap.
            item["placement"] = iid
        if by:
            item["covered"] = by
        elif built:
            item["built"] = built
        elif carrier:
            # A merged job carried it, but resolve would write it (a decisions file): the
            # hubnode's step, naming what carried it. It takes no judgment and opens nothing.
            item["noted"] = carrier
        items.append(item)
    items += rig_next_step(board, [s for i in items for s in i["scopes"]])
    for i in items:
        e = i.get("item", "")
        # Rig's order, the owner's: what's ready in a scope first, the walk's step leading;
        # then the staged docs, held in their scopes' order, then loose; No phase last.
        i["order"] = ((0, 0) if i["kind"] == "next-step" else (4, 0) if e in listed else
                      (1 if i["kind"] == "spec" else 2, at[e]) if e in at else
                      (1 if i["kind"] == "spec" else 3, len(at)))
    fixing = {i["placement"] for i in items if i.get("placement") and i["kind"] == "feedback"}
    items += [dict(x, order=(5, n)) for n, x in enumerate(placements(board, listed, fixing))]
    return items


def rig_order(board: "Board") -> tuple[dict[str, int], dict[str, dict]]:
    """Each entry a scope holds, by its place in the walk's file order (phases, their scopes,
    each scope's entries), and the No phase entries rig asks to place, by entry."""
    full = roadmap_full(Snapshot(board.trunk), family(main_root(), board.trunk))
    if not full:
        return {}, {}
    phases, items = full
    at: dict[str, int] = {}
    for p in phases:
        for sc in p["scopes"]:
            for h in sc.get("entries") or []:
                at.setdefault(h["entry"], len(at))
    return at, {i["entry"]: i for i in items}


def place_step(fam: "Family", entry: str) -> str:
    """How ENTRY goes on the roadmap to start later: held where the roadmap is this repo's, asked
    for in a pararepo, whose metarepo keeps it."""
    if fam.reads_meta:
        return (f"stage a `kind: roadmap` file in {fam.meta_name} (`/jig:stage`) asking it to hold {entry} in the "
                "scope it plainly fits")
    return f"`jig roadmap hold <phase>/<scope> {shell_word(entry)}`, the scope it plainly fits"


def placements(board: "Board", listed: dict[str, dict], fixing: set[str] = frozenset()) -> list[dict]:
    """One question per No phase entry waiting, this repo's (a report FIXING holds is a feedback
    item's): start it now, or place it on the roadmap to start later, in the scope it plainly
    fits (place_step), on the owner's yes. Never both."""
    fam = family(main_root(), board.trunk)
    called = entry_names([], list(listed.values()))
    out = []
    for e, i in listed.items():
        if i["state"] not in ("staged", "specced") or e in fixing or not fam.ours(i.get("product", "")):
            continue
        f = entry_path(e)
        start = (f"open it as a job (`jig open <job> --spec {shell_word(f)}`)" if i["state"] == "specced"
                 else f"make it a spec (`jig staging resolve {shell_word(Path(f).name or e)}`)")
        out.append({**({"blocked": i["waits"]} if i["waits"] else {}),
                    "kind": "next-step", "id": i["id"], "name": ref_label(i["id"], called), "path": f"{ROADMAP}#{i['id']}",
                    "content": f"{NO_PHASE}\0{i['id']}\0place\0{e}", "from": NO_PHASE,
                    "what": f"start it now: {start}; or place it on the roadmap to start later: {place_step(fam, e)}",
                    "start": start, "touches": [], "after": [], "scopes": [], "entry": e,
                    "placement": True})
    return out


def decisions_touches(body: str) -> list[str]:
    """A staged decisions file's Touches: its records' `Touches` pointers, and the folder they land
    in, so it meets the spec written from it and its batch by the same rule. A pointer into
    another repo is no job's here, and `Touches: none` names nothing. Each record is read as the
    log reads it, rendered as an entry; an entry already in the log's shape is read as it is."""
    blocks = [render_entry(f"{DECISIONS}/new-staged.md", r, [], "D-?staged") for _, r in staged_records(body)]
    out: list[str] = []
    for block in blocks + [e["block"] for e in log_entries(body)]:
        out += [t for t in entry_touches(block) or [] if ":" not in t.partition(" § ")[0]]
    return list(dict.fromkeys(out + [f"{DECISIONS}/"]))


def rig_next_step(board: "Board", taken: list[str]) -> list[dict]:
    """One step ahead on trunk's roadmap: roadmap_step's scope or entry, with the blocked
    scopes it lists."""
    snap = Snapshot(board.trunk)
    fam = family(main_root(), board.trunk)
    full = roadmap_full(snap, fam)
    if not full:
        return []
    phases, items = full
    # No phase's entries are no step of the walk: rig lists each after the phases' work, one
    # question each. A scope's wait on one is walked as any wait that names no phase or scope.
    walked, blocked = roadmap_step(phases, taken, items, fam.ours)
    return blocked + ([walked] if walked else [])


def entry_need(entry: str, name: str = "") -> str:
    """The step a waiting entry needs, as rig offers it: a staged doc resolved into its spec (a
    report in the jig repo fixed first), a spec opened as a job. NAME is what the owner reads it
    by; the command keeps the file it needs."""
    f = entry_path(entry)
    name = name or entry
    if is_spec(f):
        return f"open {name} as a job (`jig open <job> --spec {shell_word(f)}`)"
    staged = main_root() / f if f else None
    head = read_staged(staged)[0] if staged and staged.is_file() else {}
    if head.get("kind") == "feedback" and addressed_here("jig", main_root()):
        return f"fix {name} (`/jig:fix`), then resolve it"
    return f"resolve {name} into its spec (`jig staging resolve {shell_word(Path(f).name or entry)}`)"


def roadmap_step(phases: list[dict], taken: list[str], items: list[dict] = (),
                 ours=lambda product: True) -> tuple[dict | None, list[dict]]:
    """The roadmap's next step and the blocked scopes rig lists, from one rule: walk out from
    the front (each phase not done, in file order, up to and including the current one),
    nearest first and in file order within a round, and offer the first scope that can start.
    A phase reaches its waits, then its scopes not done; a blocked or taken scope stands for
    what it waits on, so the work that unblocks it is offered as soon as it isn't blocked (R1).
    TAKEN is the scopes rig's own items take: a scope with no entries starts only open and in
    none of them; a scope holding entries offers its first waiting spec. No phase's ITEMS are
    no step: a wait on one names no phase or scope, so the walk goes no further; a wait on an
    entry a scope holds walks to that scope. In a family the front is each product's that
    OURS says this repo builds, and only its scopes are offered: another repo's free scope is
    that repo's step, and its waits are walked as a taken scope's are."""
    lp = {"name": NO_PHASE}

    def item(p: dict, s: dict, who: str = "", entry: str = "") -> dict:
        return {"kind": "next-step", "id": s["id"], "path": f"{ROADMAP}#{s['id']}",
                "content": f"{p['name']}\0{s['id']}\0{s['what']}\0{entry}",
                "what": entry_need(entry, next((h["name"] for h in s.get("entries") or [] if h["entry"] == entry), ""))
                if entry else s["what"],
                "from": (NO_PHASE if p is lp else f"phase {p['name']}") + (f"; {who} waits on it" if who else ""),
                "touches": [], "after": [], "scopes": [],
                **({"entry": entry} if entry else {})}
    front = []
    for product in dict.fromkeys(p.get("product", "") for p in phases):
        if not ours(product):
            continue
        mine = [p for p in phases if p.get("product", "") == product]
        current = next((n for n, p in enumerate(mine) if p["state"] == "current"), len(mine) - 1)
        front += [p for p in mine[:current + 1] if p["state"] != "done"]
    front.sort(key=lambda p: phases.index(p))
    of = {s["id"]: (p, s) for p in phases for s in p["scopes"]}
    of.update({s["id"]: (lp, s) for s in items})
    named = {p["name"]: p for p in phases}
    # Each open blocked scope of the front that no rig item takes: blocked work in the picture.
    blocked = [dict(item(p, s), blocked=s["waits"]) for p in front for s in p["scopes"]
               if s["state"] == "open" and s["waits"] and s["id"] not in taken]
    # Where each ref sits in the file, so each round is walked in file order.
    pos = {p["name"]: (n, -1) for n, p in enumerate(phases)}
    pos.update({s["id"]: (n, k) for n, p in enumerate(phases) for k, s in enumerate(p["scopes"])})
    pos.update({s["id"]: (len(phases), k) for k, s in enumerate(items)})
    # (ref, who): WHO is the front scope or phase whose wait the path started from, "" for the
    # front's own scopes, so a step reached past them says who waits on it.
    rnd = [(p["name"], "") for p in front]
    seen: set[str] = set()
    while rnd:
        reached: dict[str, str] = {}
        for ref, who in rnd:
            # A wait on an entry a scope holds walks to that scope, whose order holds the entry.
            ref = held_scope(ref) or ref
            if ref in seen:
                continue
            seen.add(ref)
            if ref in named:
                p = named[ref]
                nxt = [(r, who or p["name"]) for r in p["waits"]]
                nxt += [(s["id"], who) for s in p["scopes"] if s["state"] != "done"]
            elif ref in of:
                p, s = of[ref]
                if s["state"] == "done":
                    continue
                # A scope holding entries offers its first waiting spec, in its order: what's
                # ready gets going. Its staged docs are rig's staged files, lined up after.
                first = next((h["entry"] for h in s.get("entries") or []
                              if h["state"] == "specced" and not h.get("waits")), "")
                if s.get("entries") and p is not lp:
                    if first and not s["waits"] and ours(s.get("product", "")):
                        return item(p, s, who, first), blocked
                elif s["state"] == "open" and not s["waits"] and s["id"] not in taken \
                        and ours(s.get("product", "")):
                    return item(p, s, who), blocked
                nxt = [(r, who or s["id"]) for r in s["waits"] + [
                    r for h in s.get("entries") or [] for r in h.get("waits", [])]]
            else:
                continue
            for r, w in nxt:
                if r not in seen:
                    reached.setdefault(r, w)
        rnd = sorted(reached.items(), key=lambda x: pos.get(x[0], (len(phases), 0)))
    return None, blocked


def rig_state(root: Path, board: "Board") -> dict:
    """The picture as data: each item with its judgment, what it waits on and its proposed group,
    then the open jobs with `jig next`'s step for each. A group is items joined by dependency:
    an item that builds after another opens after it."""
    items = rig_items(root, board)
    store = rig_load_store()
    fam = family(main_root(), board.trunk)
    roadmap = (fam.text if fam.reads_meta else roadmap_text(Snapshot(board.trunk))) or ""
    for i in items:
        i["frozen"] = frozen_reached(board, [t.partition(" § ")[0] for t in i["touches"]], allow_frozen(i["content"]))
        i["key"] = rig_key(i, board, roadmap)
        del i["content"]
        held = store.get(i["path"])
        i["judged"] = held["judgment"] if isinstance(held, dict) and held.get("key") == i["key"] else None
        call = (i["judged"] or {}).get("call")
        i["state"] = ("placed" if i["kind"] == "spec" and i.get("placement")
                      else "ready" if i["kind"] == "spec" else "taken" if "covered" in i
                      else "blocked" if "blocked" in i
                      else "built" if "built" in i else "noted" if "noted" in i
                      else "open" if i["kind"] == "next-step"
                      else (call if call in ("fixing", "concluded") else "open" if i.get("placement") else "new")
                      if i["kind"] == "feedback"
                      else call if call in ("ready", "open") else "unjudged")
        # What carried it decides it: a judgment stored before it was carried never replays.
        if i["state"] in ("taken", "built", "noted", "blocked"):
            i["judged"] = None
    by_name = {}
    for i in items:
        if i["kind"] != "next-step":
            by_name.setdefault(i["id"], i)
            by_name.setdefault(spec_name(i["id"]), i)
    # A spec or staged file taking a blocked scope waits on that scope's refs, as `Build after`
    # waits: starting it would be starting blocked work.
    phases, listed = roadmap_full(Snapshot(board.trunk), family(root, board.trunk)) or ([], [])
    # Waits stay refs, ids and all, for --json; rig_text names each entry by `names`.
    names = entry_names(phases, listed)
    blocked_by = {s["id"]: s["waits"] for s in [x for p in phases for x in p["scopes"]] + listed
                  if s["state"] != "done" and s["waits"]}
    # An item's own `after:` holds it too, as `jig open` reads it.
    snap, fam = Snapshot(board.trunk), family(root, board.trunk)
    left, heads = waits_left(snap, fam, phases, listed), item_heads(snap)
    own = {i["path"]: left(heads.get(i["item"], ("", {}))[1] if i["kind"] == "spec" else i.get("header", {}), heads)
           for i in items if i["kind"] != "next-step"}
    # A spec that opened as a job under another name is still the one an item builds after.
    job_of = {n: n for n in board.jobs}
    for n, j in sorted(board.jobs.items()):
        if j.get("spec"):
            job_of.setdefault(spec_name(j["spec"]), n)
    # An `after:` naming an item is a wait on that spec, staged file or job, as `Build after` is, so
    # a wave takes both in; one naming a scope or a phase stays its ref, which no wave holds.
    # An item with no id yet is keyed by its file's name, as the wait on it is.
    by_item = {i.get("item") or Path(i["path"]).name: i["path"] for i in reversed(items) if i["kind"] != "next-step"}
    job_item = {iid: n for n, j in sorted(board.open_jobs().items())
                for iid, (f, _) in heads.items() if j.get("spec") and f == spec_key(root, j["spec"])}
    for i in items:
        mine = own.get(i["path"], {})
        i["deps"] = sorted({by_name[n]["path"] for n in i["after"] if n in by_name and by_name[n] is not i}
                           | {by_item[k] for k in mine if k in by_item and by_item[k] != i["path"]})
        i["waits_on"] = sorted({f"job {job_of[n]}" for n in i["after"] if n in job_of and n not in by_name}
                               | set(i.pop("covered", [])) | set(i.pop("blocked", []))
                               | {r for sc in i["scopes"] for r in blocked_by.get(sc, [])}
                               | {f"job {job_item[k]}" if k in job_item else w for k, w in mine.items() if k not in by_item})
    # A dependency cycle never opens on its own: it waits on the owner to break it.
    deps = {i["path"]: i["deps"] for i in items}
    cycles: set[tuple[str, ...]] = set()
    for i in items:
        seen = reach_of(i["path"], deps)
        if i["path"] in seen:
            ring = sorted(x for x in seen if x != i["path"] and i["path"] in reach_of(x, deps))
            i["waits_on"].append(f"a dependency cycle with {', '.join(ring)}")
            cycles.add(tuple(sorted(ring + [i["path"]])))
    # What waits, directly or through an item that isn't ready or itself waits.
    changed = True
    while changed:
        changed = False
        for i in items:
            if i["state"] != "ready":
                continue
            for d in i["deps"]:
                dep = next(x for x in items if x["path"] == d)
                if (dep["state"] != "ready" or dep["waits_on"]) and f"{dep['kind']} {d}" not in i["waits_on"]:
                    i["waits_on"].append(f"{dep['kind']} {d}")
                    changed = True
    for i in items:
        i["waits_on"].sort()
    start = [i for i in items if i["state"] == "ready" and not i["waits_on"]]
    parent = {i["path"]: i["path"] for i in start}

    def find(x: str) -> str:
        while parent[x] != x:
            x = parent[x]
        return x
    for n, a in enumerate(start):
        for b in start[n + 1:]:
            if b["path"] in a["deps"] or a["path"] in b["deps"]:
                parent[find(b["path"])] = find(a["path"])
    rank = {k: n for n, k in enumerate(RIG_KINDS)}
    sort_key = lambda i: (i.get("order", (9, 0)), rank[i["kind"]], i["path"])
    groups: dict[str, list[dict]] = {}
    for i in sorted(start, key=sort_key):
        groups.setdefault(find(i["path"]), []).append(i)
    ordered = []
    for members in groups.values():
        left, out = list(members), []
        while left:
            free = [i for i in left if not any(d in {x["path"] for x in left} for d in i["deps"])] or left
            pick = min(free, key=sort_key)
            out.append(pick)
            left.remove(pick)
        ordered.append(out)
    for g, members in enumerate(ordered, 1):
        inside = {i["path"] for i in members}
        for i in members:
            i["group"] = g
            i["opens"] = "after" if any(d in inside for d in i["deps"]) else "now"
    for i in items:
        i.setdefault("group", None)
        i.setdefault("opens", None)
    jobs = []
    for name in sorted(board.open_jobs()):
        step, who, session, why = next_step(root, board, name)
        jobs.append({"name": name, "step": step, "who": who, "session": session, "why": why})
    # Every block that asks the owner something counts once: a ring is one question, not one per member.
    asks = [i for i in items if i["state"] in ("open", "unjudged", "concluded", "noted")]
    # A note the owner left waits on them until they delete it (rules-docs.md, Homes).
    notes = note_rows(root)
    out_groups = [{"paths": [i["path"] for i in g]} for g in ordered]
    return {"items": sorted(items, key=sort_key), "names": names,
            "cycles": [list(c) for c in sorted(cycles)], "groups": out_groups,
            "notes": notes,
            "waiting_on_you": len(asks) + len(cycles) + len(notes) + len(unconfirmed_waits(root, board)), "can_start": sum(i["opens"] == "now" for i in start),
            "feedback": sum(i["kind"] == "feedback" for i in items), "jobs": jobs,
            "waves": rig_waves(sorted(items, key=sort_key)),
            "unreachable": family(root, board.trunk).unreachable,
            "unconfirmed": unconfirmed_waits(root, board),
            # A report, not a question: counted in neither number.
            "family_line": family_line(rec := family_record(root)),
            "headless": rec.headless,
            # Closing needs no answer, so finished specs count in neither number.
            "finished": finished_specs(Snapshot(board.trunk), board),
            "in_flight": in_flight_specs(Snapshot(board.trunk), board)}


def rig_waves(items: list[dict]) -> list[dict]:
    """Each roadmap scope's specs that can start on one yes, as one wave when there are two or
    more, with the sessions it starts. `reading` names those that wait only on others in the wave
    or on open jobs: their workers start by reading, so no later merge waits on the owner to start
    one. A wave holds at least one spec that can start now, or a started wave would be offered
    again. A spec belongs to the first scope holding it, so no wave spans two scopes, the limit
    the owner set. A spec no scope holds is in none."""
    by_scope: dict[str, list[dict]] = {}
    for i in items:
        if i["kind"] == "spec" and i["state"] == "ready" and i["scopes"]:
            by_scope.setdefault(i["scopes"][0], []).append(i)
    out = []
    for scope, held in by_scope.items():
        while True:
            inside = {i["path"] for i in held}
            clear = [i for i in held if inside.issuperset(i["deps"])
                     and all(w.startswith("job ") or w.removeprefix("spec ") in inside for w in i["waits_on"])]
            if len(clear) == len(held):
                break
            held = clear
        now = [i["path"] for i in held if i["opens"] == "now"]
        # In build order: the shared files' merge order is read from it, and the roadmap's order
        # may list a spec before the one it builds after.
        left, reading = [i for i in held if i["opens"] != "now"], []
        while left:
            pick = next(i for i in left if not any(d == x["path"] for d in i["deps"] for x in left))
            left.remove(pick)
            reading.append(pick["path"])
        if not now or len(held) < 2:
            continue
        sessions = {k: v * len(held) for k, v in WAVE_PER_JOB.items()} | wave_shared()
        out.append({"scope": scope, "specs": now + reading, "reading": reading,
                    "sessions": dict(sessions, total=sum(sessions.values()))})
    return out


def wave_line(w: dict) -> str:
    s = w["sessions"]
    return (f"wave: {w['scope']}: {len(w['specs'])} jobs, {s['total']} sessions ("
            + ", ".join(f"{v} {k}" for k, v in s.items() if k != "total") + ")"
            + (f"; reading first: {', '.join(spec_name(p) for p in w['reading'])}" if w["reading"] else ""))


def unconfirmed_waits(root: Path, board: "Board") -> list[list[str]]:
    """In a metarepo, the cross-product waits no section confirms, which wait on the owner."""
    fam = family(root, board.trunk)
    return [[w, r] for w, r in unconfirmed(fam.text, fam.owners)] if fam.kind == "meta" else []


def rig_text(state: dict) -> str:
    items = state["items"]
    n, m = state["waiting_on_you"], state["can_start"]
    out = [line for line in (links_line(state["links"]), state.get("family_line"),
                             tuneup_line(state["tuneup_advisory"])) if line]
    out.append(f"{n} thing{'s' if n != 1 else ''} waiting on your answers; {m} can start now.")
    away = [] if state.get("headless") else state.get("unreachable", [])
    if gone := [n for n in away if not unanswered(n)]:
        out.append(f"Not read: {', '.join(gone)} can't be reached here (`jig repos`): "
                   "the roadmap steps its trunk holds or takes aren't shown.")
    out += [f"Not read: {unreached(n)}: its items read not reached." for n in away if n not in gone]
    out.append("\nCan start now:")
    for g, group in enumerate(state["groups"], 1):
        paths = group["paths"]
        out.append(f"  group {g}:")
        for p in paths:
            i = next(x for x in items if x["path"] == p)
            after = [d for d in i["deps"] if d in paths]
            out.append(f"    {i['kind']:<7} {p}" + (f"  (after {', '.join(after)})" if after else ""))
    if not state["groups"]:
        out.append("  nothing")
    for w in state.get("waves", []):
        out += [f"  {wave_line(w)}", f"    plan it: jig wave plan {shell_word(w['scope'])}"]
    if reach := [i for i in items if i["frozen"]]:
        out.append("\nReaches a frozen system, whose code changes only on your waiver (R9):")
        out += [f"  {i['kind']:<7} {i['path']}  {', '.join(i['frozen'])}" for i in reach]
    out.append("\nWaiting on:")
    waits = [i for i in items if i["waits_on"]]
    out += [(f"  next    {i.get('name') or i['id']}" if i["kind"] == "next-step" else f"  {i['kind']:<7} {i['path']}")
            + f"  waits on {', '.join(ref_label(r, state.get('names') or {}) for r in i['waits_on'])}"
            for i in waits] or ["  nothing"]
    out.append("\nWaiting on you:")
    asks = [i for i in items if i["state"] in ("open", "unjudged", "concluded", "noted")]
    for i in asks:
        if i["state"] == "noted":
            out.append(f"  staged  {i['path']}  noted: {i['noted']} carried it; the hubnode's step (/jig:hubnode, Merging)")
        elif i["state"] == "concluded":
            out.append(f"  feedback {i['path']}  /jig:fix concluded: {(i['judged'] or {}).get('about', '')}")
        elif i["kind"] == "next-step":
            out.append(f"  next    {i.get('name') or i['id']} ({i['from']}): {i['what']}")
        elif i.get("placement"):
            out.append(f"  {i['kind']} {i['path']}  {NO_PHASE}: fix it now (`/jig:fix`); or place it on the roadmap "
                       f"to start later: {place_step(family(main_root(), Board.trunk_name(main_root())), i['placement'])}")
        else:
            out.append(f"  {i['kind']:<7} {i['path']}  {'not judged yet' if i['state'] == 'unjudged' else 'open'}")
    out += [f"  note    {n['path']}  waits on {n['waits_on']}: {n['title']}" for n in state.get("notes", [])]
    out += [f"  cycle   {', '.join(c)}: which goes first" for c in state["cycles"]]
    out += [f"  unconfirmed {w} waits on {r}, whose section doesn't say (needed by {w}): rule on it"
            for w, r in state.get("unconfirmed", [])]
    if not asks and not state["cycles"] and not state.get("unconfirmed") and not state.get("notes"):
        out.append("  nothing")
    out.append("\nRunning:")
    out += [f"  {next_line(j['name'], j['step'], j['who'], j['session'], j['why'])}"
            for j in state["jobs"]] or ["  no open jobs"]
    out += [f"  {in_flight_line(*x)}" for x in state["in_flight"]]
    for i in items:
        if i["kind"] == "feedback" and i["state"] in ("new", "fixing"):
            j = i["judged"] or {}
            out.append(f"  feedback {i['path']}: " + (f"/jig:fix, {j.get('about', '')}, {j.get('context', '')}"
                                                    if i["state"] == "fixing" else "/jig:fix not started"))
    out.append("\nFinished:")
    out += [f"  {f['spec']}" + (f"  done by {f['note']}" if f["note"]
                                else "  its job has merged") for f in state["finished"]]
    out += [f"  staged  {i['path']}  built: {i['built']} carries it; "
            + (f"waits on {', '.join(i['deps'])} before `jig rig --close` resolves it" if i["deps"]
               else "`jig rig --close` resolves it")
            for i in items if i["state"] == "built"]
    if not state["finished"] and not any(i["state"] == "built" for i in items):
        out.append("  nothing to close")
    return "\n".join(out)


def rig_close(root: Path, board: "Board") -> int:
    """Close what merges left: every finished spec, in one commit on trunk. A merge closes its
    own job's; this catches a conflicted merge's and those from before merges closed any."""
    trunk = board.trunk
    if git("branch", "--show-current") != trunk or not is_main_worktree(root):
        die(f"close finished specs in the {trunk} checkout: specs leave {trunk} there")
    if git("status", "--porcelain", "--untracked-files=no"):
        die("commit or stash first: the close commit carries the closed specs, nothing else")
    if busy := in_progress(root):
        die(f"{busy} is in progress here: finish it first, so the close commit carries the closed specs, nothing else")
    os.chdir(root)
    snap = Snapshot(where="index")
    lines = close_specs(finished_specs(Snapshot(trunk), board), snap)
    closed = [spec_name(l.split(" ", 1)[1]) for l in lines if l.startswith("closed ")]
    for l in lines:
        print(l)
    if not closed:
        print("nothing to close")
        return close_resolves(root)
    if subprocess.run(["git", "commit", "-q", "-m", f"close finished specs: {', '.join(closed)}"]).returncode:
        print("the close isn't committed: fix what the hook refused, then `git commit`", file=sys.stderr)
        return 1
    print(f"committed the close of {len(closed)} spec{'s' if len(closed) != 1 else ''}")
    return close_resolves(root)


def close_resolves(root: Path) -> int:
    """After the close: `resolve` each staged file `jig rig` marks built, where it lands writing
    nothing. Staging's one exit, so a file nothing built stays, and a file resolve refuses stays,
    named, while the rest are tried."""
    board = Board.load(root)
    for i in rig_items(root, board):
        if not i.get("built"):
            continue
        try:
            cmd_staging(root, argparse.Namespace(action="resolve", file=i["id"]))
        except SystemExit:
            print(f"left {i['id']} staged: resolve refused it (above)")
    return 0


def cmd_rig(root: Path, args) -> int:
    """The repo's picture: what can start, what waits on what, what waits on the owner, and the
    running jobs. It never edits the roadmap, only writes its empty structure where trunk has
    none (ensure_roadmap); its one file is the store, and it writes staging only to drop what
    `--close` closes."""
    board = Board.load(root)
    ensure_roadmap(root, board.trunk, write=not args.json)
    if args.close:
        return rig_close(root, board)
    if args.fresh:
        rig_store().unlink(missing_ok=True)
    if args.store_get or args.store_put:
        path = args.store_get or args.store_put
        item = next((i for i in rig_state(root, board)["items"] if i["path"] == path), None)
        if not item:
            die(f"{path} is no item of `jig rig`: name it by the path `jig rig --json` prints")
        if args.store_get:
            if item["judged"] is None:
                return 1
            print(json.dumps(item["judged"], indent=2, sort_keys=True))
            return 0
        try:
            judgment = json.loads(sys.stdin.read())
        except ValueError as e:
            die(f"--store-put reads a JSON object on stdin: {e}", 2)
        # A staged file's call is what places it: one stored without it would replay as unjudged.
        call = judgment.get("call", "ready" if item["kind"] not in ("staged", "feedback") else None) \
            if isinstance(judgment, dict) else None
        if item["state"] in ("taken", "built", "noted", "blocked"):
            die(f"{path} is {item['state']}: what carried it decides it, so it takes no judgment", 2)
        if item["kind"] == "feedback" and call not in ("fixing", "concluded"):
            die('--store-put on a feedback report reads a JSON object whose "call" is "fixing" (/jig:fix '
                'is working on it) or "concluded" (it ended with the report still staged)', 2)
        if item["kind"] != "feedback" and call not in ("ready", "open"):
            die(f'--store-put reads a JSON object whose "call" is "ready" or "open"'
                f'{" (a staged file needs one)" if item["kind"] == "staged" else ""}', 2)
        store = rig_load_store()
        store[path] = {"key": item["key"], "judgment": judgment}
        rig_store().parent.mkdir(parents=True, exist_ok=True)
        write_text(rig_store(), json.dumps(store, indent=2, sort_keys=True) + "\n")
        print(f"stored the judgment of {path}")
        return 0
    state = rig_state(root, board)
    # What ties this repo to others (rules-roadmap.md, Links): reported, never refused here.
    state["links"] = links_report(root, board)
    state["tuneup_advisory"] = tuneup_advisory(root, board)
    if args.json:
        state.update(args.envelope(state))
    # A token is read here with its repo beside it: this machine's reader only, never written. The
    # JSON keeps its values as they are, and names the tokens apart.
    names = token_names()
    seen = {t: names[t] for t in sorted(set(REPO_TOKEN.findall(json.dumps(state)))) if t in names} if args.json else {}
    if seen:
        state = {**state, "token_names": seen}
    print(json.dumps(state, indent=2, sort_keys=True) if args.json else with_names(rig_text(state)))
    if not args.json and (text := links_text(state["links"])):
        print("\n" + with_names(text))
    return 0
