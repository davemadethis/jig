"""The items commands and rules: showing, splitting, and what follows one."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from jig.base.paths import ROADMAP, SPECS, STAGING
from jig.base.git import at_rev, die, git, in_index, is_main_worktree, main_root, on_trunk, read_raw
from jig.base.files import read_text, shell_word, write_text
from jig.board.board import Board
from jig.family.ask import unreached
from jig.items.items import (
    ITEM_KEYS, OLD_ENTRY_IN_JSON, RETIRED_ITEM_KEYS, ULID, after_file, body_top, header_list,
    id_items, is_item, is_item_id, is_spec, item_header, item_id_of, item_renames,
    spec_item_defaults, split_values, with_item_header)
from jig.roadmap.plan import (
    ENTRY, Snapshot, item_index, plan_phases, roadmap_dumps, roadmap_load, roadmap_records,
    scopes_holding)
from jig.roadmap.states import family, family_item_names, family_states
from jig.roadmap.held import known_items, plan_holders, unreached_holders
from jig.roadmap.edit import follow_ends


def item_rules(trunk: str, branch: str, staged: bool, guarded: list[str]) -> list[str]:
    """What an item may be, on any branch: never a `staged:` or `status:` header (its folder says);
    an id, a ULID when it is new, unchanged but from the old form to a ULID, and no other item's;
    on trunk, its header whole."""
    out: list[str] = []
    items = [p for p in guarded if is_item(p)]
    if not items:
        return out
    now = {p: in_index(p, staged) for p in items}
    # A roadmap still in the forms before ids: the items migrate by hand, in one commit with it.
    raw = in_index(ROADMAP, staged) or ""
    data = roadmap_load(raw) if raw else None
    # Only 0.17's No phase items say so: scopes holding nothing yet are a new roadmap's too.
    if OLD_ENTRY_IN_JSON.search(raw) or data and any(isinstance(i, dict) and "id" in i for i in data.get("no_phase") or []):
        return [f"{', '.join(p for p, t in now.items() if t)}: this repo's items have no ids yet, nor "
                f"{ROADMAP} the entries that name them: migrate them by hand, by the release notes' steps, "
                "in one commit with the roadmap; `jig update`'s dry run lists each left, under Repo files "
                "to review"] \
            if any(now.values()) else []
    for p, text in now.items():
        if not text:
            continue
        head, body, _ = item_header(text)
        out += [f"{p}: {b}" for b in split_values(head)]
        retired = [k for k in RETIRED_ITEM_KEYS if k in head]
        if retired:
            out.append(f"{p}: its header says {', '.join(f'`{k}:`' for k in retired)}: an item's folder "
                       "is its state, so neither is written; delete the line")
        if is_spec(p) and re.search(r"^Scope:", body_top(body), re.M):
            out.append(f"{p} has a `Scope:` line: the scope's `entries` are the one link from the roadmap "
                       "to its work; delete the line, and hold the spec with `jig roadmap hold`")
    renames = item_renames(staged)
    has_head = bool(git("rev-parse", "-q", "--verify", "HEAD"))
    for p, text in now.items():
        if not text:
            continue
        head, _, had = item_header(text)
        before = at_rev("HEAD", renames.get(p, p)) if has_head else ""
        old_id = item_header(before)[0].get("id") if before else None
        came = header_list(head.get("split-from")) + header_list(head.get("joined-from"))
        if p in renames and old_id in came:
            # Git reads a new item much like the one it was split or joined from as a rename of it.
            before = old_id = None
        new_id = head.get("id")
        if not is_item_id(new_id):
            out.append(f"{p} is an item with {'the id ' + new_id + ', which is no id: delete its `id:` line, then' if new_id else 'no id:'} "
                       f"`jig item id {shell_word(p)}` gives it one, then commit")
        elif not before or not old_id:
            if not re.fullmatch(ULID, new_id):
                out.append(f"{p} is a new item with the old id form {new_id}: delete its `id:` line and "
                           f"`jig item id {shell_word(p)}` gives it a ULID")
            missing = [k for k in ITEM_KEYS if not head.get(k)]
            if had and missing and on_trunk(trunk, branch):
                out.append(f"{p}: its header has no {', '.join(missing)}: every item's header names "
                           f"{', '.join(ITEM_KEYS)}")
        elif new_id != old_id and not (re.fullmatch(ULID, new_id) and not re.fullmatch(ULID, old_id)):
            out.append(f"{p} changes its id from {old_id} to {new_id}: an item keeps its id to its end; "
                       "a split or a join writes new items (`jig item split`, `jig item join`)")
    ids: dict[str, list[str]] = {}
    for p in git("-c", "core.quotePath=false", "ls-files", "--", STAGING, SPECS).splitlines():
        if is_item(p):
            i = item_header(in_index(p, staged) or "")[0].get("id")
            if is_item_id(i):
                ids.setdefault(i, []).append(p)
    for i, ps in sorted(ids.items()):
        if len(ps) > 1 and set(ps) & set(items):
            out.append(f"{', '.join(ps)} carry one id, {i}: an id names one item")
    return out


def cmd_item(root: Path, args) -> int:
    """`jig item id <file>…`: a ULID for each item with no id, in any checkout on any branch: how an
    item written by hand gets its id. `show`, `split` and `join`: item_show, item_split."""
    if args.action == "show":
        return item_show(root, args.what)
    if args.action in ("split", "join"):
        return item_split(root, args.action, args.what, args.into)
    if args.into:
        die("--into goes with split and join", 2)
    paths = []
    for w in args.what:
        f = Path(w)
        f = (Path.cwd() / f) if not f.is_absolute() else f
        try:
            rel = f.resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            die(f"{w} is not in this repo", 2)
        if not is_item(rel) or not f.is_file():
            die(f"{w} is no item: an item is a file in {STAGING}/ or {SPECS}", 2)
        paths.append(rel)
    id_items(root, paths)
    for p in paths:
        print(f"{p}: {item_id_of(read_text(root / p))}")
    return 0


def item_show(root: Path, ids: list[str]) -> int:
    """`jig item show <id>…`: each item's name and id, its repo, file, state, and every scope or No phase list that
    holds it, in the roadmap this repo plans from (a pararepo's, its metarepo's trunk)."""
    board = Board.load(root)
    fam = family(main_root(), board.trunk)
    snap = Snapshot(board.trunk)
    state = family_states(snap, fam)
    names = family_item_names(snap, fam)
    holding = scopes_holding(board)
    bad = 0
    here = known_items(snap)
    for i in ids:
        if not ENTRY.fullmatch(i):
            print(f"{i}: no id: an id is a ULID, 26 letters and digits")
            bad = 1
            continue
        # An id names no repo: the repo is the one whose trunk knows the item.
        where = "this repo" if i in here else next(
            (label for label, sn in (fam.others if fam is not None else []) if i in known_items(sn)), "")
        f, said = item_index(snap).get(i, ""), state(i)
        if fam is not None and i in fam.told:
            names[i] = fam.told[i]
            where = next(n for (n, _), a in zip(fam.asked, fam.answers) if i in a.items)
        print(f"{names[i]} ({i})" if i in names else i, end="")
        print(f": {where or 'found in no repo reachable here'}" + (f", {f}" if f else "") + f", {said}")
        for n in fam.unreachable if fam is not None and said == "not reached" else []:
            print(f"  not read: {unreached(n)}")
        for h in holding.get(i, []):
            print(f"  held by {h}")
        if not holding.get(i):
            print("  held by nothing")
    return bad


def item_split(root: Path, verb: str, words: list[str], into: list[str]) -> int:
    """`jig item split <id> --into <file>…` and `jig item join <id>… --into <file>`: the new items
    written beside the old, each with its id and naming where it came from (`split-from:`,
    `joined-from:`), the old ones removed, and where the roadmap holds them, the new ids put in
    their place and every wait on one following each new id: one trunk commit, on the owner's yes,
    whose message ends the old ones (cancelled, with the new ids found from them)."""
    if not into:
        die(f"jig item {verb} needs --into <file>…: the new items, written first", 2)
    if verb == "split" and len(words) != 1:
        die("jig item split <id> --into <file>…: one id, split into several", 2)
    if verb == "join" and len(into) != 1:
        die("jig item join <id>… --into <file>: the ids, joined into one", 2)
    trunk = Board.trunk_name(main_root())
    if git("branch", "--show-current") != trunk or not is_main_worktree(root):
        die(f"a {verb} is a commit on {trunk}: run this in the {trunk} checkout", 1)
    if git("status", "--porcelain", "--untracked-files=no", "--", ROADMAP):
        die(f"{ROADMAP} has uncommitted changes: commit or discard them first", 1)
    index = item_index(Snapshot(where="files"))
    olds = []
    for w in words:
        f = index.get(w) or next((str(p.relative_to(root).as_posix()) for d in (STAGING, SPECS.rstrip("/"))
                                  if (root / d).is_dir() for p in sorted((root / d).glob("*.md"))
                                  if item_header(read_text(p, errors="replace"))[0].get("id") == w), "")
        if not f:
            die(f"no item {w} here: name an item's id, from its header, in {STAGING}/ or {SPECS}", 2)
        olds.append((w, f))
    news = []
    for w in into:
        rel = (Path.cwd() / w).resolve().relative_to(root.resolve()).as_posix() if not Path(w).is_absolute() \
            else Path(w).resolve().relative_to(root.resolve()).as_posix()
        if not is_item(rel) or not (root / rel).is_file():
            die(f"{w} is no item file: write each new item in {STAGING}/ or {SPECS} first", 2)
        if rel in {f for _, f in olds}:
            die(f"{w} is an old item: the new ones are new files", 2)
        news.append(rel)
    # Held where this repo plans: its own roadmap, or a pararepo's metarepo's.
    hs = plan_holders(root, trunk)
    if hs is None:
        hs = {h: [w for w, f in olds if git("ls-files", "--", f) and f.startswith(STAGING + "/")]
              for h in unreached_holders(trunk, root)}
    where = sorted({h for w, _ in olds for h, es in hs.items() if w in es})
    if len(where) > 1 and any(not is_spec(f) for f in news):
        # A staged doc has one place in the plan: the new one can't take each old one's place.
        die(f"{', '.join(i for i, _ in olds)} are held by {' and '.join(where)}, and a staged doc has one "
            f"place in the plan: unhold all but one first (`jig roadmap unhold`), or {verb} into a spec", 2)
    key = "split-from" if verb == "split" else "joined-from"
    came = ", ".join(i for i, _ in olds)
    was, phases = [item_header(read_text(root / f))[0] for _, f in olds], plan_phases(root)
    refuse_unsaved([c for c in afters_to_follow(olds, news, ["new"] * len(news)) if c[0] not in news])
    for f in news:
        text = read_text(root / f)
        head = item_header(text)[0]
        on = joined_waits([head, *was], olds, phases)
        # A spec joined into before keeps the ids it came from: the new ones follow, each once.
        updates = {**({"after": ", ".join(on)} if on else {}), key: ", ".join(dict.fromkeys(header_list(head.get(key)) + [i for i, _ in olds]))}
        if not head:
            updates.update(spec_item_defaults(f, text) if is_spec(f) else
                           {"kind": "feature-request", "target": "this", "change": "new",
                            "destination": f"{SPECS}{Path(f).name}", "source": f"{verb} of {came}"})
        if head.get("id") in {i for i, _ in olds}:
            die(f"{f} carries the old item's id {head['id']}: a {verb} writes new items", 2)
        write_text(root / f, with_item_header(text, updates))
    id_items(root, news)
    new_ids = [item_id_of(read_text(root / f)) for f in news]
    raw = read_raw(root / ROADMAP) if (root / ROADMAP).is_file() else ""
    data = roadmap_load(raw) if roadmap_records(raw) else None
    said = []
    held = bool(where)
    if data is not None:
        # Each list that held any old id holds the new ones, once, in the first old one's place,
        # and every wait on an old id waits on each new one: the work is theirs now.
        for old, _ in olds:
            said += follow_ends(data, old, new_ids)
    paths = []
    said += follow_afters(afters_to_follow(olds, news, new_ids), paths)
    for _, f in olds:
        if git("ls-files", "--", f):
            git("rm", "-q", "-f", "--", f, check=True)
            paths.append(f)
        else:
            (root / f).unlink()
    for f in news:
        # A staged item is tracked only while the roadmap holds it, and another repo's roadmap
        # doesn't hold the new ids yet; a spec is always tracked.
        if is_spec(f) or held and data is not None:
            git("add", "-f", "--", f, check=True)
            paths.append(f)
    if held and data is not None:
        write_text(root / ROADMAP, roadmap_dumps(data))
        git("add", "--", ROADMAP, check=True)
        paths.append(ROADMAP)
    if held and data is None:
        said.append(f"held by {', '.join(where)} in {family(root, trunk).meta_name}'s roadmap: stage a `roadmap` file "
                    f"there to put {', '.join(new_ids)} in place of {came}")
    for line in said:
        print(line)
    if not paths:
        print(f"{verb}: {came} → {', '.join(new_ids)}; nothing of it was tracked, so nothing is committed")
        return 0
    body = "\n".join(f"{verb} {Path(f).name} into {', '.join(new_ids)} ({old})" for old, f in olds)
    msg = f"{verb} {came}: into {', '.join(new_ids)}" + f"\n\n{body}"
    p = subprocess.run(["git", "commit", "-q", "-m", msg, "--", *paths], capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        die(f"the commit was refused, and is left staged for you to fix:\n{p.stderr.strip() or p.stdout.strip()}", 1)
    print(f"{verb}: {came} → {', '.join(new_ids)}, committed as {git('rev-parse', '--short', 'HEAD')}")
    return 0


def wait_names(entry: str, items: list[tuple[str, str]], phases) -> str:
    """How an `after:` ENTRY names one of ITEMS, (id, path) each: by its "id", by its "file", or ""."""
    if entry not in phases and entry.rsplit("/", 1)[-1] in {i for i, _ in items}:
        return "id"
    name = Path(entry).name.removesuffix(".md") + ".md"
    return "file" if after_file(entry, phases) and name in {Path(f).name for _, f in items} else ""


def joined_waits(heads: list[dict], items: list[tuple[str, str]], phases) -> list[str]:
    """What an item taking in the work of the items with HEADS waits on: all they did, each once,
    unless one of ITEMS, which are those items."""
    return list(dict.fromkeys(n for h in heads for n in header_list(h.get("after")) if not wait_names(n, items, phases)))


def afters_to_follow(olds: list[tuple[str, str]], news: list[str], new_ids: list[str],
                     carried: "dict | None" = None) -> list[tuple[str, list[str]]]:
    """Each other item whose `after:` names an old item, by its id or its file's name, as (its path,
    the entries it should have): each new one named the same way, as follow_ends does the roadmap's
    waits. CARRIED, where the new one is a spec already there that took the old one in, is the header
    whose waits that spec takes on; it stands in none of the old one's places on the roadmap."""
    out = []
    root = main_root()
    phases = plan_phases(root)
    for p in sorted(p for d in (STAGING, SPECS) for p in (root / d).glob("*.md")):
        rel = p.relative_to(root).as_posix()
        head = item_header(read_text(p))[0]
        was = header_list(head.get("after"))
        if rel in {o for _, o in olds}:
            continue
        if carried is not None and rel in news:
            if (now := joined_waits([head, carried], [*olds, *zip(new_ids, news)], phases)) != was:
                out.append((rel, now))
            continue
        now: list[str] = []
        for n in was:
            at, sep, _ = n.rpartition("/")
            if (by := wait_names(n, olds, phases)) == "id":
                now += new_ids if carried is not None else [f"{at}{sep}{i}" for i in new_ids]
            elif by:
                now += [Path(x).name for x in news]
            else:
                now.append(n)
        now = list(dict.fromkeys(now))
        if now != was:
            out.append((rel, now))
    return out


def refuse_unsaved(changes: list[tuple[str, list[str]]]) -> None:
    """Refuse before CHANGES (afters_to_follow's) go into a commit that names whole files: an
    unrelated edit in one would go in with them."""
    if unsaved := [rel for rel, _ in changes if git("status", "--porcelain", "--untracked-files=no", "--", rel)]:
        die(f"{', '.join(unsaved)} ha{'s' if len(unsaved) == 1 else 've'} uncommitted changes, and this commit would "
            "rewrite the `after:` there: commit or discard them first", 1)


def follow_afters(changes: list[tuple[str, list[str]]], paths: list[str]) -> list[str]:
    """CHANGES (afters_to_follow's) written, an item left with no wait losing its `after:` line. The
    tracked files changed are staged and added to PATHS. Returns what changed."""
    said = []
    for rel, now in changes:
        f = main_root() / rel
        write_text(f, with_item_header(read_text(f), {"after": ", ".join(now) or None}))
        if git("ls-files", "--", rel):
            git("add", "--", rel, check=True)
            paths.append(rel)
        said.append(f"{rel} waits on {', '.join(now) or 'nothing now'}")
    return said
