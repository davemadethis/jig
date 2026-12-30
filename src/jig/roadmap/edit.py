"""Changing the roadmap, and what a roadmap commit is refused for."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

from jig.base.paths import CONFIG, GLOSSARY, ROADMAP, RULES_DIR, SPECS, STAGING
from jig.base.git import (
    at_rev, die, git, in_index, is_main_worktree, main_root, merging_commits, read_raw)
from jig.base.files import read_text, strs, write_text
from jig.board.board import Board, config_of, docs_only, trunk_show
from jig.registry.registry import repo_path
from jig.family.family import load_para, meta_checkout, para_of
from jig.items.items import id_items, is_item, item_id_of
from jig.items.attachments import feedback_dir
from jig.pages.glossary import glossary_problems, glossary_products, term_owners
from jig.roadmap.plan import (
    ENTRY, NO_PHASE, ROADMAP_SEED_DATA, Snapshot, empty_roadmap, entry_path, is_list_heading,
    list_key, meta_names, phase_key, product_of, roadmap_dumps, roadmap_file_problems,
    roadmap_holders, roadmap_list_items, roadmap_load, roadmap_owners, roadmap_phases,
    roadmap_problems, roadmap_raw, roadmap_records, same_roadmap, section_records, type_problems,
    unline, wait_line, wait_problems)
from jig.roadmap.states import Family, family
from jig.roadmap.held import ended_items


def draft_path() -> Path:
    """The draft `jig roadmap draft` writes: under the git common dir, outside every tree, so
    no second copy of the roadmap is ever committed."""
    return Path(git("rev-parse", "--path-format=absolute", "--git-common-dir")) / "jig" / "roadmap-draft.json"


def roadmap_draft(root: Path, trunk: str) -> int:
    """`jig roadmap draft`: trunk's roadmap, as a draft to edit."""
    base = at_rev(trunk, ROADMAP)
    if not base:
        die(f"nothing written: {ROADMAP} isn't on {trunk} yet (above)")
    path = draft_path()
    if path.exists() and not same_roadmap(read_text(path), base):
        die(f"{path} is a draft that differs from the roadmap: `jig roadmap edit` it, or delete it")
    path.parent.mkdir(parents=True, exist_ok=True)
    write_text(path, roadmap_dumps(roadmap_records(base) or ROADMAP_SEED_DATA))
    print(f"wrote {path}")
    print("edit it, then `jig roadmap edit`")
    return 0


def hold_word(root: Path, word: str, take: bool, said: list[str]) -> tuple[str, str]:
    """An entry as a person may type it, an id or an item's file, as (its id, its file from ROOT, or
    "" where none is here). Holding a staged file with no id (one a chat wrote) gives it one first.
    A report waiting beside the repos list is copied in."""
    w = word.strip()
    if ENTRY.fullmatch(w):
        return w, entry_path(w)
    name = Path(w).name
    if not name.endswith(".md"):
        die(f"{word!r} is no entry: an entry is an item's id (a ULID) or its file, "
            f"in {STAGING}/ or {SPECS}", 2)
    spec = w.startswith(SPECS) or (not w.startswith(STAGING) and (root / SPECS / name).is_file())
    f = f"{SPECS}{name}" if spec else f"{STAGING}/{name}"
    if take and not spec and not (root / f).is_file():
        waiting = feedback_dir() / name
        if not waiting.is_file():
            die(f"no {name} in {STAGING}/ or {feedback_dir().as_posix()}")
        (root / STAGING).mkdir(parents=True, exist_ok=True)
        shutil.copy2(waiting, root / f)
        waiting.unlink()
        said.append(f"{name} copied from {feedback_dir().as_posix()}")
    if not (root / f).is_file():
        die(f"no {f}")
    if take:
        for _, new in id_items(root, [f]):
            said.append(f"gave {name} the id {new}")
    return item_id_of(read_text(root / f, errors="replace")), f


def held_where(raw: str, entry: str) -> list[str]:
    """Each holder of ENTRY in roadmap RAW: a scope's id or a No phase list's key."""
    return [h for h, es in roadmap_holders(raw).items() if entry in es]


