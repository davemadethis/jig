"""What ties this repo to others and isn't settled."""
from __future__ import annotations

import concurrent.futures
import functools
import json
from pathlib import Path

from jig.base.paths import CITES, CONFIG, DIR, SPECS, STAGING
from jig.base.git import git, main_root, show_at, texts_at
from jig.base.files import read_text, rings
from jig.board.board import Board, docs_only, dotfolder
from jig.registry.registry import checkout_of, load_repos
from jig.family.family import links_of, listed_config, repo_trunk
from jig.family.ask import Answer, ask, is_asked, unreached
from jig.family.names import entry_of, my_entry, with_names
from jig.items.items import (
    REPO_ITEM, after_repos, header_list, is_item, is_item_id, is_spec, item_header)
from jig.roadmap.plan import (
    Snapshot, asked_heads, item_heads, item_waits, roadmap_holders, roadmap_phases, roadmap_text)
from jig.roadmap.states import Family, entries_state, family, family_states, read_once, repo_states
from jig.roadmap.held import item_names, known_items, own_items
from jig.cites.cites import CITE, cites_of, cites_raw, cites_report

# What ties this repo to others (rules-roadmap.md, Links): a repo is tied to another by a cite, a wait,
# a `head` or a `moved-from:` that names it, or by the same head, whichever of the two holds the name.
# Every repo is read at its trunk, and in its checkout for its `head` and for a staged file or spec no commit has yet.
# Nothing here refuses anything.
LINK_KINDS = {"cite": "Cited text to re-read", "wait": "Waits", "ring": "Rings of waits",
              "no item": "Waits on nothing", "half move": "Moves left half done",
              "two repos": "One item in two repos", "no repo": "Roadmap entries in no repo reached"}


def other_cites(raw: str) -> str:
    """Another flavor's cites file with the keys every flavor's rows have: one it adds is its own."""
    try:
        rows = json.loads(raw or "[]")
    except ValueError:
        return raw
    keys = ("cite", "hash", "at", "guards", "hold")
    return json.dumps([{k: v for k, v in r.items() if k in keys} if isinstance(r, dict) else r for r in rows]
                      if isinstance(rows, list) else rows)


