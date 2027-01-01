"""Printing the roadmap, whole or filtered, and its chart."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from jig.base.paths import ROADMAP, RULES_DIR
from jig.base.git import die, main_root
from jig.board.board import Board
from jig.registry.names import name_in
from jig.registry.registry import repo_matches
from jig.family.family import load_meta
from jig.family.names import this_repo_names
from jig.family.ask import unanswered, unreached
from jig.items.items import after_repos
from jig.roadmap.plan import (
    NO_PHASE, PHASE_TYPES, Snapshot, ensure_roadmap, held_scope, item_heads, leftover_roadmap, phase_key,
    records_in, repo_item_state, roadmap_file_problems, roadmap_problems, roadmap_raw, roadmap_records, unconfirmed)
from jig.roadmap.states import family, read_once, repo_states, roadmap_full
from jig.roadmap.held import item_names, name_labels, own_items, ref_label
from jig.roadmap.edit import roadmap_draft, roadmap_edit, roadmap_hold

# `jig roadmap show`: one width per entry, so a column is a step in the order and nothing else.
SHOW_CELL = 24
SHOW_WIDTH = 100


def show_columns(phases: list[dict], items: list[dict]) -> dict[str, int]:
    """Each scope's and item's column: one past the furthest column of anything it waits on, a
    phase standing for all its scopes. Waits on what the chart doesn't hold count nothing."""
    entries = {s["id"]: s for p in phases for s in p["scopes"]} | {i["id"]: i for i in items}
    phase_of = {s["id"]: p for p in phases for s in p["scopes"]}
    by_phase = {p["name"]: [s["id"] for s in p["scopes"]] for p in phases}
    col: dict[str, int] = {}

    def waits(sid: str) -> list[str]:
        own = entries[sid].get("after") or []
        p = phase_of.get(sid)
        return list(own) + list(p["after"] if p else [])

    def place(sid: str, seen: frozenset = frozenset()) -> int:
        if sid in col:
            return col[sid]
        if sid in seen:                       # a ring: the hook refuses it, the chart still draws
            return 0
        deps = []
        for r in waits(sid):
            r = held_scope(r) or r   # a wait on an entry a scope holds is drawn past that scope
            for d in (by_phase.get(r) or ([r] if r in entries else [])):
                deps.append(place(d, seen | {sid}))
        col[sid] = 1 + max(deps) if deps else 0
        return col[sid]
    for sid in entries:
        place(sid)
    return col


def shown_state(x: dict) -> str:
    """A scope's or an entry's state as the chart says it: blocked while it hasn't started and waits."""
    return "blocked" if x.get("waits") and x["state"] in ("open", "staged", "specced") else x["state"]


def show_cell(s: dict) -> str:
    # A No phase entry is an item, named as entry_cell names one.
    h = (s.get("entries") or [{}])[0] if "entry" in s else {}
    name = h.get("label") or h.get("name") or s["id"].rsplit("/", 1)[1]
    state = shown_state(s)
    room = SHOW_CELL - 3 - len(state)          # the brackets, and one space before the state
    name = name if len(name) <= room else name[:room - 1] + "…"
    return f"[{name}{' ' * (SHOW_CELL - 2 - len(name) - len(state))}{state}]"


def entry_cell(n: int, h: dict) -> str:
    """An entry under its scope's cell: its place in the order, its item's name (item_names, with
    its id only where another entry in the chart shares it), and its state, one cell wide."""
    name = h.get("label") or h.get("name") or h["entry"]
    head = f" {n}. "
    state = shown_state(h)
    room = SHOW_CELL - len(head) - 2 - len(state)
    name = name if len(name) <= room else name[:room - 1] + "…"
    return f"{head}{name}".ljust(SHOW_CELL - len(state) - 1) + state + " "


def show_box(title: str, scopes: list[dict], col: dict[str, int], lo: int, hi: int) -> list[str]:
    """A box over columns LO..HI holding SCOPES, each in its column, in their order."""
    cols: dict[int, list[dict]] = {}
    for s in scopes:
        cols.setdefault(col[s["id"]], []).append(s)
    # A scope's entries sit under it, in its column and in their order.
    drawn = {c: [x for s in ss for x in [show_cell(s)] + [entry_cell(n, h) for n, h in enumerate(
        s.get("entries") or [] if "entry" not in s else [], 1)]] for c, ss in cols.items()}
    inner = max((hi - lo + 1) * (SHOW_CELL + 1) - 1, len(title) + 2)
    out = ["+" + f"- {title} ".ljust(inner + 2, "-") + "+"]
    for row in range(max((len(v) for v in drawn.values()), default=0)):
        cells = [drawn[c][row] if row < len(drawn.get(c, [])) else " " * SHOW_CELL
                 for c in range(lo, hi + 1)]
        out.append("| " + " ".join(cells).ljust(inner) + " |")
    if not scopes:
        out.append("| " + "(no scopes)".ljust(inner) + " |")
    out.append("+" + "-" * (inner + 2) + "+")
    return out