def roadmap_hold(root: Path, fam: "Family", trunk: str, words: list[str], take: bool) -> int:
    """`jig roadmap hold|unhold <holder> <entry>…`: put entries in a scope's or a No phase
    list's order, or take them out, in the trunk checkout's roadmap, by id. Holding a staged doc
    gives it an id if it has none and tracks it where it is (`git add -f`); a report waiting beside the repos list is
    copied in first. Letting go untracks a staged doc and leaves the file. Nothing is committed: a roadmap change is the owner's, on trunk."""
    verb = "hold" if take else "unhold"
    if len(words) < 2:
        die(f"jig roadmap {verb} <phase>/<scope> | \"{NO_PHASE}\" <entry>…", 2)
    here = Path(git("rev-parse", "--show-toplevel") or ".")
    if git("branch", "--show-current") != trunk or not is_main_worktree(here):
        die(f"{verb} in the {trunk} checkout: R5 keeps {ROADMAP} on {trunk}")
    path = root / ROADMAP
    raw = read_raw(path) if path.is_file() else ""
    data = roadmap_load(raw)
    if data is None:
        die(f"{ROADMAP} is not a JSON object: fix it first")
    holder = words[0]
    holders = roadmap_holders(raw)
    board = Board.load(root)
    if holder not in holders:
        die(f"the roadmap has no {holder}: a holder is <phase>/<scope>, or {NO_PHASE} "
            f"(<Product> {NO_PHASE} for a product's list)")
    said: list[str] = []
    entries = [hold_word(root, w, take, said) for w in words[1:]]
    ended = ended_items(Snapshot(trunk), board) if take else {}
    for e, f in entries:
        staged = f.startswith(f"{STAGING}/")
        where = held_where(roadmap_dumps(data), e)
        # Held in No phase and now in a scope: the entry moves there, placed (rig's question).
        is_scope = holder in {f"{phase_key(p)}/{x.get('id')}" for p in data.get("phases") or []
                              for x in p.get("scopes") or [] if isinstance(x, dict)}
        moving = [w for w in where if is_list_heading(w)] if take and is_scope else []
        if take:
            if holder in where:
                die(f"{holder} holds {e} already")
            if staged and set(where) - set(moving):
                die(f"{e} is held by {', '.join(where)} already: a staged doc has one place in the plan")
            # In a family, an item not here may be another repo's, on its own trunk.
            if not f and e not in ended and fam.kind == "own":
                die(f"no item on {trunk} carries {e}, and nothing ended it: hold an item {trunk} has")
        elif holder not in where:
            die(f"{holder} doesn't hold {e}" + (f": {', '.join(where)} does" if where else ""))
        else:
            # A wait on the entry goes with it, as `jig staging drop` takes a dropped doc's waits:
            # each named, so the change says what it let go.
            gone = f"{holder}/{e}"
            for who, rec in [(f"phase {phase_key(p)}", p) for p in data.get("phases") or [] if isinstance(p, dict)] + \
                    [(f"{phase_key(p)}/{x.get('id')}", x) for p in data.get("phases") or [] if isinstance(p, dict)
                     for x in p.get("scopes") or [] if isinstance(x, dict)]:
                for k in ("after", "needed_by"):
                    if gone in strs(rec.get(k)):
                        rec[k] = [r for r in rec[k] if r != gone]
                        if not rec[k]:
                            rec.pop(k)
                        said.append(f"dropped {who}'s {'wait' if k == 'after' else 'needed-by'} on {gone}")
        if moving:
            data["no_phase"] = [r for r in data.get("no_phase") or [] if not (
                isinstance(r, dict) and r.get("entry") == e and list_key(str(r.get("product") or "")) in moving)]
            # A wait on the entry follows it, still on the entry alone: done when it is.
            refs = {f"{w}/{e}": f"{holder}/{e}" for w in moving}
            followed = 0
            for rec in [p for p in data.get("phases") or [] if isinstance(p, dict)] + \
                    [x for p in data.get("phases") or [] if isinstance(p, dict) for x in p.get("scopes") or []
                     if isinstance(x, dict)]:
                for k in ("after", "needed_by"):
                    if isinstance(rec.get(k), list):
                        followed += sum(r in refs for r in rec[k])
                        rec[k] = [refs.get(r, r) for r in rec[k]]
            said.append(f"moved {e} from {', '.join(moving)}"
                        + (f", {followed} wait{'s' if followed > 1 else ''} on it now naming {holder}/{e}" if followed else ""))
        if is_scope:
            for p in data["phases"]:
                for sc in p.get("scopes") or []:
                    if f"{phase_key(p)}/{sc.get('id')}" == holder:
                        hs = [x for x in sc.get("entries") or [] if x != e] + ([e] if take else [])
                        # A wait the scope, or its phase, had on the entry is now a wait on its
                        # own work: the entry goes first in its `entries` instead, and the wait goes.
                        own = f"{holder}/{e}"
                        selfwait = [rec for rec in (sc, p) for k in ("after", "needed_by")
                                    if take and own in strs(rec.get(k))]
                        for rec in (sc, p):
                            for k in ("after", "needed_by"):
                                if take and own in strs(rec.get(k)):
                                    rec[k] = [r for r in rec[k] if r != own]
                                    if not rec[k]:
                                        rec.pop(k)
                        if selfwait:
                            hs = [e] + [x for x in hs if x != e]
                            said.append(f"{holder} waited on {e}, now its own: dropped that wait, "
                                        f"{e} first in {holder}'s entries")
                        if hs:
                            sc["entries"] = hs
                        else:
                            sc.pop("entries", None)
        else:
            product = holder.removesuffix(NO_PHASE).strip()
            data.setdefault("no_phase", [])
            data["no_phase"] = [r for r in data["no_phase"] if not (isinstance(r, dict) and r.get("entry") == e)]
            if take:
                data["no_phase"].append({"entry": e, **({"product": product} if product else {})})
        if staged:
            # A doc's attachments folder is tracked and let go with it.
            fs = [f] + ([f.removesuffix(".md")] if (root / f.removesuffix(".md")).is_dir() else [])
            if take:
                git("add", "-f", "--", *fs, check=True)
            elif git("ls-files", "--", *fs):
                git("rm", "-r", "-q", "--cached", "--", *[x for x in fs if git("ls-files", "--", x)], check=True)
        elif f and take and not git("ls-files", "--", f):
            git("add", "--", f, check=True)
        said.append(f"{'held' if take else 'let go'} {e} {'in' if take else 'from'} {holder}")
    write_text(path, roadmap_dumps(data))
    git("add", "--", ROADMAP, check=True)
    for x in said:
        print(x)
    print(f"staged {ROADMAP} and what it holds: commit it on {trunk} on the owner's yes")
    return 0


