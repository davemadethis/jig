"""Opening a job, sharing files and marking its state."""
from __future__ import annotations

import subprocess
from pathlib import Path

from jig.base.paths import CHECK, CONFIG, DIR, IDEAS, JOBS, RULES_DIR, SPECS, STAGING
from jig.base.git import die, git, git_raw, main_root, matches, show_at, worktrees_dir
from jig.base.files import file_safe, python, read_text, shell_word
from jig.board.board import Board, STATES
from jig.board.map import SYSTEMS
from jig.items.specs import spec_key, touches_spans
from jig.items.items import is_spec, item_id_of
from jig.systems.owners import allow_frozen, frozen_reached, frozen_systems
from jig.roadmap.plan import scopes_holding
from jig.roadmap.states import spec_waits
from jig.reviews.sync import open_changes
from jig.reviews.checkouts import (
    SCRATCH_MAKERS, SCRATCH_PREFIXES, checkout_problem, gate_holds, gate_scratch,
    remove_gate_scratch)
from jig.reviews.checks import check_due, check_removed, complete_records, steps_not_run
from jig.reviews.steps import bug_specs_at
from jig.rig.wave import enter_wave, open_dry_run, save_wave_workers, wave_workers
from jig.jobs.numbers import held_numbers, next_number


def other_worktrees(board: "Board") -> list[str]:
    """One line per folder under worktrees_dir() that isn't an open job's own worktree: what it
    is for (a gate or review of an open job, a check, a publish) or nobody's, and what `git
    status` shows in it. A gate or review of a job no longer open is nobody's."""
    base = main_root() / worktrees_dir()
    if not base.is_dir():
        return []
    mine = {(main_root() / board.worktree(n)).resolve() for n in board.jobs}
    stems = {file_safe(n): n for n in board.jobs}
    out = []
    for d in sorted(base.iterdir()):
        if not d.is_dir() or d.resolve() in mine or any(d.resolve() in m.parents for m in mine):
            continue
        kind, _, of = d.name.partition("-")
        detached = (d / ".git").exists() and not git("symbolic-ref", "-q", "HEAD", cwd=str(d))
        if detached and kind in ("gate", "review") and of in stems:
            what = f"{'the gate' if kind == 'gate' else 'a review'} of job {stems[of]}"
        elif detached and kind == "check":
            what = "a check"
        elif detached and kind == "publisher":
            what = f"the publish of {of}"
        else:
            what = "nobody's"
        left = git_raw("-c", "core.quotePath=false", "status", "--porcelain", cwd=str(d)).splitlines() \
            if (d / ".git").exists() else ["(not a checkout git knows)"]
        out.append(f"  {worktrees_dir()}/{d.name}: {what}"
                   + (": " + "; ".join(l.strip() for l in left if l.strip()) if any(l.strip() for l in left) else ": clean"))
    if out:
        out.insert(0, "other worktrees:")
    return out


def job_scope_said(board: "Board", name: str, job: dict) -> str:
    """Where a job's spec is held, by its id in the roadmap this repo plans from: `  scope <ref>`,
    or "" for a spec nothing holds."""
    spec = job.get("spec") or ""
    if not is_spec(spec):
        return ""
    text = show_at(board.branch(name), spec) or show_at(board.trunk, spec)
    hs = scopes_holding(board).get(item_id_of(text), [])
    return f"  scope {', '.join(hs)}" if hs else ""


def opened(board: "Board", name: str) -> str:
    """The day the job's entry reached trunk. git keeps that, so the record doesn't."""
    # Newest first: a name opened again after a merge has its latest entry.
    days = git("log", "--format=%as", "-S", f'"{name}": {{', board.trunk, "--", JOBS)
    return days.splitlines()[0] if days else ""