def render_show(phases: list[dict], items: list[dict], width: int = SHOW_WIDTH) -> str:
    """The roadmap as a text chart, no dates: a box per phase, as wide as its scopes, at the
    columns its scopes' waits put them in; a box per product around its phases where the chart
    holds more than one; each product's No phase entries last. Wider than WIDTH, each phase is its
    own band, its first column at the left."""
    col = show_columns(phases, items)
    labels = entry_names(phases, items)
    for h in [h for p in phases for s in p["scopes"] for h in s.get("entries") or []] + \
            [h for s in items for h in s.get("entries") or []]:
        h["label"] = labels[h["entry"]]
    groups: list[tuple[str, list[dict]]] = []
    for p in phases:
        if not groups or groups[-1][0] != p.get("product", ""):
            groups.append((p.get("product", ""), []))
        groups[-1][1].append(p)
    lists: dict[str, list[dict]] = {}
    for i in items:
        lists.setdefault(i.get("product", ""), []).append(i)
    products = list(dict.fromkeys([g for g, _ in groups] + list(lists)))
    boxed = len(products) > 1
    span = lambda ss: (min((col[s["id"]] for s in ss), default=0), max((col[s["id"]] for s in ss), default=0))

    def draw(banded: bool) -> list[str]:
        def band(title: str, ss: list[dict]) -> list[str]:
            lo, hi = span(ss)
            box = show_box(title, ss, col, lo, hi)
            pad = 0 if banded else lo * (SHOW_CELL + 1)
            return [" " * pad + l for l in box]
        out: list[str] = []
        for prod in products:
            lines: list[str] = []
            for p in next((ps for g, ps in groups if g == prod), []):
                kind = f"{p['type']}, {p['state']}"
                lines += band(f"{p['name']} ({kind})", p["scopes"])
            if prod in lists:
                lines += band(f"{prod + ' ' if prod else ''}{NO_PHASE}", lists[prod])
            if boxed:
                w = max(len(l) for l in lines)
                lines = (["+" + f"= {prod or 'this repo'} ".ljust(w + 2, "=") + "+"]
                         + ["| " + l.ljust(w) + " |" for l in lines] + ["+" + "=" * (w + 2) + "+"])
            out += lines
        return out
    # Measured as drawn, borders and all: the chart bands only when a line would pass WIDTH.
    out = draw(False)
    if max((len(l) for l in out), default=0) > width:
        out = draw(True)
    return "\n".join(out) + "\n" if out else "The roadmap is empty.\n"


# `jig roadmap`'s filters, each repeatable: values of one flag are or'd, different flags and'ed.
# One table, so a new filter is one row here and its test in roadmap_filter,
# which refuses a row it has no test for: a filter it ignored would print the whole roadmap.
ROADMAP_FILTERS = {
    "product": "a product's term, as its glossary section names it",
    "phase": "a phase's name, with or without its product (`alpha`, `Widget alpha`), or `No phase`",
    "type": "prototype, pilot or production",
    "state": "open, taken, done, blocked (open and waiting) or unknown",
    "owner": "the repo that owns the work: a product's Repo:, or this repo for its own phases",
}
FILTER_STATES = ("open", "taken", "done", "blocked", "unknown")


def roadmap_filters(args) -> dict[str, set[str]]:
    """The filters ARGS sets, each flag's values case folded; {} for none."""
    return {k: {v.casefold() for v in vals} for k in ROADMAP_FILTERS if (vals := getattr(args, k, None))}