def roadmap_changes(old: str, new: str) -> list[str]:
    """What an edit from roadmap OLD to NEW changes, a line each: every entry added to a holder or
    removed from one, and every phase and No phase list whose records differ."""
    was, now = ([(e, h) for h, es in roadmap_holders(raw).items() for e in es] for raw in (old, new))
    out = [f"added {e} ({h})" for e, h in now if (e, h) not in was]
    out += [f"removed {e} ({h})" for e, h in was if (e, h) not in now]
    a, b = dict(section_records(old)), dict(section_records(new))
    return out + [f"{'changed' if k in a and k in b else 'removed' if k in a else 'added'} {k or 'products'}"
                  for k in dict.fromkeys([*a, *b]) if a.get(k) != b.get(k)]


def roadmap_edit(root: Path, fam: "Family", trunk: str, file: str) -> int:
    """`jig roadmap edit [<file>]`: check a draft and write it to trunk's checkout. Nothing is
    written while anything is refused."""
    draft = Path(file) if file else draft_path()
    if not draft.is_file():
        die(f"no draft at {draft}: `jig roadmap draft` writes one")
    new = read_text(draft)
    if shape := roadmap_file_problems(new, fam.owners, fam.glossary_name):
        for x in shape:
            print(f"{draft}: {x}")
        print("nothing written")
        return 1
    base = at_rev(trunk, ROADMAP)
    if not base:
        die(f"nothing written: {ROADMAP} isn't on {trunk} yet (above)")
    here = Path(git("rev-parse", "--show-toplevel") or ".")
    if git("branch", "--show-current") != trunk or not is_main_worktree(here):
        die(f"edit the roadmap in the {trunk} checkout: R5 keeps {ROADMAP} on {trunk}")
    if (root / ROADMAP).exists() and not same_roadmap(read_text((root / ROADMAP)), base):
        die(f"{ROADMAP} in the {trunk} checkout differs from {trunk}'s: commit or discard it first, "
            "so nothing uncommitted is overwritten")
    # An item's `after:` naming what the draft renames changes in the same commit, so it is read as
    # the checkout has it.
    if out := roadmap_problems(new, fam, trunk, Snapshot(where="files")):
        for x in out:
            print(f"{draft}: {unline(x)}" if not x.startswith(ROADMAP) else x)
        print("nothing written")
        return 1
    write_text(root / ROADMAP, roadmap_dumps(roadmap_records(new)))
    draft.unlink()
    for x in roadmap_changes(base, new):
        print(x)
    print(f"wrote {ROADMAP}: commit it on {trunk} on the owner's yes")
    return 0


