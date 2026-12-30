"""Grants: the owner's word given in advance, and its limits."""
from __future__ import annotations

import json
import os
import posixpath
import re
import shlex
import subprocess
import sys
from pathlib import Path

from jig.base.paths import CHANGELOG, CONFIG, DECISIONS, DIR, ROADMAP
from jig.base.git import die, git, is_main_worktree, main_root, show_at
from jig.base.files import read_text, write_text
from jig.board.board import Board, config_here
from jig.registry.registry import (
    checkout_of, load_repos, repo_entry, repo_identity, repo_path, unknown_repo, unreadable)
from jig.family.names import names_this_repo
from jig.items.items import is_spec, item_id_of, new_item_id
from jig.roadmap.plan import Snapshot, in_progress
from jig.roadmap.states import roadmap_full
from jig.roadmap.held import message_ends, scope_entries
from jig.rig.rig import rig_state

# The owner's word lent to one node for a bound (rules-workflow.md, Fixed). One file on the trunk
# of the repo where `/jig:grant` ran: its git log is every grant's history, and each covered repo
# reads it there through `jig repos`, so no copy can drift.
GRANT = f"{DIR}/project/grant.json"
GRANT_FORMS = ("jig grant --for <n>m|h|d, --until <ISO time>, --wave <phase>/<scope> or --scope <phase>/<scope>, "
               "with --holder <node> (default hubnode) and --repos <repo>… (default this repo)")
# Set only by `jig grant` for its own commit: the commit hook refuses grant.json in any other.
GRANT_ENV = "JIG_GRANT_COMMIT"


def grant_now():
    import datetime as dt
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def grant_time(text: str):
    """An ISO time as an aware UTC datetime; one with no zone is this machine's local time."""
    import datetime as dt
    try:
        t = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return (t if t.tzinfo else t.astimezone()).astimezone(dt.timezone.utc).replace(microsecond=0)


def grant_iso(t) -> str:
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def grant_trunk(home: Path) -> str:
    return config_here(home).get("trunk") or "main"


def grant_record(home: Path, rev: str = "") -> dict | None:
    """The grant in HOME's trunk (or at REV), or None for none or a file that isn't one."""
    text = show_at(rev or grant_trunk(home), GRANT, home)
    try:
        g = json.loads(text) if text else None
    except ValueError:
        return None
    return g if isinstance(g, dict) and g.get("id") else None


def grant_homes() -> list[Path]:
    """Every checkout a grant may live in: this repo's, then every registered repo's."""
    out = [main_root().resolve()]
    for e in load_repos().values():
        p = checkout_of(e)
        if p.is_dir() and p.resolve() not in out:
            out.append(p.resolve())
    return out


def grant_covers(home: Path, g: dict) -> set[Path]:
    """The checkouts a grant covers: each name it lists, as `jig repos` resolves it, the home's
    own name resolving to the home."""
    own = repo_identity(home) | {home.name}
    out = set()
    for n in g.get("repos") or []:
        if n in own:
            out.add(home)
        elif (p := repo_path(n)) is not None:
            out.add(p.resolve())
    return out


