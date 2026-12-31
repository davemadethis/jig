"""The record of reviews, and each job's next step."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import NamedTuple

from jig.base.paths import CHECK, HANDOFFS, NO_CHECK, SPECS, STAGING
from jig.base.git import die, git, git_common, git_raw, grep_hits, main_root, matches, worktree_tree
from jig.base.files import file_safe, read_text, write_text
from jig.board.board import Board
from jig.items.specs import bug_for, bug_go
from jig.workflows.roles import (
    MERGE_WORD, STRIKES, model_family, read_tiers, role_settings, spec_settings, tier_family)
from jig.systems.owners import tests_unrun
from jig.roadmap.plan import Snapshot
from jig.roadmap.states import in_flight_specs
from jig.reviews.sync import changed_since
from jig.reviews.handoff import handoff_notes
from jig.reviews.checkouts import (
    checkout_problem, end_scratch, findings_file, gate_holds, gate_scratch, here_scratch,
    remove_checkout, scratch_path)
from jig.reviews.touched import Ties
from jig.reviews.checks import (
    Owed, gate_owed, gate_waits, owed_lines, owed_tests, tree_of, trunk_step, unchecked_since)


def review_marker(root: Path, branch: str = "") -> Path:
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    d = common / "jig" / "reviewed"
    d.mkdir(parents=True, exist_ok=True)
    return d / (branch or git("branch", "--show-current") or "detached").replace("/", "%")


def review_log() -> list[tuple[str, dict]]:
    """Every `jig reviewed` record in this clone, oldest first: the commit, and what it ran at
    with its kind. A line written before records carried data is the commit alone."""
    log = git_common() / "jig" / "reviewed.log"
    out = []
    for line in (read_text(log).splitlines() if log.exists() else []):
        sha, _, rest = line.strip().partition(" ")
        if not sha:
            continue
        try:
            data = json.loads(rest) if rest else {}
        except ValueError:
            data = {}
        out.append((sha, data if isinstance(data, dict) else {}))
    return out


def job_chain(head: str, board: "Board", branch: str = "") -> list[str]:
    """HEAD's first-parent commits, newest first, that belong to this piece of work, so a
    review of other work is never taken for it: on a job, those trunk doesn't hold; working
    alone, those since the last commit that added a handoff note, which ended the last task."""
    branch = branch or git("branch", "--show-current")
    name, _ = board.job_for_branch(branch)
    if name and branch != board.trunk:
        # `--`: a trunk named like a folder (firmware's main/) is otherwise ambiguous to git.
        return git("rev-list", "--first-parent", head, f"^{board.trunk}", "--").splitlines()
    # HEAD's own note doesn't end its chain: a handoff from the note commit is the same task.
    # A merge bringing trunk's notes in, or a note renamed, ended no task: the update's move of
    # the notes folder too, a rename only while the pathspec holds both its paths.
    ended = git("log", "--first-parent", "--no-merges", "-M", "--diff-filter=A", "--format=%H",
                "-1", f"{head}^", "--", HANDOFFS) if git("rev-parse", "-q", "--verify",
                                                                    f"{head}^") else ""
    return git("rev-list", "--first-parent", head, *([f"^{ended}"] if ended else []), "--").splitlines()


def last_review(chain: list[str], kind: str | None = None) -> tuple[str, dict] | None:
    """The newest record on CHAIN, of KIND when given ("full" or "change"); the newest record
    of a commit wins, so a commit reviewed twice reads as its later review."""
    # Per kind too: a review-change recorded on the full review's own commit mustn't hide it.
    recs: dict[tuple[str, str | None], dict] = {}
    for sha, data in review_log():
        recs[(sha, None)] = recs[(sha, review_kind(data))] = data
    for c in chain:
        if (c, kind) in recs:
            return c, recs[(c, kind)]
    return None


def review_kind(data: dict) -> str:
    return "change" if data.get("kind") == "change" else "full"


class Builder(NamedTuple):
    """Who holds a job's build: worker N, or the investigator from a bug spec the owner sent it on."""
    role: str
    n: int          # the newest worker's number, counted over the whole job
    strikes: int    # the blocking reviews this holder has had in the job's current part
    bug: str        # the commit of the bug spec whose one fix round is running, or ""
    handed: bool    # the newest strike is the investigator's: worker N takes over from its brief
    bugs: int       # the job's bug rounds so far, over every part: only the first needs no word