def leaves_own_roadmap(para: dict) -> list[str]:
    """The pararepo's commit removing its own roadmap, once its phases and lists are the
    metarepo's, read on its trunk."""
    if empty_roadmap(at_rev(Board.trunk_name(main_root()), ROADMAP)):
        # The empty structure an init wrote before the config named a docs-only head: it holds nothing.
        return []
    loc = meta_checkout(main_root(), para)
    if loc is None:
        print(f"jig: warning: {para.get('metarepo', 'the metarepo')} isn't reachable here (`jig repos`), so "
              f"that its phases are there passes unchecked", file=sys.stderr)
        return []
    text = trunk_show(loc, ROADMAP) or ""
    owners = term_owners(trunk_show(loc, GLOSSARY) or "", meta_names(loc, para.get("metarepo", "")))
    here = main_root().resolve()
    heads = [p["name"] for p in roadmap_phases(text)] + [i["list"].removesuffix(" " + NO_PHASE)
                                                       for i in roadmap_list_items(text)]
    mine = {pr for pr in {product_of(h, owners) for h in heads} - {""}
            if (o := owners[pr]) and (l := repo_path(o)) is not None and l.resolve() == here}
    if not mine:
        return [f"{ROADMAP}: this commit removes it, but {para['metarepo']}'s roadmap holds none of this repo's "
                f"products yet, so its phases would be on no trunk: stage a file there first that names the product "
                f"in its glossary with its `Repo:` line, and one that adds its phases to its roadmap"]
    return []


def roadmap_rules(board: "Board", branch: str, staged: bool, paths: list[str],
                  guarded: list[str]) -> list[str]:
    """The roadmap's own shape on trunk, and a pararepo's roadmap staying its metarepo's."""
    trunk = board.trunk
    on_trunk = branch == trunk
    old = at_rev(trunk, ROADMAP)
    fam = family(main_root(), trunk)
    conf = config_of(in_index(CONFIG, staged)) if on_trunk and CONFIG in paths else {}
    if docs_only(conf) and fam.kind != "meta":
        # The commit that makes a repo docs-only is judged by the config it leaves, as entries_rules
        # judges it. Read for this commit alone: every other reader of `family` means trunk's.
        fam = Family(main_root(), trunk, conf)
        fam.owners = term_owners(in_index(GLOSSARY, staged))
    out: list[str] = []
    adds = on_trunk and bool(in_index(ROADMAP, staged))
    if fam.reads_meta and adds and fam.meta_loc is not None:
        # The family has one roadmap: another here would be a second copy to drift.
        return [f"{ROADMAP}: this repo plans from {fam.meta_name}'s roadmap, its family's one: stage a "
                "`roadmap` file there, never a roadmap of its own"]
    removed = on_trunk and old and not in_index(ROADMAP, staged)
    para = (load_para(trunk) or para_of(config_of(in_index(CONFIG, staged)))) if removed else None
    if para is not None:
        return leaves_own_roadmap(para)
    if removed and fam.kind == "meta" and empty_roadmap(old):
        # A family whose repos each keep their own roadmap has none in its metarepo.
        return []
    if removed:
        # A pararepo's removal is moving in, judged above; anywhere else work left for later
        # would have no home again.
        return [f"{ROADMAP}: this commit removes it, and the work it plans would have no home "
                f"({RULES_DIR}/rules-roadmap.md, Roadmap): change it, don't remove it"]
    written = {p for p in guarded if is_item(p) and in_index(p, staged)} if on_trunk else set()
    here = Snapshot(where="index" if staged else "files")
    if fam.reads_meta and not old and not adds:
        # The roadmap is the metarepo's, read live from its trunk: no release carries it. This
        # repo's items wait on it all the same.
        if written and fam.meta_loc is not None:
            out += [wait_line(x) for x in wait_problems(fam.text, fam, here, trunk, written)]
        return out
    text = in_index(ROADMAP, staged) if on_trunk else old
    if not text and not old:
        return out
    if on_trunk and (ROADMAP in paths or GLOSSARY in guarded):
        # Products are a metarepo's (Family reads them only there), so elsewhere a product is
        # refused as jig roadmap reports it, never committed for the readers to miss.
        shape = roadmap_file_problems(roadmap_raw(staged=staged) if staged else roadmap_raw(cwd=Path(".")),
                                      roadmap_owners(fam, in_index(GLOSSARY, staged)))
        if shape:
            return shape
    if on_trunk and ROADMAP in paths:
        problems: list[str] = []
        parsed = roadmap_phases(text, problems)
        roadmap_list_items(text, problems)
        problems += wait_problems(text, fam, here, trunk)
        problems += type_problems(parsed, fam.owners, fam.phase_terms(in_index(GLOSSARY, staged)))
        out += [wait_line(x) for x in problems]
    elif written:
        out += [wait_line(x) for x in wait_problems(text, fam, here, trunk, written)]
    return out