class RepoLinks:
    """The repos `jig repos` lists on this machine, this one (`me`) first, and what each names in others.
    Everything is read once: a repo's trunk is kept by its commit (read_once). A repo on another flavor
    is asked for its items once something ties it to this one, or whatever ties it for EVERYONE: only its
    launcher knows its specs' waits, and each answer takes seconds."""

    def __init__(self, root: Path, board: "Board", everyone: bool = False):
        here = main_root()
        self.me = my_entry(here) or board.data.get("name") or here.name
        self.locs = {self.me: here, **{n: loc for n, e in load_repos().items()
                                       if n != self.me and ((loc := checkout_of(e)) / ".git").exists()}}

        def read(n: str) -> tuple[Snapshot, dict, dict, str, dict]:
            """Repo N's trunk, its items there, those only in its folders, its cites file's text and its
            config: of a repo on another flavor, the files any repo may read; nothing of a repo on none."""
            loc = self.locs[n]
            if is_asked(loc):
                cites = CITES.replace(DIR, dotfolder(loc)[0], 1)
                return Snapshot("HEAD", cwd=loc), {}, asked_heads(loc, Answer({}, {}, "")), other_cites(show_at(repo_trunk(loc), cites, loc)), listed_config(n) or {}
            if not (loc / CONFIG).is_file():
                return Snapshot("HEAD", cwd=loc), {}, {}, "", {}
            trunk = Board.trunk_name(loc)
            snap = Snapshot(git("rev-parse", "-q", "--verify", f"{trunk}^{{commit}}", cwd=str(loc)) or trunk, cwd=loc)
            heads = item_heads(snap)
            # A staged file is in no commit until a roadmap holds it, nor a spec until it is committed.
            new = [p for d in (STAGING, SPECS) for f in sorted((loc / d).glob("*.md"))
                   if is_item(p := f"{d}/{f.name}") and p not in {f for f, _ in heads.values()}]
            loose = {h["id"]: (p, h) for p in new
                     if (h := item_header(read_text(loc / p, errors="replace"))[0]).get("id") and h["id"] not in heads}
            return (snap, heads, loose, cites_raw(root) if n == self.me else snap.show(CITES),
                    board.data if n == self.me else listed_config(n) or {})
        # rig and status wait on this, so the repos are read side by side.
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            got = dict(zip(self.locs, pool.map(read, self.locs)))
        self.snaps, trunk, self.loose, self.cites, self.confs = ({n: t[k] for n, t in got.items()} for k in range(5))
        self.heads = {n: {**self.loose[n], **trunk[n]} for n in self.locs}
        self.head = {n: links_of(c).head or "" for n, c in self.confs.items()}
        self.found: dict[str, str | None] = {}
        self.names = {n: self.named(n) for n in self.locs}
        self.asked: dict[str, Answer] = {}
        self.tied = self.reach()
        # What one says may tie another.
        while more := [n for n in (self.locs if everyone else self.tied) if n not in self.asked and is_asked(self.locs[n])]:
            with concurrent.futures.ThreadPoolExecutor(8) as pool:
                self.asked.update(zip(more, pool.map(lambda n: ask(self.locs[n]), more)))
            for n in more:
                self.heads[n] = self.loose[n] = asked_heads(self.locs[n], self.asked[n])
                self.names[n] = self.named(n)
            self.tied = self.reach()
        self.plans: dict[str, tuple[list[dict], dict[str, list[str]]]] = {}
        self.at: dict[str, list[str]] = {}
        for n in self.tied:
            for i in self.heads[n]:
                self.at.setdefault(i, []).append(n)

    def named(self, n: str) -> set[str]:
        """Each repo that repo N names: by a cite, its head, a wait or a move."""
        head, out = self.head[n], {CITE.match(r["cite"]).group(1) for r in cites_of(self.cites[n])}
        for _, h in self.heads[n].values():
            out |= {REPO_ITEM.fullmatch(r).group(1) for r in after_repos(h)} | ({h["moved-from"]} if h.get("moved-from") else set())
        return out | ({head} if head else set())

    def repo(self, name: str) -> str | None:
        """The repo a NAME or token in some repo's text is, None for one not on this machine."""
        if name not in self.found:
            n = entry_of(name)
            self.found[name] = n if n in self.locs else None
        return self.found[name]

    def reach(self) -> list[str]:
        """Each repo tied to this one, itself first, through any number of others."""
        ties = {n: {y for x in named if (y := self.repo(x))} for n, named in self.names.items()}
        # A head not on this machine still makes its members one family.
        for n, head in self.head.items():
            if head and not self.repo(head):
                ties[n].add(f"?{head.casefold()}")
        for n in list(ties):
            for x in ties[n]:
                ties.setdefault(x, set()).add(n)
        got = reach_of(self.me, {n: sorted(x) for n, x in ties.items()}) - {self.me}
        return [self.me] + sorted(n for n in got if n in self.locs)

    def state(self, n: str, iid: str) -> str:
        """An item's state in repo N, "" where N has nothing of it."""
        if said := self.asked.get(n):
            return said.items.get(iid, {}).get("state") or ("staged" if iid in self.loose[n] else "not reached" if said.why else "")
        return read_once(repo_states, self.snaps[n])(iid) or (
            "" if iid not in self.loose[n] else "specced" if is_spec(self.loose[n][iid][0]) else "staged")

    def has(self, n: str, iid: str) -> bool:
        """Whether repo N's trunk can say the item's state."""
        return iid in (self.asked[n].items if n in self.asked else own_items(self.snaps[n]))

    def owner(self, n: str, iid: str) -> str:
        """The repo `jig open` in N reads an id with no repo beside it in: N, else the first of its
        family whose trunk can say its state, else one with it in its folders; "" for none of them."""
        if iid in self.heads[n]:
            return n
        kin = [n, p := self.planner(n), *(self.repo(x) for x, _ in self.fam(p).others + self.fam(p).asked)]
        return next((x for x in kin if self.has(x, iid)), "") \
            or next((x for x in kin if iid in self.loose[x]), "")

    def called(self, n: str, iid: str) -> str:
        """An item as a line names it: its repo's name and its own."""
        f = self.heads[n].get(iid, ("",))[0] or (f"{self.asked[n].items[iid]['name']}.md" if n in self.asked and self.has(n, iid) else "")
        return f"{n}'s `{Path(f).stem if f else item_names(self.snaps[n]).get(iid, iid)}`"

    @functools.cache
    def last_head(self, n: str, iid: str) -> dict:
        """An item's header in repo N, as it is or, once its file has gone, as it last was on trunk."""
        if iid in self.heads[n]:
            return self.heads[n][iid][1]
        cwd = self.locs[n]
        gone = git("log", "-1", "--first-parent", "-m", "--format=%H", "-S", f"id: {iid}", self.snaps[n].rev,
                   "--", STAGING, SPECS, cwd=str(cwd)).splitlines()
        if not gone:
            return {}
        files = git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames", f"{gone[0]}^", gone[0],
                    "--", STAGING, SPECS, cwd=str(cwd)).splitlines()
        return next((h for t in texts_at(f"{gone[0]}^", files, cwd).values()
                     if (h := item_header(t)[0]).get("id") == iid), {})

    def planner(self, n: str) -> str:
        """The repo whose roadmap repo N plans from: its own, or its docs-only head's where only that has one."""
        head = self.repo(self.head[n]) if self.head[n] else None
        return head if head and docs_only(self.confs[head]) and roadmap_text(self.snaps[head]) \
            and not roadmap_text(self.snaps[n]) else n

    def plan(self, n: str) -> tuple[list[dict], dict[str, list[str]]]:
        """The phases of the roadmap repo N plans from, and what each scope and No phase list holds."""
        n = self.planner(n)
        if n not in self.plans:
            raw = roadmap_text(self.snaps[n])
            self.plans[n] = (roadmap_phases(raw), roadmap_holders(raw)) if raw else ([], {})
        return self.plans[n]

    @functools.cache
    def fam(self, p: str) -> Family:
        """The family planning from repo P's roadmap (planner)."""
        return family() if p == self.me else Family(self.locs[p], self.snaps[p].rev)

    @functools.cache
    def reader(self, p: str) -> "Callable[[str], str]":
        """What `jig open` says of an id that family has nowhere."""
        return family_states(self.snaps[p], self.fam(p))

    def waits(self, n: str, iid: str) -> list[tuple[str, str, str, bool]]:
        """What an item in repo N waits on by its own `after:`, however it is written, as (written, repo,
        id, whether an item dropped there still holds it): another repo's item, an item's id or file,
        and each item a scope or phase holds. The repo is "" where none reached has it. The id is ""
        for the scope or phase itself: nothing is in it yet, or a check of it is open."""
        head = self.heads[n][iid][1]
        out = [(r, self.repo(m.group(1)) or "", m.group(2), True) for r in after_repos(head) if (m := REPO_ITEM.fullmatch(r))]
        if len(out) == len(header_list(head.get("after"))):
            return out
        p, (phases, holds) = self.planner(n), self.plan(n)
        inside = {ph["name"]: [sid for sid, _ in ph["scopes"]] for ph in phases}
        undone = {ph["name"] for ph in phases if not all(t for t, _ in ph["exit"]) or not (ph["scopes"] or ph["exit"])}
        for ref, k in item_waits(head, set(inside), self.heads[n]):
            sids = [] if is_item_id(k) else inside.get(k, [k])
            ids = [k] if is_item_id(k) else [e for sid in sids for e in holds.get(sid, []) if e != iid]
            out += [(ref, self.owner(n, i), i, False) for i in ids]
            if not is_item_id(k) and (k in undone or not all(map(holds.get, sids))) \
                    and (p != n or self.fam(n).reads_meta):
                out.append((ref, p if p != n else "", "", False))
        return out