def builder(job: str, chain: list[str]) -> Builder:
    """The holder of JOB's build at the tip of CHAIN (newest first), replayed from its commits. A
    review that records blocking findings, full or change, is a strike, and a clean one resets
    nothing. The job's first bug spec, at the worker's last strike, gives that worker one strike
    more. Any other gives the build to the investigator for one strike; that strike gives it to a
    new worker, who starts at 0. After the first, a bug spec starts its round only once it quotes
    the owner's go. A commit adding a handoff note, `--partial` too, ends the part, so its strikes
    and its bug round end with it; a review of that commit is the next part's."""
    if not chain:
        return Builder("worker", 1, 0, "", False, 0)
    newest = dict(review_log())
    # --no-merges: a sync bringing trunk's notes in ended no part of this job.
    # -M with both paths: the update's move of the notes is a rename, no note added.
    noted = set(git("log", "--first-parent", "--no-merges", "-M", "--diff-filter=A", "--format=%H",
                    chain[0], "--", HANDOFFS).splitlines())
    specs = bug_specs_of(job, chain, newest)
    role, n, strikes, bug, handed, bugs = "worker", 1, 0, "", False, 0
    sent = set()    # the commits where a spec after the first quotes the owner's go
    for c in reversed(chain):
        if c in noted:
            strikes, bug, handed = 0, "", False
        for named, go in specs:
            if named == c and not bugs:
                bugs, bug, handed = 1, c, False
                role, strikes = ("worker", STRIKES - 1) if strikes >= STRIKES else ("investigator", 0)
            elif named == c:
                sent.add(go)
        if c in sent:
            role, strikes, bug, handed, bugs = "investigator", 0, c, False, bugs + 1
        if read_blocking(newest.get(c)):
            if bug and role == "investigator":
                role, n, strikes, bug, handed = "worker", n + 1, 0, "", True
            else:
                strikes, handed = strikes + 1, False
    return Builder(role, n, strikes, bug, handed, bugs)


def bug_stop(name: str, held: Builder) -> str:
    """What a job at its last strike waits for, the one sentence every refusal and `jig next` give."""
    if not held.bugs:
        return (f"Bug runs next: the worker starts the investigator, and commits its spec, with "
                f"`Bug-for: {name}` on a line of its own")
    return (f"the job has had its Bug, so it waits on the owner. A second runs only on the owner's go, in a "
            f"new session: its spec, at a new path, carries `Bug-for: {name}` and "
            f"`Bug-go: <date> \"<the owner's words>\"`, each on a line of its own")


def bug_specs_of(job: str, chain: list[str], reviews: dict[str, dict]) -> list[tuple[str, str]]:
    """For each spec that named JOB in a `Bug-for:` line within CHAIN (newest first): the commit it
    first did, and the one it first quoted the owner's go in too, or "". Only the first commits: a
    spec edited, or moved, is the same bug's, and would otherwise reset the strikes again. One that
    stopped naming JOB before any review (a line taken out of a draft) is left out; one a review
    used counts even once it is deleted."""
    tip, at = chain[0], {c: i for i, c in enumerate(reversed(chain))}
    base = git("rev-parse", "-q", "--verify", f"{chain[-1]}^")
    # Each spec's path: the commit it first named JOB in ("" before CHAIN), the one it stopped in,
    # and the one it first quoted the go in.
    spans = {f: ["", "", ""] for f in bug_specs_at(base, job)} if base else {}
    commit = ""
    for line in git("-c", "core.quotePath=false", "log", "--reverse", "--first-parent", "--no-merges", "-M",
                    "--diff-filter=AMRD", "--name-status", "--format=%x00%H",
                    f"{base}..{tip}" if base else tip, "--", SPECS).splitlines():
        if line.startswith("\0"):
            commit = line[1:]
        elif line and commit in at:
            status, *old, path = line.split("\t")
            if old and old[0] in spans:
                spans[path] = spans.pop(old[0])
            text = git_raw("show", f"{commit}:{path}") if status != "D" else ""
            names = bug_for(text) == job
            if path in spans:
                spans[path][1] = "" if names else commit
            elif names:
                spans[path] = [commit, "", ""]
            if names and not spans[path][2] and bug_go(text):
                spans[path][2] = commit
    return [(start, go) for start, end, go in spans.values() if start and (
        not end or any(at[start] <= at[c] < at[end] for c in reviews if c in at))]