def roadmap_filter(phases: list[dict], items: list[dict], filt: dict[str, set[str]],
                   owners: dict[str, str], me: str, mine: set[str] = frozenset(),
                   self_names: set[str] = frozenset(), ident=str.casefold) -> tuple[list[dict], list[dict]]:
    """(phases, items) FILT chooses. Product, phase, type and owner choose phases; state chooses
    scopes within them, and a phase it leaves with no scope goes. A list item matches product,
    owner and state; `No phase` among the phases chooses the lists, and a type leaves them out.
    ME is the repo the roadmap's own sections and the products it controls belong to; an owner
    value naming this repo by any name jig knows it by (SELF_NAMES) means the owners in MINE.
    Owners are compared as IDENT reads them, one repo however it is named (an alias, its listed
    name). A value naming nothing jig knows dies, naming the known ones, so a typo never
    reads as an empty roadmap."""
    if untested := sorted(set(filt) - {"product", "phase", "type", "state", "owner"}):
        die(f"--{untested[0]} has no test in roadmap_filter: add one there, or the filter would "
            "print the whole roadmap")
    owner_of = lambda pr: ident(owners[pr] if pr and owners.get(pr, "") else me)
    if "owner" in filt:
        repos = {ident(me)} | {owner_of(pr) for pr in owners} | {ident(o) for o in mine}
        named = {v: {ident(o) for o in (mine if name_in(v, self_names) else {v})} for v in filt["owner"]}
        if bad := sorted(v for v, ids in named.items() if not ids <= repos):
            die(f"--owner {', '.join(bad)}: no such owner; known: "
                f"{', '.join(sorted({me} | {owners[pr] or me for pr in owners}))}")
        filt = dict(filt, owner=set().union(*named.values()))
    lists = [i["list"] for i in items]
    known = {
        "product": sorted(owners),
        "phase": [p["name"] for p in phases] + sorted({NO_PHASE, *lists}),
        "type": [t.casefold() for t in PHASE_TYPES],
        "state": list(FILTER_STATES),
    }
    also = {"phase": {(p["name"][len(p["product"]):].strip() if p["product"] else p["name"]).casefold()
                      for p in phases}}
    for k, vals in filt.items():
        if k == "owner":
            continue
        if bad := sorted(vals - {x.casefold() for x in known[k]} - also.get(k, set())):
            die(f"--{k} {', '.join(bad)}: {'no such ' + k if known[k] else 'this roadmap has no ' + k + 's'}"
                + (f"; known: {', '.join(known[k])}" if known[k] else ""))

    def chosen(k: str, value: str) -> bool:
        return k not in filt or value.casefold() in filt[k]

    def scope_in(s: dict) -> bool:
        if "state" not in filt:
            return True
        states = {s["state"]} | ({"blocked"} if s["state"] == "open" and s.get("waits") else set())
        return bool(states & filt["state"])

    def common(product: str) -> bool:
        return chosen("product", product) and chosen("owner", owner_of(product))

    out = []
    for p in phases:
        own = p["name"][len(p["product"]):].strip() if p["product"] else p["name"]
        if not common(p["product"]) or not chosen("type", p["type"]):
            continue
        if "phase" in filt and not ({p["name"].casefold(), own.casefold()} & filt["phase"]):
            continue
        scopes = [s for s in p["scopes"] if scope_in(s)]
        if "state" in filt and not scopes:
            continue
        out.append(dict(p, scopes=scopes))
    # A No phase entry is in no phase: `--phase "No phase"`, or its product's list by name,
    # chooses it. Its state is read as a scope's: waiting as open, under way as taken.
    as_scope = {"staged": "open", "specced": "open", "under way": "taken"}
    kept = [i for i in items if "type" not in filt and common(i["product"])
            and scope_in(dict(i, state=as_scope.get(i["state"], i["state"])))
            and ("phase" not in filt or {NO_PHASE.casefold(), i["list"].casefold()} & filt["phase"])]
    return out, kept


