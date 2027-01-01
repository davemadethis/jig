"""jig - parallel jobs on one repository.

Git hooks execute TRUNK's copy of this file, so a branch cannot weaken the
rules it is judged by. Stdlib only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from jig.base.paths import CHECK, CITES, CONFIG, IDEAS, NO_CHECK
from jig.base.git import die, git, main_root, repo_root
from jig.board.board import Board, KIND_NAMES, STATES, VISIBILITIES
from jig.board.map import SYSTEMS
from jig.registry.names import repo_token, token_key
from jig.registry.registry import (
    board_follows, checkout_of, declared, host_path, is_checkout, load_repos, path_map, print_path_map,
    refuse_own_names, refuse_taken, repo_matches, repo_names, repo_path, repos_alias, repos_file, repos_which,
    save_repos, shown_path, stored_path, unknown_repo, warn_near_duplicates)
from jig.family.family import (
    family_heads, family_line, family_record, kind_of, links_of, listed_config)
from jig.family.names import with_names
from jig.family.delegate import cmd_delegate
from jig.items.attachments import feedback_dir
from jig.workflows.roles import cmd_flows, cmd_roles, setting_pair
from jig.systems.owners import cmd_systems
from jig.systems.forms import load_genres
from jig.pages.glossary import PRODUCT_KINDS, cmd_glossary_term
from jig.pages.tuneup import tuneup_advisory, tuneup_line
from jig.roadmap.show import ROADMAP_FILTERS, SHOW_WIDTH, cmd_roadmap
from jig.decisions.ledgers import cmd_ideas
from jig.decisions.reading import cmd_reading_list
from jig.decisions.records import cmd_decision
from jig.cites.cites import cites_report, cmd_cites
from jig.cites.links import cmd_links, links_line, links_report
from jig.messages.inbox import NEEDS, cmd_inbox, cmd_inbox_check, cmd_send, cmd_watch
from jig.staging.items import cmd_item
from jig.staging.staging import cmd_stage, cmd_staging, cmd_staging_check
from jig.privacy.search import cmd_identity, cmd_privacy, no_key_hint, staged_finds
from jig.data.data import cmd_schema
from jig.designers.designers import (
    cmd_designer, cmd_sketcher, designer_label, designer_pointers, designer_sharers,
    shared_folder_way_out)
from jig.reviews.sync import cmd_sync
from jig.reviews.handoff import cmd_handoff, handoff_notes
from jig.reviews.checkouts import cmd_checkout, gate_scratch, remove_gate_scratch
from jig.reviews.checks import check_lines, cmd_checked
from jig.reviews.runs import cmd_queue
from jig.reviews.runners import cmd_check
from jig.reviews.steps import cmd_next, cmd_reviewed
from jig.reviews.gate import cmd_gate
from jig.export.export import cmd_export, gate_exports
from jig.rig.wave import cmd_wave
from jig.rig.rig import cmd_rig
from jig.rig.envelope import envelope
from jig.grants.grants import cmd_grant
from jig.jobs.numbers import cmd_reserve, next_number
from jig.jobs.merge import cmd_merge
from jig.jobs.open import cmd_mark, cmd_open, cmd_share, job_scope_said, opened, other_worktrees
from jig.release.release import cmd_release
from jig.hooks.rules import cmd_rules
from jig.hooks.install import cmd_install_hooks
from jig.hooks.run import cmd_hook
from jig.survey.survey import cmd_survey
from jig.update.update import cmd_init, cmd_update


def interop(root: Path, cmd: str, state: dict | None) -> dict:
    """What CMD's `--json` carries for any flavor beside its own fields: the envelope, and on the
    roadmap each row of the cites file with its state."""
    out = envelope(root, Board.load(root), state)
    if cmd == "roadmap":
        out["cites"] = [{"cite": r.row["cite"], "state": "ok" if r.state == "unchanged" else r.state}
                        for r in cites_report(root)[1]]
    return out


def cmd_status(root: Path, args) -> int:
    board = Board.load(root)
    trunk = board.trunk
    if args.json:
        jobs = {n: {**j, "branch": board.branch(n), "worktree": board.worktree(n), "opened": opened(board, n)}
                for n, j in board.jobs.items()}
        print(json.dumps({**args.envelope(), "trunk": trunk, "jobs": jobs}, indent=2))
        return 0
    if line := links_line(links_report(root, board)):
        print(line)
    # On a job's branch, that job's manifest next: what a subnode checks in with.
    name, job = board.job_for_branch(git("branch", "--show-current"))
    if name:
        print(json.dumps({name: {**job, "branch": board.branch(name), "worktree": board.worktree(name),
                                 "opened": opened(board, name)}}, indent=2))
    if line := family_line(family_record(root)):
        print(with_names(line))
    if line := tuneup_line(tuneup_advisory(root, board)):
        print(line)
    if not board.jobs:
        print("no jobs open")
    else:
        print(f"trunk: {trunk}")
    for name, l in board.jobs.items():
        br = board.branch(name)
        behind = git("rev-list", "--count", f"{br}..{trunk}") or "?"
        wt = main_root() / board.worktree(name)
        dirty = ""
        if wt.exists():
            dirty = " dirty" if git("status", "--porcelain", cwd=str(wt)) else " clean"
        notes = handoff_notes(br, name)
        print(f"  {name:<20} {l.get('state',''):<9} behind:{behind}{dirty}"
              f"  handoffs:{len(notes)}  after:{','.join(l.get('after',[])) or '-'}"
              + job_scope_said(board, name, l))
    for line in other_worktrees(board):
        print(line)
    for k, v in (board.data.get("reserve") or {}).items():
        if isinstance(v, dict) and v.get("pattern"):
            print(f"reserve {k}: next free {next_number(board, k, v)}")
    # What a complete check costs here, so a plan for parallel jobs knows its price.
    if not (root / CHECK).is_file():
        print(NO_CHECK)
    else:
        for line in check_lines(board):
            print(line)
    return 0


def gate_with_exports(root: Path, args) -> int:
    """`jig gate`, and once it passes, the check of each export the job changed. Here, since the
    export system is built on the reviews' and neither may call the other back."""
    if rc := cmd_gate(root, args):
        return rc
    name = args.name or git("branch", "--show-current") or Board.load(root).trunk
    if gate_exports(main_root() / gate_scratch(name)):
        remove_gate_scratch(name, f"`jig gate {name}`")
        print(f"{name} is not gated, and its checkout is removed: the job fixes this and hands off again", file=sys.stderr)
        return 1
    return 0