def links_report(root: Path, board: "Board", every: bool = False, everyone: bool = False) -> dict:
    """What `jig links` prints: `open`, each unsettled link as its kind, its repos and its line;
    `scopes`, each scope other repos wait on; `not_reached`, each repo named and not on this machine; `not_asked`,
    each on another flavor that nothing seen here ties to this one.
    This repo's own, or, for EVERY, that of each repo tied to it. EVERYONE as in RepoLinks."""
    ln = RepoLinks(root, board, everyone)
    out: list[dict] = []
    gone: set[str] = {x for n in (ln.tied if every else [ln.me]) for x in ln.names[n] if ln.repo(x) is None}
    ours = lambda *repos: every or ln.me in repos

    def add(kind: str, repos: list[str], text: str) -> None:
        row = {"kind": kind, "repos": repos, "text": text}
        if ours(*repos) and row not in out:
            out.append(row)

    for n in ln.tied:
        only = None if ours(n) else lambda cite: ln.repo(CITE.match(cite).group(1)) == ln.me
        bad, rows = cites_report(root, ln.cites[n], only)
        if bad and not rows:
            for line in bad:
                add("cite", [n], f"{n}: {line.replace(DIR, dotfolder(ln.locs[n])[0] or DIR, 1)}")
        for r in rows:
            if r.state in ("changed", "missing", "behind"):
                add("cite", [n, ln.repo(CITE.match(r.row["cite"]).group(1))],
                    f"{n} hasn't re-read {r.row['cite']}, which is {r.state}: {r.detail}")

    # Each waited-on item's waiters, and what each item waits on, for the scopes and the rings.
    waiters: dict[tuple[str, str], set[tuple[str, str]]] = {}
    edges: dict[tuple[str, str], list[tuple[str, str]]] = {}
    for n in ln.tied:
        for iid in ln.heads[n]:
            waits = ln.waits(n, iid)
            edges[n, iid] = [(to, i) for _, to, i, _ in waits]
            # A state reads every note its repo has: only an item that waits on another repo needs one.
            waits = [w for w in waits if w[1] != n or w[2] not in ln.heads[n] and w[2] not in own_items(ln.snaps[n])]
            if not waits or (near := ln.state(n, iid)) in ("done", "cancelled"):
                continue
            who = f"{ln.called(n, iid)} ({near})"
            for ref, to, item, hard in waits:
                if not ours(n, to):
                    continue
                far = (ln.state(to, item) if item else "not done") if to else \
                    ln.reader(ln.planner(n))(item) if item and not hard else "not reached"
                if not far:
                    add("no item", [n, to], f"{who} waits on {ref}, which {to} doesn't have")
                elif far != "done" and (hard or far != "cancelled"):
                    add("wait", [n, to] if to else [n], f"{who} waits on {ln.called(to, item) if to and item else ref} ({far})")
                    if to and item:
                        waiters.setdefault((to, item), set()).add((n, iid))
                    elif not to and not hard:
                        gone |= set(ln.fam(ln.planner(n)).unreachable)
                elif hard and near in ("staged", "specced") \
                        and (frm := ln.last_head(to, item).get("moved-from")) and ln.repo(frm) == n:
                    add("half move", [n, to], f"{ln.called(to, item)} landed, moved from {n}, and {who}, "
                                              "which waited on it, hasn't started")
    gone |= {n for n in ln.tied if n in ln.asked and ln.asked[n].why}
    across = lambda ring: sorted({n for n, _ in ring})
    crossing = {v for ring in rings(edges) if len(across(ring)) > 1 for v in ring}
    waiting = {v: edges[v] for v in sorted(crossing) if ln.state(*v) not in ("done", "cancelled")}
    for ring in sorted(map(sorted, rings(waiting))):
        if len(repos := across(ring)) > 1:
            add("ring", repos, f"{', '.join(ln.called(*v) for v in ring)}: each waits on another of "
                               "them, so none can start")

    for i, repos in sorted(ln.at.items()):
        if len(repos) > 1:
            add("two repos", repos, f"{' and '.join(ln.called(n, i) for n in repos)} are one item, {i}")

    for n in ln.tied if every else [ln.me]:
        held = {e for es in ln.plan(n)[1].values() for e in es} if ln.planner(n) == n else set()
        lost = sorted(e for e in held if e not in ln.at)
        if lost := [e for e in lost if not any(ln.has(x, e) or e in known_items(ln.snaps[x]) for x in [n, *ln.tied] if ln.confs[x])]:
            away = {*ln.fam(n).unreachable, *(x for x in ln.tied if x in ln.asked and ln.asked[x].why)}
            gone |= away
            for e in lost if not away else []:
                add("no repo", [n], f"{n}'s roadmap holds {e}, an item no repo reached has")

    scopes: dict[tuple[str, str], set[tuple[str, str]]] = {}
    for (to, item), who in waiters.items():
        phases, holds = ln.plan(to)
        for sid in (sid for p in phases for sid, _ in p["scopes"]):
            if item in holds.get(sid, []):
                scopes.setdefault((ln.planner(to), sid), set()).update(who)
    said = []
    for (n, sid), who in sorted(scopes.items()):
        states = [{"state": ln.state(o, e) if (o := ln.owner(n, e)) else "not reached"} for e in ln.plan(n)[1][sid]]
        state, repos = entries_state(states), sorted({x for x, _ in who})
        said.append({"repo": n, "scope": sid, "waiting": len(who), "repos": repos, "state": state,
                     "text": f"{n}'s {sid}: {len(who)} item{'s' if len(who) != 1 else ''} in {', '.join(repos)} "
                             f"wait{'s' if len(who) == 1 else ''} on it; it is {'taken' if state == 'taken' else 'not taken'}"})
    order = list(LINK_KINDS)
    return {"open": sorted(out, key=lambda r: order.index(r["kind"])), "scopes": said,
            "not_reached": [{"repo": x, "text": unreached(x)} for x in sorted(gone)],
            "not_asked": sorted(n for n, loc in ln.locs.items() if n not in ln.asked and is_asked(loc))}