def grant_state(home: Path, g: dict) -> tuple[str, str]:
    """("live", what is left) or ("ended", why), from the record's end, the clock and HOME's board
    alone: never from the model."""
    if g.get("end"):
        return "ended", g["end"].get("reason", "ended")
    b = g.get("bound") or {}
    if b.get("kind") in ("for", "until"):
        until = grant_time(b.get("until", ""))
        if until is None or grant_now() >= until:
            return "ended", "time"
        mins = int((until - grant_now()).total_seconds() // 60)
        return "live", f"until {grant_iso(until)} ({mins // 60}h {mins % 60}m left)"
    trunk = grant_trunk(home)
    if b.get("kind") == "wave":
        left = [s for s in b.get("specs") or [] if show_at(trunk, s, home)]
        return ("live", f"{len(left)} of {len(b.get('specs') or [])} specs left: {', '.join(Path(s).stem for s in left)}") \
            if left else ("ended", "wave done")
    if b.get("kind") == "scope":
        full = roadmap_full(Snapshot(trunk, cwd=home))
        scopes = {s["id"]: s for p in (full[0] if full else []) for s in p["scopes"]}
        sc = scopes.get(b.get("value", ""))
        if sc is None or sc["state"] == "done":
            return "ended", "scope done"
        left = [h["entry"] for h in sc["entries"] if h["state"] not in ("done", "cancelled")]
        return "live", f"{len(left)} entr{'y' if len(left) == 1 else 'ies'} of {b['value']} left"
    return "ended", "ended"


def grant_find(gid: str = "") -> list[tuple[Path, dict]]:
    """(home, record) for each grant on a registered trunk now, or, with GID, that grant at its
    newest version in any home's history."""
    out = []
    for home in grant_homes():
        if not gid:
            if (g := grant_record(home)) is not None:
                out.append((home, g))
            continue
        for c in git("log", "--format=%H", grant_trunk(home), "--", GRANT, cwd=str(home)).splitlines():
            if (g := grant_record(home, c)) is not None and g["id"] == gid:
                out.append((home, g))
                break
    return out


def grant_live_here(here: Path | None = None) -> tuple[Path, dict, str] | None:
    """The live grant covering HERE (this repo by default): (home, record, what is left)."""
    here = (here or main_root()).resolve()
    for home, g in grant_find():
        state, left = grant_state(home, g)
        if state == "live" and here in grant_covers(home, g):
            return home, g, left
    return None


def grant_bound_text(g: dict) -> str:
    b = g.get("bound") or {}
    return f"--{b.get('kind')} {b.get('value')}"


def grant_commit(root: Path, g: dict, subject: str) -> None:
    write_text(root / GRANT, json.dumps(g, indent=2) + "\n")
    git("add", "--", GRANT, check=True, cwd=str(root))
    p = subprocess.run(["git", "commit", "-q", "-m", subject, "--", GRANT], cwd=str(root),
                       env={**os.environ, GRANT_ENV: g["id"]}, capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        die(f"the grant is written and staged but not committed:\n{p.stderr.strip() or p.stdout.strip()}", 1)


def grant_in_trunk(root: Path) -> str:
    """Why this isn't the trunk checkout, clean enough for jig grant's commit, or ""."""
    trunk = Board.trunk_name(root)
    if not is_main_worktree(root) or git("branch", "--show-current") != trunk:
        return f"run it in the {trunk} checkout, on {trunk}: the grant is a commit there"
    if busy := in_progress(root):
        return f"{busy} is in progress here: finish it first"
    if git("status", "--porcelain", "--", GRANT):
        return f"{GRANT} has a change of its own here: only jig grant writes it"
    return ""


def grant_settle(root: Path) -> None:
    """Write the end of this repo's grant once its bound has passed, in the trunk checkout: the
    end and its reason are then in the record, not only in whoever reads it."""
    home = main_root().resolve()
    g = grant_record(home)
    if g is None or g.get("end") or grant_in_trunk(root):
        return
    state, why = grant_state(home, g)
    if state == "ended":
        g["end"] = {"at": grant_iso(grant_now()), "reason": why}
        grant_commit(root, g, f"grant {g['id']}: ended, {why}")
        print(f"grant {g['id']} ended ({why}): the end is committed")


def cmd_grant(root: Path, args) -> int:
    if args.rest:
        die(f"jig reads no bound in words ({' '.join(args.rest)!r}): {GRANT_FORMS}", 2)
    grant_settle(root)
    if args.status:
        found = grant_live_here()
        if not found:
            print("no grant")
            return 1
        home, g, left = found
        print(f"grant {g['id']}: {g['holder']} holds the owner's word, {grant_bound_text(g)}, {left}")
        print(f"  covers: {', '.join(g['repos'])} (recorded in {home.name})")
        print(f"  the owner: \"{g['line']}\"")
        return 0
    if args.end:
        g = grant_record(main_root().resolve())
        if g is not None and not g.get("end"):
            if why := grant_in_trunk(root):
                die(f"the grant isn't ended: {why}")
            g["end"] = {"at": grant_iso(grant_now()), "reason": "ended"}
            grant_commit(root, g, f"grant {g['id']}: ended")
            print(f"grant {g['id']} ended: committed")
            return 0
        if found := grant_live_here():
            die(f"grant {found[1]['id']} is recorded in {found[0]}: run `jig grant --end` in its trunk checkout")
        print("no grant is live here")
        return 0
    if args.review is not None:
        return grant_review(args.review)
    if not (args.for_ or args.until or args.wave or args.scope):
        die(f"no bound: {GRANT_FORMS}", 2)
    return grant_start(root, args)


def grant_start(root: Path, args) -> int:
    if why := grant_in_trunk(root):
        die(why)
    here = main_root().resolve()
    trunk = Board.trunk_name(root)
    bound: dict = {}
    if args.for_:
        m = re.fullmatch(r"(\d+)([mhd])", args.for_)
        if not m or not int(m.group(1)):
            die(f"--for takes minutes, hours or days, as 30m, 4h or 2d: {GRANT_FORMS}", 2)
        secs = int(m.group(1)) * {"m": 60, "h": 3600, "d": 86400}[m.group(2)]
        import datetime as dt
        bound = {"kind": "for", "value": args.for_, "until": grant_iso(grant_now() + dt.timedelta(seconds=secs))}
    elif args.until:
        t = grant_time(args.until)
        if t is None or t <= grant_now():
            die(f"--until takes an ISO time still to come, as 2026-12-18T17:00: {GRANT_FORMS}", 2)
        bound = {"kind": "until", "value": args.until, "until": grant_iso(t)}
    else:
        scope = args.wave or args.scope
        if "/" not in scope or scope_entries(trunk, scope) is None:
            die(f"no scope {scope} in {trunk}'s {ROADMAP}: name it <phase>/<scope>, as `jig roadmap` shows it")
        bound = {"kind": "wave" if args.wave else "scope", "value": scope}
        if args.wave:
            bound["specs"] = grant_wave_specs(root, trunk, scope)
    own = json.loads(read_text(root / CONFIG)).get("name") or here.name
    names, covers, paths = [], {}, set()
    for n in args.repos or [own]:
        if names_this_repo(n, root):
            p, n = here, own
        else:
            p = repo_path(n)
            if p is None or not p.is_dir():
                die(f"can't read {n}: {unknown_repo(n) if p is None else unreadable(repo_entry(n)['path'])}")
            p = p.resolve()
        head = git("rev-parse", "-q", "--verify", f"{grant_trunk(p)}^{{commit}}", cwd=str(p))
        if not head:
            die(f"can't read {n}'s trunk ({grant_trunk(p)}) in {p}")
        names.append(n)
        covers[n] = head
        paths.add(p)
    for home, g in grant_find():
        if grant_state(home, g)[0] == "live" and (both := grant_covers(home, g) & paths):
            die(f"grant {g['id']} is live over {', '.join(sorted(x.name for x in both))} ({g['holder']}, {grant_bound_text(g)}): "
                "one grant at a time per repo; `jig grant --end` ends it")
    words = sys.argv[sys.argv.index("grant") + 1:] if "grant" in sys.argv else []
    g = {"id": new_item_id(), "holder": args.holder, "bound": bound, "repos": names,
         "started": grant_iso(grant_now()), "line": " ".join(["/jig:grant", shlex.join(words)]).strip(),
         "checkpoint": covers}
    if grant_state(here, g)[0] != "live":
        die(f"{bound['value']} has nothing left to do: no grant")
    grant_commit(root, g, f"grant {g['id']}: {g['holder']} holds the owner's word, {grant_bound_text(g)}")
    print(f"grant {g['id']} recorded and committed on {trunk}: {g['holder']} holds the owner's word, "
          f"{grant_bound_text(g)}, {grant_state(here, g)[1]}; never for push, release or publish")
    print(f"  covers: {', '.join(names)}; checkpoint: " + ", ".join(f"{n} {c[:12]}" for n, c in covers.items()))
    print(f"  the owner: \"{g['line']}\"")
    return 0


def grant_wave_specs(root: Path, trunk: str, scope: str) -> list[str]:
    """The wave's specs: those `jig rig --json` lists under `waves` for SCOPE, or, once the wave
    has opened, the open jobs' specs SCOPE holds."""
    board = Board.load(root)
    for w in rig_state(root, board).get("waves", []):
        if w["scope"] == scope:
            return list(w["specs"])
    held = set(scope_entries(trunk, scope) or [])
    specs = sorted({posixpath.normpath(j["spec"]) for j in board.jobs.values()
                    if is_spec(j.get("spec") or "") and item_id_of(show_at(trunk, j["spec"])) in held})
    if not specs:
        die(f"no wave of {scope}: `jig rig` lists none, and no open job builds one of its specs")
    return specs


def grant_review(gid: str) -> int:
    found = grant_find(gid) if gid else sorted(grant_find(), key=lambda x: x[1].get("started", ""))[-1:]
    if not found:
        die(f"no grant {gid}" if gid else "no grant on any registered trunk")
    home, g = found[0]
    state, left = grant_state(home, g)
    print(f"grant {g['id']}: {g['holder']}, {grant_bound_text(g)}, started {g['started']}, "
          + (f"live, {left}" if state == "live" else f"ended ({left})"))
    print(f"  the owner: \"{g['line']}\"")
    for name, since in (g.get("checkpoint") or {}).items():
        p = home if name in repo_identity(home) | {home.name} else repo_path(name)
        if p is None or not p.is_dir():
            print(f"\n{name}: can't read it (`jig repos`)")
            continue
        trunk, at = grant_trunk(p), str(p)
        span = f"{since}..{trunk}"
        print(f"\n{name}, since {since[:12]}:")
        listed = lambda text: "\n".join(f"  {l}" for l in text.splitlines()) or "  none"
        tagged = git("log", "--format=%h %s", "--grep", f"^Grant: {g['id']}$", span, "--", cwd=at)
        print("Commits under the grant:\n" + listed(tagged))
        merges = git("log", "--first-parent", "--merges", "--format=%h %s", span, "--", cwd=at)
        print("Merges:\n" + listed(merges))
        recs = git("diff", "--name-status", since, trunk, "--", DECISIONS, cwd=at)
        print("Decision records added or replaced:\n" + ("\n".join(f"  {l}" for l in recs.splitlines()) or "  none"))
        ended = message_ends(git("log", "--format=%B", span, "--", cwd=at))
        print("Items ended:\n" + ("\n".join(f"  {i}: {how}" for i, how in ended.items()) or "  none"))
        print("Waiting on the owner:")
        up = git("for-each-ref", "--format=%(upstream:short)", f"refs/heads/{trunk}", cwd=at)
        ahead = git("rev-list", "--count", f"{up}..{trunk}", "--", cwd=at) if up else ""
        print(f"  push: {ahead} commit{'s' if ahead != '1' else ''} on {trunk} not pushed" if ahead and ahead != "0"
              else f"  push: nothing waits" if up else f"  push: {trunk} has no upstream")
        log = show_at(trunk, CHANGELOG, at)
        unreleased = re.search(r"(?ms)^## Unreleased\s*\n(.*?)(?=^## |\Z)", log or "")
        print("  release: " + ("owed, CHANGELOG.md's Unreleased holds lines" if unreleased and unreleased.group(1).strip()
                               else "none owed"))
        said = [l[1:].strip() for l in git("diff", "-U0", since, trunk, "--", cwd=at).splitlines()
                if l.startswith("+") and not l.startswith("+++") and "Interpreted:" in l]
        print("  Interpreted lines to confirm:" + ("".join(f"\n    {l}" for l in said) or " none"))
        asks = subprocess.run([sys.executable, f"{DIR}/jig.py", "rig", "--json"], cwd=at, capture_output=True,
                              text=True, encoding="utf-8")
        try:
            waiting = json.loads(asks.stdout).get("waiting_on_you", "?")
        except ValueError:
            waiting = "?"
        print(f"  decisions waiting on the owner (`jig rig` there): {waiting}")
    return 0


def grant_commit_problems(root: Path, board: "Board", text: str) -> list[str]:
    """The commit hook's grant checks: a `Grant: <id>` trailer names a live grant covering this
    repo, and grant.json changes only in jig grant's own commit on trunk."""
    out = []
    here = main_root().resolve()
    for gid in re.findall(r"(?m)^Grant: (\S+)\s*$", text):
        found = grant_find(gid)
        if not found:
            out.append(f"Grant: {gid} names no grant on any registered trunk")
            continue
        home, g = found[0]
        state, why = grant_state(home, g)
        if state != "live":
            out.append(f"Grant: {gid} has ended ({why}): a commit on it needs the owner's word now")
        elif here not in grant_covers(home, g):
            out.append(f"Grant: {gid} doesn't cover this repo (it covers {', '.join(g['repos'])})")
    staged = git("show", f":{GRANT}")
    if staged != show_at("HEAD", GRANT) and (staged != show_at(board.trunk, GRANT) or git("branch", "--show-current") == board.trunk):
        mine = os.environ.get(GRANT_ENV) and is_main_worktree(root) and git("branch", "--show-current") == board.trunk
        if not mine:
            out.append(f"{GRANT} changes only in jig grant's own commit on {board.trunk}: the owner starts a grant "
                       "with /jig:grant, and `jig grant --end` ends one")
    return out