def cmd_repos(root: Path, args) -> int:
    repos = load_repos()
    here = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir") or ".").parent \
        if git("rev-parse", "--git-dir") else Path.cwd()
    here = here.resolve()
    mine = [n for n, e in repos.items() if checkout_of(e).resolve() == here]
    # An unreadable checkout's kind isn't known: with no config to read it would look like an orthorepo.
    # Nor is one's with two dotfolders.
    kind = lambda e, conf, wrong: "?" if not os.path.isdir(checkout_of(e)) or wrong and not conf else kind_of(conf)
    if args.action == "add":
        if path_map() and not repos_file().exists():
            die(f"refused: JIG_PATHS is set and there is no list at {repos_file().as_posix()}, so this would start a "
                "second one: set JIG_CONFIG to where this host keeps the owner's repos.json", 2)
        # add <name> <path> names a checkout; add [<path>] [--name N] lets it name itself.
        if args.kind and args.path:
            name, path = args.kind, host_path(args.path).resolve()
        elif args.kind in (*KIND_NAMES, "repo"):
            die(f"usage: jig repos add [<path>] [--name N], or add <name> <path>: what a repo is, "
                f"its {CONFIG} says", 2)
        else:
            path = host_path(args.kind).resolve() if args.kind else here
            name = args.name
        conf, wrong = declared(path)
        name = name or conf.get("name") or path.name
        if wrong:
            die(f"refused: {path.as_posix()} can't be added:\n  " + "\n  ".join(wrong), 2)
        kept: dict = {}
        for old in [n for n, e in repos.items() if n != name and is_checkout(e, path)]:
            kept.update(repos.pop(old))             # one entry per checkout; re-adding replaces
        # add <path> must not take a name that lists another checkout; add <name> <path>
        # re-points it on purpose
        if not args.path and name in repos and not is_checkout(repos[name], path):
            die(f"{name} already names {repos[name]['path']}: pick another --name, or rename that one", 2)
        refuse_taken(repos, name, name)
        refuse_own_names(repos, path, name)
        # Its aliases and designer folder stay with the checkout: a name re-pointed from another
        # checkout brings none of that one's.
        own = repos.get(name) if name in repos and is_checkout(repos[name], path) else {}
        # Written with "/" on every OS: the list is the person's, read and copied between machines.
        repos[name] = {**kept, **(own or {}), "path": stored_path(path)}
        save_repos(repos)
        print(f"{name} ({kind(repos[name], conf, wrong)}) → {shown_path(repos[name]['path'])}")
        if getattr(args, "follow", True):
            board_follows(repos, name)
        warn_near_duplicates(repos, name)
        return 0
    if args.action == "rename":
        # rename <new> renames this folder's entry; rename <old> <new> any entry
        if not args.kind:
            die("usage: jig repos rename <new>  (this folder), or rename <old> <new>", 2)
        old, new = (args.kind, args.path) if args.path else (mine[0] if mine else None, args.kind)
        if not new or not old or old not in repos:
            die("this folder isn't registered: jig repos add" if not old
                else f"no repo named {old}", 2)
        if new in repos and new != old:
            die(f"{new} already names {repos[new]['path']}", 2)
        refuse_taken(repos, new, old)
        refuse_own_names(repos, checkout_of(repos[old]), old)
        repos[new] = repos.pop(old)
        save_repos(repos)
        print(f"{old} is now {new} → {repos[new]['path']}")
        board_follows(repos, new, old)
        warn_near_duplicates(repos, new)
        return 0
    if args.action == "remove":
        if not args.kind:
            die("usage: jig repos remove <name>", 2)
        found = repo_matches(args.kind)
        if len(found) != 1:
            die(unknown_repo(args.kind), 2)
        name = found[0]
        e = repos.pop(name)
        save_repos(repos)
        print(f"removed {name} ({e['path']})")
        return 0
    if args.action == "alias":
        return repos_alias(repos, args)
    if args.action == "which":
        return repos_which(args.kind)
    print_path_map()
    for name, e in sorted(repos.items()):
        conf, wrong = declared(checkout_of(e))
        print(f"  {name:<24} {kind(e, conf, wrong):<5} {shown_path(e['path'])}{'   ← here' if name in mine else ''}")
        if conf.get("flavor"):
            print(f"  {'':<24} flavor: {conf['flavor']}")
        for w in wrong:
            print(f"  {'':<24} refused: {w}")
        if not conf and not wrong and checkout_of(e).is_dir():
            print(f"  {'':<24} in no family: no jig here, run its init")
        if repo_names(e):
            print(f"  {'':<24} aliases: {', '.join(sorted(repo_names(e)))}")
        if tok := repo_token(name):
            print(f"  {'':<24} token: {tok}")
        for _, p, f in designer_pointers({name: e}):
            shared = designer_sharers(repos, name, p, host_path(f))
            print(f"  {'':<24} designer{f' for {p}' if p else ''}: {shown_path(f)}"
                  + (f"   ← shares its folder with {', '.join(designer_label(*o) for o in shared)}: "
                     + shared_folder_way_out(name, p, shared[0]) if shared else ""))
    families: dict[str, list[str]] = {}
    for name, head in sorted(family_heads().items()):
        families.setdefault(head, []).append(name)
    for head, names in sorted(families.items()):
        fam = links_of(listed_config(head) or {}).family
        if fam or names != [head]:
            unread = head in repos and not os.path.isdir(checkout_of(repos[head]))
            print(f"family {fam or ('(name unreadable here)' if unread else '(no name)')}: head {head}{'' if head in repos else ' (not on this machine)'}, "
                  f"members {', '.join(n for n in names if n != head) or 'none'}")
    if not repos:
        print(f"no repos in {repos_file().as_posix()}: jig repos add")
    elif not token_key():
        print(no_key_hint([{"new": "its token"}]), end="")
    # /jig:introduce keeps each session's introductions here: session ids are this machine's and
    # private, so they sit beside the list, never in a repo, and the skill reads the path here.
    print(f"introductions: {(repos_file().parent / 'introductions.json').as_posix()}")
    warn_near_duplicates(repos)
    # The same lookup staging and forwarding use, so an alias for the jig repo counts too.
    if repo_path("jig") is None:
        print(f"tool reports wait in {feedback_dir().as_posix()} while the jig repo isn't registered")
    return 0