def glossary_rules(meta: bool, staged: bool) -> list[str]:
    """The glossary's one form, for a commit changing it: each problem glossary_problems finds
    that no side had (HEAD, and every commit a merge brings in), so an older glossary stays
    editable until its rebuild; and each product a side had that the roadmap includes or names
    and the commit's glossary drops, which would leave the roadmap naming no product."""
    now_text = in_index(GLOSSARY, staged) or ""
    sides = [("HEAD", "HEAD")] + [(c, f"the merged {git('name-rev', '--name-only', '--always', c) or c[:12]}")
                                  for c in merging_commits()]
    was = {rev: at_rev(rev, GLOSSARY) or "" for rev, _ in sides}
    # A side with no glossary had no problems: one created in this commit answers for all of its own.
    had = {k for t in was.values() if t for k, _ in glossary_problems(t, meta)}
    # No glossary is no form problem: a repo with none, or a commit removing it, adds none.
    out = [f"{GLOSSARY}: {p}" for k, p in glossary_problems(now_text, meta) if k not in had] if now_text else []
    now = set(glossary_products(now_text))
    road = in_index(ROADMAP, staged) or ""
    included = set((roadmap_records(road) or {}).get("products") or [])
    heads = roadmap_headings(road)
    for rev, side in sides:
        for product in sorted(set(glossary_products(was[rev])) - now):
            using = [h for h in heads if product_of(list_base(h), {product: ""})]
            if product in included or using:
                out.append(f"{GLOSSARY}: product {product} is gone, though {side} has it, and {ROADMAP} "
                           + (f"includes it" if product in included else
                              f"heads {', '.join(using)} with it")
                           + ": keep it, with its `Repo:` and `Kind:` lines, or change the roadmap in this commit")
    return list(dict.fromkeys(out))


def roadmap_headings(raw: str) -> list[str]:
    """Every section key of the roadmap file RAW, phases and lists alike, in order."""
    return [h for h, _ in section_records(raw) if h]


def list_base(heading: str) -> str:
    """A heading without the ` No phase` a product's list adds; `No phase` itself as it is."""
    return heading[:-len(NO_PHASE)].rstrip() if is_list_heading(heading) and \
        heading.strip().lower() != NO_PHASE.lower() else heading


def follow_ends(data: dict, old: str, new_ids: list[str]) -> list[str]:
    """OLD's place in DATA's `entries` and No phase lists given to NEW_IDS, and each wait on it made a
    wait on each of them. Returns what changed."""
    said = []
    for p in data.get("phases") or []:
        for sc in p.get("scopes") or [] if isinstance(p, dict) else []:
            if isinstance(sc, dict) and old in (sc.get("entries") or []):
                hs = []
                for x in sc["entries"]:
                    hs += [y for y in new_ids if y not in hs and y not in sc["entries"]] if x == old else [x]
                if hs:
                    sc["entries"] = hs
                else:
                    sc.pop("entries")
                said.append(f"{phase_key(p)}/{sc.get('id')} holds {', '.join(new_ids) or 'nothing'} for {old}")
    if isinstance(data.get("no_phase"), list):
        rows = []
        for r in data["no_phase"]:
            if isinstance(r, dict) and r.get("entry") == old:
                rows += [dict(r, entry=y) for y in new_ids
                         if not any(isinstance(z, dict) and z.get("entry") == y for z in rows)]
                said.append(f"{list_key(str(r.get('product') or ''))} holds {', '.join(new_ids) or 'nothing'} for {old}")
            else:
                rows.append(r)
        data["no_phase"] = rows
    for rec in [p for p in data.get("phases") or [] if isinstance(p, dict)] + \
            [sc for p in data.get("phases") or [] if isinstance(p, dict) for sc in p.get("scopes") or [] if isinstance(sc, dict)]:
        for k in ("after", "needed_by"):
            if isinstance(rec.get(k), list) and any(r.split("/")[-1] == old for r in rec[k]):
                out = []
                for r in rec[k]:
                    if r.split("/")[-1] == old:
                        base = r.rsplit("/", 1)[0]
                        out += [f"{base}/{y}" for y in new_ids if f"{base}/{y}" not in out]
                    elif r not in out:
                        out.append(r)
                if out:
                    rec[k] = out
                else:
                    rec.pop(k)
                said.append(f"a wait on {old} now waits on {', '.join(new_ids)}" if new_ids else f"a wait on {old} went with it")
    return said