def fix_brief(job: str, n: int) -> str:
    """Where the investigator leaves worker N what it learned, from the repo's root: never
    committed, as it is one session's word to the next."""
    return f".git/jig/briefs/{job.replace('/', '-')}-work-{n}.md"


def bug_specs_at(rev: str, job: str) -> set[str]:
    """The specs at REV that name themselves the bug spec for JOB."""
    paths = {h[0].split(":", 1)[-1] for h in grep_hits("-F", "Bug-for:", rev, "--", SPECS)}
    return {f for f in paths
            if bug_for(git_raw("show", f"{rev}:{f}")) == job}


def cmd_reviewed(root: Path, args) -> int:
    """Record that HEAD has had its adversarial review, what it ran at, and how many blocking
    findings it left. A job's reviewer calls it in the review checkout. A review-change reviews only what changed
    since the last recorded review, so it needs a full review of the job under it."""
    if (args.tier is None) != (args.effort is None):
        die("give --tier and --effort together")
    if args.tier is not None and (args.tier < 1 or args.effort < 0):
        die("tier counts from 1, effort from 0")
    if args.blocking is not None and args.blocking < 0:
        die("--blocking counts findings, from 0")
    change = args.change
    head = git("rev-parse", "HEAD")
    board = Board.load(root)
    tiers = read_tiers(args.tiers)
    here = here_scratch("review")
    if here:
        # The reviewer's own record. What it read is what the checkout holds, which can't move
        # while the worker goes on.
        branch = next((board.branch(n) for n in board.jobs if file_safe(n) == here[1]), "")
        if not branch:
            die(f"nothing recorded: no open job is reviewed in {here[0].name}")
    else:
        branch = git("branch", "--show-current")
    job_name, job = board.job_for_branch(branch)
    draft = bool((job or {}).get("draft"))
    if here and draft:
        die(f"a draft's read is recorded in {job_name}'s worktree, once the drafter has fixed what it reported")
    review_co = main_root() / scratch_path("review", job_name) if job_name else None
    if not (review_co and review_co.exists()):
        review_co = None
    if review_co and not here and not draft:
        die(f"nothing recorded: the review of {job_name} is its reviewer's to record, in "
            f"{scratch_path('review', job_name)}. If that reviewer is gone, `jig checkout review {job_name}` "
            "again and start a fresh one")
    if review_co:
        problem = checkout_problem(review_co, scratch_path("review", job_name))
        if problem:
            die(f"nothing recorded: {problem}")
    if here:
        if subprocess.run(["git", "merge-base", "--is-ancestor", head, f"refs/heads/{branch}"]).returncode:
            die(f"nothing recorded: {here[0].name} holds {head[:12]}, which {job_name}'s branch doesn't: "
                f"`jig checkout review {job_name}` and review again")
        if args.blocking and not args.findings:
            die("nothing recorded: give the findings on stdin with --findings, for whoever fixes them "
                "and the next reviewer")
    elif (dict(review_log()).get(head) or {}).get("by") == "reviewer" and not draft:
        die(f"nothing recorded: {head[:12]} has its reviewer's verdict, which only another review changes "
            f"(`jig checkout review {job_name or branch}`)")
    chain = job_chain(head, board, branch)
    if change and not last_review(chain, "full"):
        die("no full review of this job on HEAD's first-parent chain: a review-change reviews "
            "what changed since one. Run review-work, then `jig reviewed` without --change")
    name = job_name or branch or "work"
    # Any review, full or change: a review past the last strike is refused whichever way it's recorded.
    held_by = builder(name, chain)
    if held_by.strikes >= STRIKES:
        die(f"strike {STRIKES} of {STRIKES} is on record: {bug_stop(name, held_by)}. Until then no review is "
            "recorded; an earlier bug spec, edited or moved, counts for nothing")
    ran = {k: v for k, v in (("tier", args.tier), ("effort", args.effort), ("ran", args.ran),
                             ("blocking", args.blocking)) if v is not None}
    if change:
        ran["kind"] = "change"
    if here:
        ran["by"] = "reviewer"
    if args.findings:
        kept = findings_file(head)
        kept.parent.mkdir(parents=True, exist_ok=True)
        write_text(kept, sys.stdin.read())
    write_text(review_marker(root, branch), head + "\n" + (json.dumps(ran) + "\n" if ran else ""))
    # Every review ever, for a metarepo's gate (a merge's second parent must be one of them),
    # for a review-change's handoff, which reads the full review's settings back from here,
    # and for the strikes, counted from the blocking findings recorded.
    with open(git_common() / "jig" / "reviewed.log", "a", encoding="utf-8", newline="\n") as log:
        log.write(head + (" " + json.dumps(ran, separators=(",", ":")) if ran else "") + "\n")
    print(f"recorded {'review-change' if change else 'review'} of {head[:12]}"
          + (f", {args.blocking} blocking" if args.blocking else ""))
    if job:
        spec = git("show", f"{board.trunk}:{job.get('spec') or ''}")
        worker = tier_family(tiers, spec_settings(spec, role_settings(board.data)[0])["worker"]["tier"])
        if worker and worker == model_family(tiers, args.ran or ""):
            print(f"warning: the review ran in the worker's model family ({worker}): it may share the "
                  "worker's blind spots", file=sys.stderr)
    if here:
        end_scratch(here[0], f"recorded {head[:12]}")
    elif review_co:
        problem = remove_checkout(review_co, scratch_path("review", job_name))
        if problem:
            die(f"recorded, but {problem}")
    if args.blocking:
        # The log now holds this record, so it is counted.
        now = builder(name, chain)
        if now.strikes >= STRIKES:
            print(f"Strike {STRIKES} of {STRIKES}: {bug_stop(name, now)}. Until then the next review is refused")
        elif now.handed:
            print(f"The investigator's one strike: it writes {fix_brief(name, now.n)}, and a new "
                  f"session, `{name} work {now.n}`, fixes them from it")
        else:
            print(f"Strike {now.strikes} of {STRIKES}: the {now.role}'s session fixes them, then review-change")
    return 0