def cmd_roadmap(root: Path, args) -> int:
    board = Board.load(root, working_tree=True)
    trunk = board.trunk
    # A query only reads: it commits no empty roadmap, and answers in JSON whatever is missing.
    query = args.json or bool(args.id)
    ensure_roadmap(root, trunk, write=not query)
    fam = family(root, trunk)
    if left := leftover_roadmap(main_root(), trunk):
        # On stderr, so `--json` stays parseable.
        print(f"jig: {ROADMAP} is {left}", file=sys.stderr)
    if fam.reads_meta and args.show in ("draft", "edit", "hold", "unhold"):
        die(f"the roadmap is {fam.meta_name}'s: stage a `kind: roadmap` file there ({RULES_DIR}/rules-staging.md) "
            "saying what to add, change, hold or let go, each item by its id (`jig item id`); its hubnode writes it "
            "on the owner's yes")
    if args.show in ("hold", "unhold"):
        return roadmap_hold(main_root(), fam, trunk, args.words, args.show == "hold")
    if args.show in ("draft", "edit"):
        if roadmap_filters(args) or args.json or args.id:
            die("draft and edit take no filter and no query: the draft is the whole roadmap")
        if args.show == "draft":
            if args.words:
                die("jig roadmap draft takes nothing: it writes the whole roadmap", 2)
            return roadmap_draft(main_root(), trunk)
        if len(args.words) > 1:
            die("jig roadmap edit takes one file, or none for the draft", 2)
        return roadmap_edit(main_root(), fam, trunk, args.words[0] if args.words else "")
    if args.words:
        die(f"unexpected {' '.join(args.words)}: only hold, unhold and edit take words", 2)
    if args.show and (args.json or args.id):
        die("show draws a chart; --json and --id ask for records: one or the other")
    filt = roadmap_filters(args)
    snap = Snapshot(trunk)
    # The chart and the query go to stdout alone, so they can be piped; the problems still
    # print, to stderr.
    say = (lambda *a: print(*a, file=sys.stderr)) if args.show or query else print
    if fam.reads_meta and fam.meta_loc is None:
        say(f"the roadmap is {fam.meta_name}'s, which can't be reached here (`jig repos`)")
        return print_query(args, snap, "", [], []) if query else 0
    full = roadmap_full(snap, fam)
    if full is None:
        # ensure_roadmap said above why trunk has none yet, and where it is written.
        if fam.kind == "meta":
            say(f"{trunk} has no {ROADMAP}: each repo of this family plans from its own; `jig init` writes "
                "one here for the whole family")
        return print_query(args, snap, "", [], []) if query else 0
    phases, items = full
    text = fam.text if fam.reads_meta else snap.show(ROADMAP)
    me = fam.meta_name if fam.reads_meta else \
        (load_meta(trunk) or {}).get("name") or board.data.get("name") or main_root().name
    # In a pararepo planning from the metarepo's roadmap, this repo owns the products whose
    # Repo: names it; elsewhere it owns the roadmap's own sections.
    names = this_repo_names(root)
    mine = ({o for o in fam.owners.values() if o and name_in(o, names)} if fam.reads_meta
            else {me})
    def repo_ident(name: str) -> str:
        found = repo_matches(name)
        return (found[0] if len(found) == 1 else name).casefold()
    shown, shown_items = roadmap_filter(phases, items, filt, fam.owners, me, mine, names, repo_ident)
    if fam.reads_meta:
        say(f"{ROADMAP} is {fam.meta_name}'s, read from its trunk")
    raw = roadmap_raw(Board.trunk_name(fam.meta_loc), cwd=fam.meta_loc) if fam.reads_meta else roadmap_raw(trunk)
    problems = roadmap_file_problems(raw, fam.owners, fam.glossary_name) + roadmap_problems(
        text, fam, trunk)
    for x in problems:
        say(x if x.startswith(ROADMAP) else f"{ROADMAP} {x}")
    for name in fam.unreachable:
        say(f"{unreached(name)}: its items read not reached" if unanswered(name) else
            f"{name} can't be reached here (`jig repos`): its products' scopes read unknown")
    if fam.kind == "meta":
        for who, ref in unconfirmed(text, fam.owners):
            say(f"unconfirmed: {who} waits on {ref}, whose section doesn't say (needed by {who}): "
                "the owner rules on it; it blocks nothing")
    called = entry_names(phases, items)
    for who, ref in list_waits(phases, items):
        say(f"{who} waits on {ref_label(ref, called)}, which is in no phase: it can't close until that "
            "entry is placed or done")
    if filt and not shown and not shown_items:
        say("nothing in the roadmap matches these filters")
    if args.show == "show":
        print(render_show(shown, shown_items, args.width), end="")
        return 1 if problems else 0
    if query:
        print_query(args, snap, raw, shown, shown_items)
        return 1 if problems else 0
    after = lambda x: f"after {', '.join(ref_label(r, called) for r in x['waits'])}" if x.get("waits") else ""
    for p in shown:
        print(f"{p['name']}  {p['type']}, {p['state']}"
              + ("  (empty: no scopes and no exit boxes)" if p["empty"] else ""))
        for n in p["note"]:
            print(f"  {n}".rstrip())
        for t, what in p["exit"]:
            print(f"  [{'x' if t else ' '}] {what}")
        for s in p["scopes"]:
            waits = after(s) if s["state"] == "open" else ""
            print(f"  {s['id']:<24} {s['state']:<6} {waits}".rstrip())
            for n, h in enumerate(s["entries"], 1):
                print(f"    {n}. {called[h['entry']]}  {h['state']}  {after(h)}".rstrip())
    for at in dict.fromkeys(s["list"] for s in shown_items):
        print(at)
        for n, s in enumerate((s for s in shown_items if s["list"] == at), 1):
            print(f"  {n}. {called[s['entry']]}  {s['state']}  {after(s)}".rstrip())
    return 1 if problems else 0