def cmd_open(root: Path, args) -> int:
    board = Board.load(root, working_tree=True)
    if args.dry_run:
        return open_dry_run(root, board, args.name)
    if len(args.name) > 1:
        die("one job at a time: only --dry-run takes several, each a spec", 2)
    args.name = args.name[0]
    if git("branch", "--show-current") != board.trunk:
        die(f"open a job from {board.trunk} (the hubnode's checkout)")
    if args.name in board.jobs:
        die(f"job {args.name} already exists")
    # A merged job's bug spec names the job: left on trunk, it would be read as a new job's of
    # that name, listed in its refusal and closed by its merge as its own.
    if old := sorted(bug_specs_at(board.trunk, args.name)):
        die(f"{old[0]} on {board.trunk} is the bug spec of an earlier job {args.name}: `jig rig --close` "
            "removes it, then open the job")
    if file_safe(args.name).startswith(SCRATCH_PREFIXES):
        kind = file_safe(args.name).split("-", 1)[0]
        die(f"a job name can't start with {kind}-: worktrees/{file_safe(args.name)} is where "
            f"{SCRATCH_MAKERS[kind]} checks out, and the command that records its work removes it")
    # Notes and gate scratch are named file_safe(job): two open jobs sharing that stem would
    # each commit the same note path the same day, an add/add conflict at the second merge.
    twin = [n for n in board.jobs if file_safe(n) == file_safe(args.name)]
    if twin:
        die(f"job {args.name} and open job {twin[0]} share the file name {file_safe(args.name)} "
            "for their handoff notes and gate checkout: pick another name")
    branch = args.branch or args.name
    owns = args.owns or []
    spec_file = root / spec_key(root, args.spec) if args.spec and args.spec.endswith(".md") else None
    spec_text = read_text(spec_file, errors="replace") if spec_file and spec_file.is_file() else ""
    # R4 pre-check: a file another open job already changed is shared, never owned
    changes = open_changes(board) if owns else {}
    conflicts = [f"{p} (changed by open job {on})" for p in owns for on, fs in changes.items()
                 if any(matches(c, [p]) for c in fs)]
    allowed: dict[str, str] = {}
    for a in args.allow_frozen or []:
        system, _, words = (x.strip() for x in a.partition(":"))
        if system not in frozen_systems(board.data):
            die(f"--allow-frozen \"{a}\": {system or 'nothing'} is no frozen system of {SYSTEMS}")
        if not words:
            die(f"--allow-frozen \"{system}: <the owner's words>\": the waiver is the owner's, so it quotes them")
        allowed[system] = words
    if conflicts:
        die("these cannot be owns; put them in shares:\n  " + "\n  ".join(conflicts))

    existing = bool(git("rev-parse", "--verify", "-q", f"refs/heads/{branch}"))
    reserve = {}
    for kv in args.reserve or []:
        k, _, explicit = kv.partition("=")
        spec = (board.data.get("reserve") or {}).get(k)
        if not (isinstance(spec, dict) and spec.get("pattern") and spec.get("files")):
            die(f"counter '{k}' needs a \"pattern\" and \"files\" in reserve.{k} of {CONFIG}: "
                "the pattern is how jig knows which numbers are taken")
        # An adopted branch may already hold a number: it is recorded as held, and held
        # numbers are never handed out again while its job is open.
        reserve[k] = int(explicit) if explicit else next_number(board, k, spec)
        holder = [n for n, l in board.jobs.items() if reserve[k] in held_numbers(l).get(k, ())]
        if holder:
            die(f"{k} {reserve[k]} is held by open job {holder[0]}: one number, one job")
    # A merged job's entry is gone, so a name that isn't open reads as merged to R8: a typo
    # here would never gate anything.
    unknown = [a for a in args.after or [] if a not in board.jobs]
    if unknown:
        die(f"--after names no open job: {', '.join(unknown)}")

    # An adopted branch may be the only place that has the spec. A draft builds nothing, so it never waits.
    judged = spec_text or (show_at(branch, spec_key(root, args.spec)) if existing and spec_file else "")
    if judged and not args.draft and (waits := spec_waits(board, judged)):
        die(f"{args.spec} waits, so no job opens on it yet:\n  " + "\n  ".join(waits) +
            f"\nTo start it anyway the owner takes the wait off on {board.trunk}: the item's `after:` line, "
            f"or the roadmap's (`jig roadmap edit`)", 1)

    default = f"{worktrees_dir()}/{branch}"
    worktree = args.worktree or default
    state = args.state or ("building" if existing else "claimed")
    record = {"spec": args.spec or "", "state": state, "after": args.after or [],
              "owns": owns, "shares": args.shares or [], "reserved": reserve}
    if branch != args.name:
        record["branch"] = branch
    if worktree != default:
        record["worktree"] = worktree
    if args.draft:
        record["draft"] = True
    if allowed:
        record["allow_frozen"] = allowed
    if spec_file and not args.draft:
        key = spec_key(root, args.spec)
        waves = wave_workers()
        enter_wave(root, board, key, waves, going=True)
    board.jobs[args.name] = record
    board.save()
    if spec_file and not args.draft and waves:
        save_wave_workers(root, board, waves)

    if not (root / worktree).exists():
        if existing:
            if git("worktree", "list", "--porcelain").find(f"refs/heads/{branch}") >= 0:
                die(f"branch {branch} is checked out somewhere already: pass --worktree <path>")
            add = ["worktree", "add", worktree, branch]
        else:
            add = ["worktree", "add", "-b", branch, worktree, board.trunk]
        # stderr passes through: the post-checkout hook sets the worktree up, and what
        # setup.sh printed, or why it failed, belongs in front of whoever opened the job.
        subprocess.run(["git", *add], stdout=subprocess.DEVNULL)
    verb = "adopted" if existing else "opened"
    print(f"job {args.name} {verb}. worktree: {worktree}  state: {state}")
    if reserve:
        print("reserved: " + ", ".join(f"{k}={v}" for k, v in reserve.items()))
    # A warning, not a refusal: Touches is prose, and the hubnode may have meant to leave a path out.
    if missed := uncovered_touches(board, spec_text, owns, args.shares or []):
        print(f"warning: the spec's Touches names what {args.name} can't change, in neither owns, "
              f"shares nor common: {', '.join(missed)}. `jig share {args.name} <path>…` adds them.")
    if reached := frozen_reached(board, [*(t.partition(" § ")[0] for t in touches_spans(spec_text)), *owns,
                                         *(args.shares or [])], set(allowed) | allow_frozen(spec_text)):
        print(f"frozen: {args.name} reaches {', '.join(reached)}. A change to a frozen system's code is refused "
              f"without the owner's waiver on {board.trunk} (R9).")
    for system in sorted(allow_frozen(spec_text) - set(frozen_systems(board.data))):
        print(f"warning: the spec's `Allow-Frozen: {system}` names no frozen system of {SYSTEMS}: it opens nothing.")
    print(f"\n--- kickoff ---\nJob: {args.name}\nBranch: {branch}\nWorktree: {worktree}\n"
          f"Spec: {args.spec or '(see board)'}\n"
          f"Owns: {', '.join(owns) or '-'}\nShares: {', '.join(args.shares or []) or '-'}\n"
          + (f"Draft: commit the spec on {branch}, and nothing outside {SPECS}, {STAGING}/ and owns. A "
             f"fresh reader checks it against its sources, `jig reviewed` records that read at the "
             f"tip, and `jig merge {args.name}` lands it with no note, gate or check.\n" if args.draft else "")
          + f"Read {RULES_DIR}/rules-jobs.md, rules-handoff.md and rules-workflow.md, and the "
          f"rulesets your role's skill names, then `{python()} {DIR}/jig.py rules`.\n"
          f"When you write or change a Proposed idea in {IDEAS}/, or meet a question only the "
          "owner can answer, message the hubnode then, with the rule sentence and the "
          "alternative you rejected, and keep building. A reading with one realistic answer "
          "is no question: write it as an Interpreted: line and name it in your report.")
    return 0