def next_step(root: Path, board: "Board", name: str) -> tuple[str, str, str, str]:
    """(step, who, session, why) for job NAME, read from records jig already keeps: the board's
    state, the handoff notes, the review log, the gate's checkout and the check log."""
    trunk, branch, state = board.trunk, board.branch(name), board.jobs[name].get("state")
    hub = "continue the hubnode"
    if board.jobs[name].get("draft"):
        return draft_step(board, name)
    notes = handoff_notes(branch, name) if state == "gated" else []
    m = re.search(r"^Commit: (\w+)", git("show", f"{branch}:{notes[-1]}"), re.M) if notes else None
    if state == "gated":
        # `jig merge`'s own test: a branch moved past the commit its newest note names is refused.
        if not (m and unchecked_since(m.group(1), branch, board)):
            return "merge", "hubnode", hub, f"Job; on {MERGE_WORD}"
        # The board still says gated, so the gate's check would read as covering the new commits.
        step, who, session, _ = chain_step(board, name)
        return step, who, session, (f"Job; gated at {m.group(1)[:12]}, changed since: mark it "
                                    f"back; review-change, handoff, gate again")
    return chain_step(board, name)


def draft_step(board: "Board", name: str) -> tuple[str, str, str, str]:
    """next_step for a draft job (Draft): the spec, its read, then the merge."""
    tip = git("rev-parse", "-q", "--verify", f"refs/heads/{board.branch(name)}")
    if not tip or not git("rev-list", "--first-parent", tip, f"^{board.trunk}", "--"):
        return ("spec", "drafter", "new session",
                "Draft; the drafter (the investigator for a bug) commits the spec on the job's branch")
    read = draft_read(tip)
    if read and read_blocking(read):
        return ("spec", "drafter", "continue the drafter's session",
                f"Draft; the read left {read_blocking(read)} blocking finding(s): the drafter fixes "
                f"them, then the read is recorded again at the new tip")
    if read is None:
        return ("read", "reviewer", "fresh context",
                f"Draft; a fresh reader checks the draft against its sources and edits nothing "
                f"(`jig checkout review {name}`); the drafter fixes what it reports, the owner "
                f"or a live grant's holder sees both, then `jig reviewed` in the job's worktree")
    return "merge", "hubnode", "continue the hubnode", f"Draft; on {MERGE_WORD}"