def links_line(links: dict) -> str:
    """The line `jig rig` and `jig status` open with; "" with nothing open."""
    n, unasked = len(links["open"]), len(links["not_asked"])
    more = f"; {unasked} on another flavor not asked" if unasked else ""
    return f"Links: {n} open between this repo and others{more} (`jig links`)" if n else ""


def links_text(links: dict) -> str:
    """The report by kind, each kind's lines under its heading; "" for one with nothing in it."""
    parts = [(title, [r["text"] for r in links["open"] if r["kind"] == k]) for k, title in LINK_KINDS.items()]
    parts.insert(2, ("Scopes other repos wait on", [s["text"] for s in links["scopes"]]))
    parts.append(("Not reached", [x["text"] for x in links["not_reached"]]))
    return "\n\n".join("\n".join([f"{title}:", *(f"  {line}" for line in lines)]) for title, lines in parts if lines)


def cmd_links(root: Path, args) -> int:
    links = links_report(root, Board.load(root), args.all, everyone=True)
    if args.json:
        print(json.dumps(links, indent=2, sort_keys=True))
        return 0
    if text := links_text(links):
        print(with_names(text))
    if not links["open"]:
        print("nothing open between " + ("the repos tied to this one" if args.all else "this repo and others"))
    return 0


def reach_of(start: str, deps: dict[str, list[str]]) -> set[str]:
    seen, todo = set(), list(deps.get(start, []))
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            todo += deps.get(x, [])
    return seen