def uncovered_touches(board: "Board", spec_text: str, owns: list[str], shares: list[str]) -> list[str]:
    """Touches paths the job could not change: in neither its owns, its shares, nor common.
    A glob in Touches is covered when it is listed as is."""
    lists = [*owns, *shares, *(board.data.get("common") or [])]
    out = []
    for t in touches_spans(spec_text):
        page = t.partition(" § ")[0]
        if page not in lists and not matches(page, lists) and page not in out:
            out.append(page)
    return out


def cmd_share(root: Path, args) -> int:
    """Add paths to an open job's shares: what its Touches needed and its kickoff left out. A
    path the job owns moves from its owns to its shares, so a second job may share it too."""
    board = Board.load(root, working_tree=True)
    if git("branch", "--show-current") != board.trunk:
        die(f"share from {board.trunk} (the hubnode's checkout)")
    job = board.jobs.get(args.name)
    if job is None:
        die(f"no open job {args.name}")
    # The command names the owns entry itself: a glob is shared whole, never split around a
    # path, since splitting rewrites the claim the owner approved into paths nobody asked for.
    def held(p: str, n: str, o: str) -> str:
        return (f"{p}: open job {n} owns {o}; `jig share {n} {shell_word(o)}`"
                + (" shares the whole glob" if any(c in o for c in "*?") else ""))
    taken = [held(p, n, o) for p in args.paths for n, j in board.jobs.items() if n != args.name
             for o in j.get("owns") or [] if p == o or matches(p, [o]) or matches(o, [p])]
    if taken:
        die("these are another job's to change; that job shares them first, or they wait:\n  "
            + "\n  ".join(taken))
    owns = job.get("owns") or []
    # Adding a path its own glob covers would read as done while the job still owns it.
    covered = [held(p, args.name, o) for p in args.paths for o in owns if o != p and matches(p, [o])]
    if covered:
        die("these stay owned through a glob; share the glob, or they wait:\n  " + "\n  ".join(covered))
    moved = [p for p in args.paths if p in owns]
    if moved:
        job["owns"] = [o for o in owns if o not in moved]
    shares = job.setdefault("shares", [])
    added = [p for p in args.paths if p not in shares]
    shares += added
    board.save()
    if moved:
        print(f"job {args.name}: shares {', '.join(moved)} instead of owning {'them' if len(moved) > 1 else 'it'}.")
    rest = [p for p in added if p not in moved]
    if rest or not moved:
        print(f"job {args.name}: shares {', '.join(rest) or 'unchanged'}.")
    print(f"Commit {JOBS} on {board.trunk}.")
    return 0