def draft_read(tip: str) -> dict | None:
    """The newest read `jig reviewed` recorded at TIP, the commit a draft's merge lands, or None. A
    record with no settings is {}, a read all the same."""
    found = None
    for sha, data in review_log():
        if sha == tip:
            found = data
    return found


def read_blocking(read: dict | None) -> int:
    """The blocking findings a draft's read left: the drafter fixes them before the merge."""
    b = (read or {}).get("blocking")
    return b if isinstance(b, int) and b > 0 else 0


def draft_strays(board: "Board", name: str) -> list[str]:
    """What a draft job's branch changes outside the specs, staging and its owns."""
    owns = board.jobs[name].get("owns") or []
    changed = git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames",
                  f"{board.trunk}...{board.branch(name)}").splitlines()
    return [p for p in changed if not (p.startswith(SPECS) or p.startswith(f"{STAGING}/") or matches(p, owns))]


def chain_step(board: "Board", name: str) -> tuple[str, str, str, str]:
    """next_step for a job not gated, read from its branch."""
    trunk, branch = board.trunk, board.branch(name)
    hub = "continue the hubnode"
    if not git("rev-parse", "-q", "--verify", f"refs/heads/{branch}"):
        return "work", "worker", "new session", f"Job; no branch {branch} yet"
    chain = git("rev-list", "--first-parent", branch, f"^{trunk}", "--").splitlines()
    if not chain:
        return "work", "worker", "new session", "Job"
    notes = handoff_notes(branch, name)
    note = git("show", f"{branch}:{notes[-1]}") if notes else ""
    m = re.search(r"^Commit: (\w+)", note, re.M)
    if m and not unchecked_since(m.group(1), branch, board):
        if re.search(r"^Partial: yes", note, re.M):
            return ("work", *build_goes_on(builder(name, chain)), "Job; the spec's next part")
        scratch = gate_scratch(name)
        where = main_root() / scratch
        if not where.exists():
            return "gate", "hubnode", hub, f"Job; `jig gate {name}`"
        # Before the check log: a check of a checkout built from an older note covers nothing.
        stale = gate_holds(board, name, where)
        if stale:
            return "gate", "hubnode", hub, f"Job; {stale}"
        if not (where / CHECK).is_file():
            return "gate", "hubnode", hub, f"Job; {NO_CHECK}: `jig mark {name} gated`"
        if waits := gate_waits(board, name, where)[0]:
            return "gate", "checker", "new session", f"Job; {waits}"
        return "gate", "hubnode", hub, f"Job; checked: `jig mark {name} gated`"
    return review_step(board, name, branch, chain)


def review_step(board: "Board", name: str, branch: str, chain: list[str]) -> tuple[str, str, str, str]:
    """The review, fix or handoff step for CHAIN's commits: a scope's job passes only its current
    entry's, so the last entry's review is never taken for this one's."""
    found, held = last_review(chain), builder(name, chain)
    reviewer = ("reviewer", f"fresh context, the {held.role} starts it")
    # The owner's rulings may edit the spec, so only a change outside the specs is the fix.
    if held.bug and (not found or chain.index(found[0]) > chain.index(held.bug)) and not [
            f for f in changed_since(held.bug, branch, board) if not f.startswith(SPECS)]:
        return ("bug fix", *build_goes_on(held), "Bug; the worker builds the investigator's spec, one strike"
                if held.role == "worker" else "Bug; once the owner has ruled on its findings")
    if not found:
        return ("review-work", *reviewer, "Job; once the work's checks pass")
    reviewed, ran = found
    blocking = read_blocking(ran)
    if held.strikes >= STRIKES and not held.bugs:
        return "investigate", "investigator", "fresh context, the worker starts it", (
            f"Bug; a worker's third blocking review: {held.strikes} strikes, and the next review is refused")
    if held.strikes >= STRIKES:
        # The owner's step and no role's: starting one here is what the stop is for.
        return "stopped", "the owner", "says whether a second Bug runs", (
            f"{blocking} blocking finding{'s' if blocking != 1 else ''} left; {bug_stop(name, held)}")
    strike = "the investigator's one strike" if held.handed else f"strike {held.strikes}"
    if changed_since(reviewed, branch, board, review=True):
        flow = f"Fix, {strike}" if blocking and not held.bug else "Bug" if held.bug else "Fix or Sync"
        return ("review-change", *reviewer,
                f"{flow}; once the checks pass, of what changed since {reviewed[:12]}")
    if blocking:
        why = f"Fix, {strike}; {blocking} blocking finding{'s' if blocking != 1 else ''}"
        if held.handed:
            return f"work {held.n}", "worker", f"new session, from {fix_brief(name, held.n)}", why
        return ("fix", *build_goes_on(held), why)
    return ("handoff", *build_goes_on(held), "Job")