def list_waits(phases: list[dict], items: list[dict]) -> list[tuple[str, str]]:
    """(who, ref) for each phase, and each scope by its own wait or one of an entry it holds, that
    waits on a No phase entry: work no phase plans, so nothing says when it will be done."""
    listed = {i["id"] for i in items}
    out = [(p["name"], r) for p in phases for r in p["waits"]]
    out += [(s["id"], r) for p in phases for s in p["scopes"]
            for r in [r for r in s["waits"] if r not in p["waits"]] + [r for h in s["entries"] for r in h.get("waits", [])]]
    return [(who, r) for who, r in dict.fromkeys(out) if r in listed]


def entry_names(phases: list[dict], items: list[dict]) -> dict[str, str]:
    """Each entry the roadmap holds, by the name a person reads it by (name_labels), for one output."""
    held = [h for p in phases for s in p["scopes"] for h in s.get("entries") or []] + \
        [h for s in items for h in s.get("entries") or []]
    return name_labels([h["entry"] for h in held], {h["entry"]: h.get("name", h["entry"]) for h in held})


def print_query(args, snap: Snapshot, raw: str, phases: list[dict], items: list[dict]) -> int:
    """`jig roadmap --json`: the records chosen, and for the whole of it what any flavor reads: the
    envelope, this repo's own items, and what each waits on in other repos. `--id` asks for records alone."""
    own = {}
    if not args.id:
        read, names, own = read_once(repo_states, snap), item_names(snap), dict(args.envelope())
        own["items"] = {i: {"name": names.get(i, i), "state": read(i)} for i in sorted(own_items(snap))}
        own["waits"] = [{"from": i, "target": ref, "target_state": repo_item_state(ref)}
                        for i, (_, head) in sorted(item_heads(snap).items())
                        if own["items"][i]["state"] not in ("done", "cancelled") for ref in after_repos(head)]
        for name in dict.fromkeys(w["target"].partition(":")[0] for w in own["waits"] if w["target_state"] == "not reached"):
            print(f"jig: {unreached(name)}", file=sys.stderr)
    print(json.dumps({**own, **roadmap_query(raw, phases, items, args.id)}, indent=2, ensure_ascii=False))
    return 0


def roadmap_query(raw: str, phases: list[dict], items: list[dict], ids: list[str]) -> dict:
    """The records the filters chose (PHASES, ITEMS), each with its key and its derived state,
    as `jig roadmap --json` prints them: an agent asks jig for the records it needs rather than
    reading the roadmap file. IDS, when given, keep only those: a phase by its key, a scope or
    an item by its id. An id the roadmap lacks dies, naming it."""
    data = roadmap_records(raw) or {}
    recs = {f"{k}/{r.get('id')}": r for k, r in records_in(data) if r.get("id")}
    own = {phase_key(p): {k: v for k, v in p.items() if k != "scopes"}
           for p in data.get("phases") or [] if isinstance(p, dict)}
    if ids:
        known = set(recs) | set(own) | {i["list"] for i in items}
        if missing := [i for i in ids if i not in known]:
            die(f"the roadmap has no {', '.join(missing)}: an id is <phase>/<scope>, a No phase list or a "
                "phase's name (`jig roadmap` lists them)")
    want = set(ids)
    out: dict = {"phases": [], "no_phase": []}
    for p in phases:
        whole = not want or p["name"] in want
        scopes = [{"id": s["id"], "state": s["state"], "record": recs.get(s["id"], {}), "entries": s["entries"]}
                  for s in p["scopes"] if whole or s["id"] in want]
        if whole or scopes:
            out["phases"].append({"key": p["name"], "type": p["type"], "state": p["state"],
                                  "record": own.get(p["name"], {}), "scopes": scopes})
    out["no_phase"] = [{"list": i["list"], "entry": i["entry"], "name": i["entries"][0]["name"],
                        "state": i["entries"][0]["state"],
                        **({"waits": i["waits"]} if i["waits"] else {}),
                        "record": {k: v for k, v in (("entry", i["entry"]), ("product", i["product"])) if v}}
                       for i in items if not want or i["list"] in want]
    return out