def main(argv: list[str] | None = None) -> int:
    # The console's encoding, not the file's: on Windows a pipe or a console takes the code page,
    # which has no → or ⇢, and the first line holding one would crash. errors="replace" so a
    # character a stream still can't carry never stops a command. Output ends its lines with \n,
    # as on a Mac: Windows' default writes \r\n, and `jig roadmap show > chart.txt` would differ.
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace",
                               **({} if stream is sys.stdin else {"newline": "\n"}))
    # What jig starts (a queued command, the repo's scripts) runs the Python running jig, with no
    # lookup: on Windows a bare python3 may be the Store's stub.
    os.environ["JIG_PYTHON"] = Path(sys.executable).as_posix()
    ap = argparse.ArgumentParser(prog="jig", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    i = sub.add_parser("init", help="create the board and install hooks")
    i.add_argument("--trunk", default="main")
    i.add_argument("--visibility", choices=VISIBILITIES,
                   help="the repo's visibility, public or private: required when init writes a new config")
    i.add_argument("--replace", action="store_true", help="see install-hooks --replace")
    i.add_argument("--no-hooks", action="store_true",
                   help="write the board only; `jig install-hooks` cuts over later")
    ih = sub.add_parser("install-hooks", help="(re)write the git hooks")
    ih.add_argument("--replace", action="store_true",
                    help="remove a predecessor's hooks instead of chaining them as .local")
    st = sub.add_parser("status", help="jobs, states, how far behind trunk")
    st.add_argument("--json", action="store_true", help="the open jobs as JSON")

    o = sub.add_parser("open", help="hubnode: open a job")
    o.add_argument("name", nargs="+", help="the job's name; with --dry-run, one or more specs")
    o.add_argument("--dry-run", action="store_true",
                   help="print what would collide if each named spec opened as a job, and open nothing")
    o.add_argument("--spec", default="", help="the job's spec: a path, or a line")
    o.add_argument("--branch")
    o.add_argument("--owns", nargs="*")
    o.add_argument("--shares", nargs="*")
    o.add_argument("--after", nargs="*")
    o.add_argument("--reserve", nargs="*",
                   help="counter names to allocate (schema), or name=value a branch already holds")
    o.add_argument("--worktree", help="adopting: where the branch is already checked out")
    o.add_argument("--state", choices=STATES, help="adopting: its state (default building)")
    o.add_argument("--draft", action="store_true",
                   help="a job that writes a spec and builds nothing: read, then merged with no note, gate or check")
    o.add_argument("--allow-frozen", action="append", metavar="'<system>: <words>'",
                   help="let the job change this frozen system, quoting the owner's words; once per system")
    co = sub.add_parser("checkout", help="hubnode: make a role's checkout (a review, a check, a publish); the command that records its work removes it")
    co.add_argument("kind", choices=["review", "check", "publish"])
    co.add_argument("name", nargs="?", help="review: the job; check: a name (default trunk's); publish: the tag")
    co.add_argument("--tiers", metavar="FILE", help="review: the tool's tiers map, so the packet names the reviewer's model")
    co.add_argument("--at", help="review: a commit of the job's (default its tip); check: a ref (default trunk's tip)")
    se = sub.add_parser("send", help="write a message for the hubnode into the trunk checkout's inbox")
    se.add_argument("node")
    se.add_argument("text", nargs="*")
    se.add_argument("--job", required=True)
    se.add_argument("--needs", required=True, choices=NEEDS)
    se.add_argument("--answers", help="the id (file name) of the message this answers")
    wa = sub.add_parser("watch", help="block until a message with a need reaches the inbox; exit naming it")
    wa.add_argument("action", nargs="?", choices=["on", "off"], help="turn waking on or off in this clone")
    wa.add_argument("--every", type=float, default=30, help="seconds between looks at the inbox (default 30)")
    wa.add_argument("--limit", type=int, default=5, help="wakes before waiting for the owner (default 5)")
    wa.add_argument("--owner", action="store_true", help="the owner spoke: reset the wake count; wakes nothing")

    sh = sub.add_parser("share", help="hubnode: add paths to an open job's shares")
    sh.add_argument("name")
    sh.add_argument("paths", nargs="+")
    rs = sub.add_parser("reserve", help="hubnode: give an open job another number of a counter")
    rs.add_argument("name")
    rs.add_argument("counter")
    m = sub.add_parser("mark", help="hubnode: set a job's state")
    m.add_argument("name")
    m.add_argument("state")
    ck = sub.add_parser("checked", help="record the newest run on HEAD's files, a complete check first, and say how it went")
    ck.add_argument("--owner", metavar="WORDS", help="record the owner accepting a partial check at HEAD, in their own words")
    ck.add_argument("--trace", nargs="?", const="", metavar="COMMAND", help="on trunk: the merges since the last complete check, and the bisect that finds the one breaking COMMAND")
    ch = sub.add_parser("check", help="run the tests a change touches, by the commands the systems map names; alone, the repo's check.sh")
    which = ch.add_mutually_exclusive_group()
    which.add_argument("--changed", action="store_true", help="the tests `jig next` and `jig gate` name that have no pass, and each changed system's own check")
    which.add_argument("--system", nargs="+", metavar="NAME", help="these systems' test files and checks, less those that passed and nothing touches")
    which.add_argument("--full", action="store_true", help="the complete check, as `jig queue --full`")
    ch.add_argument("--again", action="store_true", help="leave nothing out for having passed")
    qu = sub.add_parser("queue", help="run a command holding one of the machine's slots and its tokens; with none, the settings and every run")
    qu.add_argument("--full", action="store_true", help="run the complete check, `check.sh --full`, in the checkout `jig checkout check` makes, and record it; takes no command")
    qu.add_argument("--again", action="store_true", help="with --full: carry no test over from the last check")
    qu.add_argument("--part", nargs="+", metavar="NAME", help="record the run, as one of the tests of these systems or files")
    qu.add_argument("--token", action="store_true", help="inside a run: hold one token while the command runs (one section)")
    qu.add_argument("command", nargs=argparse.REMAINDER, help="-- <command…>")
    mg = sub.add_parser("merge", help="hubnode: merge a job and delete its entry in that commit")
    mg.add_argument("name", nargs="?")
    mg.add_argument("--number", action="store_true", help="in a merge in progress, its conflicts resolved: number the D-?<slug> ids it brings in")
    mg.add_argument("--done", action="store_true", help="after the `git commit` of a merge finished by hand: remove the job's worktree and branch")
    mg.add_argument("-m", "--message", help="appended to the merge commit: what shared files it touched")
    mg.add_argument("--grant", metavar="ID", help="the merge is made on a live grant's word: its commit carries `Grant: <id>`")
    mg.add_argument("--subject", help="the ids the subject leads with, e.g. `D-001, D-002`; `: merge <job>` is added unless it's already there")
    c = sub.add_parser("rules", help="run the rules here")
    c.add_argument("--staged", action="store_true")
    dc = sub.add_parser("decision", help="print a decision record (or an idea) and its supersedes chain")
    dc.add_argument("id", nargs="?")
    dc.add_argument("--page", help="each entry whose Touches: names this page, or a term on it")
    dc.add_argument("--peers", action="store_true", help="an entry's peers, from this log or one read for peers (`<repo>/<id>` picks the log)")
    gl = sub.add_parser("glossary", help="a glossary term: its heading path, definition, fields and "
                        "controlling repo; `glossary add` writes one in its sorted place")
    gl.add_argument("words", nargs="+", metavar="TERM", help='"<term>", or add "<term>"')
    gl.add_argument("--under", help="add: the term's parent, <product> or <product>/<feature> (default: Basic terms)")
    gl.add_argument("--text", help="add: its definition")
    gl.add_argument("--binds", help="add: the products or features it applies to beyond its own, a,b (a metarepo's)")
    gl.add_argument("--repo", help="add: a product, with the repo that builds it, or none")
    gl.add_argument("--kind", choices=PRODUCT_KINDS, help="add: a product's kind")
    sub.add_parser("sync", help="bring trunk into a job's branch")
    ci = sub.add_parser("cites", help=f"the rows of {CITES} whose cited text changed, is missing or a held tag is behind; stamp a row, or print where its held text is")
    ci.add_argument("action", nargs="?", choices=["stamp", "path"])
    ci.add_argument("cite", nargs="?")
    ci.add_argument("--hold", metavar="TAG", help="stamp: hold the row at this tag of the cited repo")
    lk = sub.add_parser("links", help="what ties this repo to others and isn't settled: cited text to re-read, waits, moves, items in two repos or none")
    lk.add_argument("--all", action="store_true", help="the same for every repo tied to this one")
    lk.add_argument("--json", action="store_true")
    rv = sub.add_parser("reviewed", help="record that HEAD has had its review")
    rv.add_argument("--tier", type=int, help="the model tier the review ran at")
    rv.add_argument("--effort", type=int, help="the effort it ran at")
    rv.add_argument("--ran", help="what it ran on, in the tool's own words")
    rv.add_argument("--change", action="store_true",
                    help="review-change: what changed since the job's last recorded review")
    rv.add_argument("--blocking", type=int, help="how many blocking findings it left")
    rv.add_argument("--findings", action="store_true", help="read what the review found from stdin, for the next review's packet")
    rv.add_argument("--tiers", metavar="FILE", help="the tool's tiers map: warn when the review ran in the worker's model family")
    rl = sub.add_parser("roles", help="each role's model tier and effort in effect")
    rl.add_argument("--from", dest="from_", type=setting_pair, metavar="TIER,EFFORT",
                    help="the starting session's own tier and effort: how to start each role")
    sub.add_parser("flows", help="each workflow's steps, who does each, and its session links")
    nx = sub.add_parser("next", help="a job's next step, who does it, and in which session")
    nx.add_argument("name", nargs="?")
    nx.add_argument("--json", action="store_true", help="each job's next step as JSON")
    h = sub.add_parser("handoff", help="write the handoff note for HEAD")
    h.add_argument("--spec", help="path to the spec this delivers")
    h.add_argument("--partial", action="store_true",
                   help="this chunk doesn't finish its spec: the roadmap keeps it taken")
    rm = sub.add_parser("roadmap", help="the roadmap's phases and scopes, and their states on trunk")
    rm.add_argument("show", nargs="?", choices=["show", "hold", "unhold", "draft", "edit"],
                    help="draft: write the roadmap this repo plans from to a draft outside the tree; "
                         "edit [FILE]: check the draft (or FILE) and write it to trunk's checkout; "
                         "a pararepo planning from its metarepo stages a change there instead; show: print what the filters choose as a chart, each scope in the column its "
                         "waits put it; hold/unhold <holder> <entry>…: put entries in a scope's or "
                         "No phase's order, or take them out")
    rm.add_argument("words", nargs="*", metavar="holder-or-entry", help=argparse.SUPPRESS)
    rm.add_argument("--width", type=int, default=SHOW_WIDTH, metavar="N",
                    help=f"with show: past N columns (default {SHOW_WIDTH}), one band per phase")
    for k, what in ROADMAP_FILTERS.items():
        rm.add_argument(f"--{k}", action="append", default=[], metavar=k.upper(), help=f"only {what}; repeatable")
    rm.add_argument("--json", action="store_true",
                    help="print the records the filters choose as JSON, each with its key and state")
    rm.add_argument("--id", action="append", default=[], metavar="ID",
                    help="print only this phase, scope or item's record (implies --json); repeatable")
    ie = sub.add_parser("ideas", help=f"the research list: each idea in {IDEAS}, and in a metarepo its pararepos'")
    ie.add_argument("--label", action="append", default=[], metavar="LABEL", help="only ideas carrying this label; repeatable")
    for verb in ("systems",):
        sy = sub.add_parser(verb, help=f"query {SYSTEMS}: a system's page, code, tests and neighbours, or the systems claiming a path")
        sy.add_argument("paths", nargs="*", metavar="system-page-or-path")
    rl = sub.add_parser("reading-list", help="what to read before touching these files")
    rl.add_argument("paths", nargs="+", metavar="path")
    rl.add_argument("--claims", action="store_true",
                    help="the arguments are decision ids or glossary terms: list every tracked place naming each")
    g = sub.add_parser("gate", help="verify a job (or this branch) is mergeable")
    g.add_argument("name", nargs="?")
    sc = sub.add_parser("schema", help="the data rules (rules-data.md): `jig schema check` reads the database's schema")
    sc.add_argument("action", choices=["check", "setup"],
                    help="setup: create and mark the development database's schema (D19)")
    sc.add_argument("--existing", action="store_true",
                    help="setup: mark a schema that already holds tables, on the owner's word that it is the development database")
    sc.add_argument("--dump", help="a `pg_dump --schema-only` file to read, in place of the database at $<data.url_env>")
    sv = sub.add_parser("survey", help="inventory the repo against the jig shape")
    sv.add_argument("--json", action="store_true")
    sv.add_argument("--levels", action="store_true", help="each page's level with its evidence, imports included")
    rl_ = sub.add_parser("release", help="run this repo's release protocol, then tag vX.Y.Z")
    bump = rl_.add_mutually_exclusive_group()
    bump.add_argument("--milestone", action="store_true",
                      help="X: identity, architecture or core experience changes shape (rules-release.md, Versioning)")
    bump.add_argument("--feature", action="store_true",
                      help="Y: a new capability, or a change in what the product offers")
    bump.add_argument("--patch", action="store_true", help="Z, the default: nothing the product offers changes")
    bump.add_argument("--version", help="X.Y.Z: the first release, or a jump")
    rl_.add_argument("--force", action="store_true", help="release though files are staged or a hazard's gate refuses; the release commit records it")
    sg = sub.add_parser("stage", help="copy a file written anywhere into the staging folder of the repo it is for")
    sg.add_argument("file")
    sg.add_argument("--to", required=True, metavar="REPO", help="the repo, as `jig repos` names it, on any flavor of jig")
    dg = sub.add_parser("delegate", help="run a command in another repo, through its own launcher: jig delegate <repo> -- <command>…")
    dg.add_argument("repo")
    dg.add_argument("words", nargs=argparse.REMAINDER, metavar="-- command")
    st = sub.add_parser("staging", help="list staged files, resolve or drop one, or check headers")
    st.add_argument("action", nargs="?", choices=["resolve", "drop", "check"])
    st.add_argument("file", nargs="*")
    st.add_argument("--reason", default="", help="drop: the owner's words, which the commit removing a held file carries")
    it = sub.add_parser("item", help="items (staged files and specs): give ids, show, split or join them")
    it.add_argument("action", choices=["id", "show", "split", "join"])
    it.add_argument("what", nargs="+", help="id: the item files to give ids; show: an id; split: the id; join: the ids")
    it.add_argument("--into", nargs="+", default=[], metavar="FILE",
                    help="split, join: the new items' files, written in the staging or specs folder")
    ib = sub.add_parser("inbox", help="hubnode: print unread messages and mark them read, or check headers")
    ib.add_argument("action", nargs="?", choices=["check"])
    ib.add_argument("file", nargs="*")
    rg2 = sub.add_parser("designer", help="make this session the designer for a repo: its folder, the pointer, the facts")
    rg2.add_argument("repo")
    rg2.add_argument("--folder", help="the designer's folder, outside every repo (default: the pointer, else beside the others)")
    rg2.add_argument("--product", help="the designer of this one thing designed in the repo, beside the repo's own designer")
    rg2.add_argument("--drop", action="store_true", help="remove this designer's pointer; its folder and files stay")
    sk = sub.add_parser("sketcher", help="make this session a sketcher for a designer: its own sub-folder of the designer's folder")
    sk.add_argument("repo")
    sk.add_argument("--product", help="the product designer it sketches for (default: the repo's own designer)")
    sk.add_argument("--name", required=True, help="the sketcher's folder name under the designer's sketches/")
    rp = sub.add_parser("repos", help="list, add to or remove from where your repos live (user config)")
    rp.add_argument("action", nargs="?", choices=["add", "rename", "alias", "which", "remove"])
    rp.add_argument("kind", nargs="?", help="add: the checkout, or its name before the checkout; rename: the new name; alias, which, remove: the repo")
    rp.add_argument("path", nargs="?", help="add: the checkout, after its name; alias: the alias")
    rp.add_argument("--remove", action="store_true", help="alias: drop it")
    rp.add_argument("--name", help="add: the name to call it by (default: its own)")
    up = sub.add_parser("update", help="refresh jig's own files from the installed plugin and list what the repo's files need by hand (dry run)")
    up.add_argument("--apply", action="store_true", help="make the changes the dry run lists")
    rg = sub.add_parser("rig", help="the repo's picture: what can start, what waits on what and on the owner")
    rg.add_argument("--json", action="store_true")
    rg.add_argument("--fresh", action="store_true", help="forget every stored judgment first")
    rg.add_argument("--store-get", metavar="PATH", help="print an item's stored judgment, if it still holds")
    rg.add_argument("--store-put", metavar="PATH", help="store an item's judgment, a JSON object on stdin")
    rg.add_argument("--close", action="store_true", help="hubnode, on trunk: remove the finished specs, their scopes kept on their notes, in one commit")
    wv = sub.add_parser("wave", help="how a wave should run, worked out before its jobs open")
    wv.add_argument("action", choices=["plan", "started"], help="plan: what would collide, each role's settings, the shared files and "
                    "the sessions; started: hubnode, record that each spec's worker is started, or with no spec print those not recorded")
    wv.add_argument("names", nargs="*", metavar="PHASE/SCOPE | SPEC", help="plan: the wave; started: its specs")
    wv.add_argument("--not", dest="why_not", metavar="REASON", help="started: why these specs have no worker")
    wv.add_argument("--json", action="store_true", help="the wave's entry in `jig rig --json`, with the plan under `plan`")
    wv.add_argument("--tiers", metavar="FILE", help="the tool's tiers map, so the plan names each role's model")
    pv = sub.add_parser("privacy", help="what a refused push holds and what to write instead, the owner's permit for one push, the history's finds")
    pv.add_argument("action", nargs="?", choices=["identity", "history"], help="identity: the owner's details and the token key; "
                    "history: every find in every branch and tag here, read-only")
    pv.add_argument("--apply", action="store_true", help="identity, on the owner's yes: write it")
    pv.add_argument("--home", action="append", help="identity: another machine's home folder")
    pv.add_argument("--replacements", action="store_true", help="history: write the cleanup's replacements file and mailmap")
    pv.add_argument("--allow", metavar="CODE", help="on the owner's word: let the refused push through once")
    pv.add_argument("--why", help="with --allow: the owner's words")
    pv.add_argument("--github", help="identity: the GitHub account")
    pv.add_argument("--id", help="identity: its number")
    pv.add_argument("--name", action="append", help="identity: another name of the owner's")
    pv.add_argument("--email", action="append", help="identity: another address of the owner's")
    ex = sub.add_parser("export", help="a private repo's exports: write a release to one of its targets, or check each")
    ex.add_argument("words", nargs="*", metavar="[<export>] [<tag>]",
                    help="the export (needed when there are several) and the release tag (default: the newest)")
    ex.add_argument("--check", action="store_true", help="compare each target's checkout at the tag with the export")
    ex.add_argument("--json", action="store_true", help="with --check: each export's result and findings, for other tools")
    gt = sub.add_parser("grant", help="the owner's word lent to one node for a bound, never for push, release or publish: "
                        "started only by the owner's /jig:grant; --status, --review and --end are anyone's")
    gb = gt.add_mutually_exclusive_group()
    gb.add_argument("--for", dest="for_", metavar="N[m|h|d]", help="for a duration: 30m, 4h, 2d")
    gb.add_argument("--until", metavar="TIME", help="until an ISO time, as 2026-12-18T17:00")
    gb.add_argument("--wave", metavar="PHASE/SCOPE", help="until each spec of the scope's wave has ended")
    gb.add_argument("--scope", metavar="PHASE/SCOPE", help="until every entry of the scope is done")
    gb.add_argument("--status", action="store_true", help="the live grant covering this repo; exit 1 with none")
    gb.add_argument("--review", nargs="?", const="", metavar="ID", help="what was done under a grant (the newest by default) and what waits on the owner")
    gb.add_argument("--end", action="store_true", help="end this repo's grant now")
    gt.add_argument("--holder", default="hubnode", help="the node that holds the word (default hubnode)")
    gt.add_argument("--repos", nargs="+", metavar="REPO", help="the repos covered, as `jig repos` names them (default this repo)")
    gt.add_argument("rest", nargs="*", help=argparse.SUPPRESS)
    hk = sub.add_parser("hook")
    hk.add_argument("name")
    hk.add_argument("rest", nargs="*")

    args = ap.parse_args(argv)
    if args.cmd == "repos":
        return cmd_repos(Path.cwd(), args)   # user config only: works outside any repo
    if args.cmd == "delegate":
        return cmd_delegate(args)            # the other repo's command: works outside any repo
    # Handed over here: the search's system is above staging's.
    args.finds = staged_finds
    if args.cmd == "stage":
        return cmd_stage(args)               # a chat's file: works outside any repo
    if args.cmd == "privacy" and args.action == "identity":
        return cmd_identity(args)            # user config and git's settings: works outside any repo
    if args.cmd == "designer":
        return cmd_designer(args)              # user config and folders: runs outside any repo
    if args.cmd == "sketcher":
        return cmd_sketcher(args)              # folders only: runs outside any repo
    if args.cmd == "staging" and args.action == "check":
        return cmd_staging_check(args)       # headers only: runs outside any repo
    if args.cmd == "inbox" and args.action == "check":
        return cmd_inbox_check(args)         # headers only: runs outside any repo
    if args.cmd == "staging":
        if len(args.file) > 1:
            die(f"one file at a time: jig staging {args.action} <file>", 2)
        args.file = args.file[0] if args.file else None
    root = repo_root()
    # Every command that reads the docs tree reads it in the repo's own layout.
    load_genres(root)
    # Built where the systems meet: the waves are the rig's and the cites come after the roadmap.
    args.envelope = lambda state=None: interop(root, args.cmd, state)
    fn = {
        "init": cmd_init, "install-hooks": cmd_install_hooks, "status": cmd_status,
        "open": cmd_open, "checkout": cmd_checkout, "reserve": cmd_reserve, "share": cmd_share, "mark": cmd_mark, "merge": cmd_merge, "rules": cmd_rules, "checked": cmd_checked, "check": cmd_check, "queue": cmd_queue, "decision": cmd_decision, "glossary": cmd_glossary_term, "ideas": cmd_ideas,
        "sync": cmd_sync, "cites": cmd_cites, "links": cmd_links, "reviewed": cmd_reviewed,
        "handoff": cmd_handoff, "gate": gate_with_exports, "hook": cmd_hook,
        "roles": cmd_roles, "flows": cmd_flows, "next": cmd_next,
        "survey": cmd_survey, "reading-list": cmd_reading_list, "systems": cmd_systems, "update": cmd_update, "repos": cmd_repos, "staging": cmd_staging,
        "item": cmd_item, "release": cmd_release, "roadmap": cmd_roadmap,
        "rig": cmd_rig, "wave": cmd_wave, "inbox": cmd_inbox, "send": cmd_send, "watch": cmd_watch,
        "privacy": cmd_privacy, "export": cmd_export,
        "schema": cmd_schema, "grant": cmd_grant,
    }[args.cmd]
    return fn(root, args)


if __name__ == "__main__":
    sys.exit(main())