def build_goes_on(held: Builder) -> tuple[str, str]:
    """(who, session) for a step the build's holder takes in the session it has."""
    return held.role, f"continue work {held.n}" if held.role == "worker" else "continue the investigator's session"


def next_line(name: str, step: str, who: str, session: str, why: str) -> str:
    """One job's line of `jig next`. A step the hubnode starts, a new session or a draft's reader,
    carries "start it now": it starts when the step is due and asks no one; only the owner's
    words wait (FIXED_RULES). A job's reviewer is its builder's to start."""
    now = ", start it now" if session.startswith("new session") or session == "fresh context" else ""
    return f"{name}: {step} — {who}, {session}{now}" + (f" ({why})" if why else "")


def in_flight_line(spec: str, note: str) -> str:
    return f"{spec}: in flight, {note} is partial and no open job builds the rest: `jig open <job> --spec {spec}`"


def job_owed(root: Path, board: "Board", name: str, here: str) -> Owed:
    """The tests job NAME's change touches and still has to pass: in its gate's checkout while it holds
    the commit to gate, else on its branch, with what its own checkout (HERE) hasn't committed yet."""
    branch, where = board.branch(name), main_root() / gate_scratch(name)
    if where.exists() and not gate_holds(board, name, where):
        return gate_owed(board, where)
    since = git("merge-base", board.trunk, f"refs/heads/{branch}")
    tree = (worktree_tree(root) if branch == here else "") or tree_of(f"refs/heads/{branch}")
    return owed_tests(Ties(board.data), tree_of(since) if since else tree, tree)


def cmd_next(root: Path, args) -> int:
    """The next step of a job (this branch's, or each open job's on trunk): the node or role
    that does it, and whether it continues a session or starts one."""
    board = Board.load(root)
    if args.name:
        if args.name not in board.jobs:
            die(f"no job {args.name}")
        names, here = [args.name], ""
    else:
        here = board.job_for_branch(git("branch", "--show-current"))[0]
        names = [here] if here else list(board.jobs)
    flight = in_flight_specs(Snapshot(board.trunk), board) if not args.name and not here else []
    due = trunk_step(board) if not args.name and not here else None
    if not args.json:
        if not names:
            print("no open jobs: the next job starts at `jig open`")
        for f, note in flight:
            print(in_flight_line(f, note))
        if due:
            print(next_line(board.trunk, due[0], "checker", "new session", due[1]))
        if not names:
            return 0
    # Trunk's own check is a step with no job: it goes under the trunk's name, as its line does.
    steps = [{"job": board.trunk, "step": due[0], "who": "checker", "session": "new session", "why": due[1], "tests": []}] if due else []
    here = git("branch", "--show-current")
    for name in names:
        step = next_step(root, board, name)
        tests = owed_lines(job_owed(root, board, name, here))
        steps.append({"job": name, **dict(zip(("step", "who", "session", "why"), step)), "tests": tests})
        if not args.json:
            print("\n  ".join([next_line(name, *step), *tests]))
    if args.json:
        print(json.dumps({**args.envelope(), "next": steps, "in_flight": [{"spec": f, "note": n} for f, n in flight]}, indent=2))
        return 0
    if line := tests_unrun(root, board.data):
        print(line)
    return 0