def cmd_mark(root: Path, args) -> int:
    board = Board.load(root, working_tree=True)
    if git("branch", "--show-current") != board.trunk:
        die(f"mark from {board.trunk} (the hubnode's checkout)")
    if args.name not in board.jobs:
        die(f"no job {args.name}")
    if args.state == "merged":
        die(f"a job is merged by `jig merge {args.name}`, which deletes its entry in the merge commit")
    if args.state not in STATES:
        die(f"state must be one of {', '.join(STATES)}")
    if args.batch and args.state != "gated":
        die("--batch goes with gated: `jig mark <job> gated --batch`")
    if args.state == "gated" and (removed := check_removed(board.trunk, args.name, board.branch(args.name))):
        die(removed)
    if args.state == "gated" and args.batch:
        # Its check is owed by the batch: one complete run on trunk once the batch has merged.
        board.jobs[args.name]["check"] = "batch"
        remove_gate_scratch(args.name, f"`jig mark {args.name} gated --batch`")
    elif args.state == "gated":
        # Gated means the complete check passed on the commit the gate checked out, and
        # `jig checked` there said so: the checkout it ran in is then spent.
        scratch = gate_scratch(args.name)
        where = main_root() / scratch
        git("worktree", "prune")
        # What comes after `jig gate`: with no check in the repo, only the mark.
        run = "run the complete check it prints there, `jig checked` there, " if check_due(board, args.name) else ""
        if not where.exists():
            die(f"no gate checkout for {args.name}: `jig gate {args.name}`, {run}then `jig mark {args.name} gated`")
        problem = checkout_problem(where, scratch)
        if problem:
            die(f"{problem}, and `jig mark {args.name} gated` again")
        stale = gate_holds(board, args.name, where)
        if stale:
            die(f"{stale}, {run}then `jig mark {args.name} gated`")
        head = git("rev-parse", "HEAD", cwd=str(where))
        asked = (where / CHECK).is_file()
        if asked and (left := steps_not_run(head)):
            die(f"the check recorded for {head[:12]} isn't complete (not run: {left}): install the tool and run it again, "
                f"or `jig mark {args.name} gated --batch`, which leaves a complete one owed on {board.trunk}")
        if asked and not any(r["commit"] == head for r in complete_records()):
            die(f"no complete check is recorded for {head[:12]} in {scratch}: run the check "
                f"`jig gate {args.name}` printed there, then `jig checked` there")
        remove_gate_scratch(args.name, f"`jig mark {args.name} gated`")
        board.jobs[args.name].pop("check", None)
    board.jobs[args.name]["state"] = args.state
    board.save()
    if not git("status", "--porcelain", "--", JOBS, cwd=str(root)):
        print(f"{args.name} is already {args.state}: nothing to commit")
        return 0
    # The board alone, by path: a state left uncommitted stopped the next `jig merge`, and
    # whatever else the hubnode has staged stays staged and out of this commit.
    subject = f"board: {args.name} {args.state}"
    p = subprocess.run(["git", "commit", "-q", "-m", subject, "--", JOBS],
                       capture_output=True, text=True, encoding="utf-8", cwd=root)
    if p.returncode:
        die(f"the board's commit was refused, and {JOBS} is left changed:\n"
            f"{p.stderr.strip() or p.stdout.strip()}", 1)
    print(f"{args.name}: {args.state}, committed as {git('rev-parse', '--short', 'HEAD')}")
    return 0
