"""Merging a gated job, and cleaning up after it."""
from __future__ import annotations

import functools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from jig.base.paths import CHECK, CONFIG, DERIVE, DIR, JOBS, RULES_DIR, SPECS, STAGING
from jig.base.git import die, exists_at, git, matches, show_at, write_raw
from jig.base.files import read_text, run_repo_script, shell_word, write_text
from jig.board.board import Board, append_globs, is_meta
from jig.pages.glossary import sort_glossary
from jig.roadmap.plan import Snapshot, ensure_roadmap
from jig.roadmap.states import finished_specs, note_spec
from jig.decisions.numbers import number_placeholders
from jig.privacy.search import merge_privacy
from jig.reviews.sync import changed_since, run_setup, sync_resolutions
from jig.reviews.handoff import close_specs, handoff_notes
from jig.reviews.checkouts import remove_gate_scratch
from jig.reviews.checks import QUICK, check_due, tree_of, unchecked_since
from jig.reviews.runs import quick_result
from jig.reviews.steps import draft_read, draft_strays, read_blocking
from jig.grants.grants import grant_live_here
from jig.jobs.numbers import held_numbers, highest_on_trunk


def derived_files(root: Path, board: "Board") -> list[str]:
    """The paths the board's derived_files globs match, tracked or not, deleted or not."""
    globs = board.data.get("derived_files", [])
    if not globs:
        return []
    out = git("ls-files", "-z", cwd=str(root)) + "\0" + \
        git("ls-files", "--others", "--exclude-standard", "-z", cwd=str(root))
    return sorted({f for f in out.split("\0") if f and matches(f, globs)})


def run_derive(root: Path, board: "Board") -> tuple[int, list[str]]:
    """Run the repo's derive.sh on the merged tree and stage the paths the board declares
    derived, as they are now: what the merge commits is a state the repo named, never a guess
    at what the script touched. Staged even when it fails, so `git merge --abort` resets them.
    Returns its exit code and the derived files the merge commit changes."""
    script = root / DERIVE
    if not script.exists():
        return 0, []
    rc = run_repo_script(root, script)
    files = derived_files(root, board)
    if files:
        # Literal and from stdin: a name like `[slug].md` or `:x` is a path, and a long list
        # never meets the argument limit.
        p = subprocess.run(["git", "--literal-pathspecs", "add", "-A", "--pathspec-from-file=-",
                            "--pathspec-file-nul"], cwd=root, input="\0".join(files),
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode:
            die(f"git add {', '.join(files)}: {p.stderr.strip()}", 2)
    globs = board.data.get("derived_files", [])
    wrote = sorted(f for f in git("diff", "--cached", "--name-only", "-z", "HEAD", cwd=str(root)).split("\0")
                   if f and matches(f, globs))
    # A glob that matches nothing is most likely a typo (`docs/reference` for
    # `docs/reference/**`), and the outputs it meant stay out of every merge commit.
    now = derived_files(root, board)
    for g in globs if not rc else []:
        if not any(matches(f, [g]) for f in now):
            print(f"jig: derived_files glob {g} matches no file after {DERIVE} ran", file=sys.stderr)
    return rc, wrote


def setup_and_derive(root: Path, board: "Board", name: str) -> bool:
    """The merge's last writes before its commit: setup.sh, so derive.sh runs in an environment
    built from the merged manifests, then derive.sh. False when derive.sh failed."""
    run_setup(root)
    rc, wrote = run_derive(root, board)
    if rc:
        print(f"jig: {DERIVE} exited {rc}; the merge isn't committed. Fix it, then "
              f"`jig merge --number` and `git commit`; or `git merge --abort`, which puts "
              f"{name}'s entry back.", file=sys.stderr)
        return False
    if wrote:
        print(f"derived: {', '.join(wrote)}")
    # The merge started from a clean tree, so a tracked change left unstaged is setup.sh's or
    # an output derive_files doesn't name: neither is committed, and both leave trunk dirty.
    left = sorted(filter(None, git("diff", "--name-only", "-z", cwd=str(root)).split("\0")))
    if left:
        print(f"jig: changed and not committed: {', '.join(left)}. {DIR}/process/scripts/setup.sh must "
              f"leave tracked files alone; a file {DERIVE} writes goes in {CONFIG}'s derived_files. "
              f"`git checkout -- <files>` drops them.", file=sys.stderr)
    return True


def cmd_merge(root: Path, args) -> int:
    """Merge a job into trunk and delete its entry in the same commit: trunk never holds a
    merged job, and the merge commit is the record of it."""
    os.chdir(root)        # its git paths (the notes, the entry, derived files) are the whole repo's
    board = Board.load(root, working_tree=True)
    trunk, name = board.trunk, args.name
    if args.done:
        return merge_done(board, trunk)
    if not args.number:
        ensure_roadmap(root, trunk)
    if args.number:
        # The conflicted merge's last step before its commit: the ids it brings in get numbers.
        if not git("rev-parse", "-q", "--verify", "MERGE_HEAD"):
            die("no merge in progress: `jig merge <job>` numbers its ids itself")
        if git("diff", "--name-only", "--diff-filter=U"):
            die("resolve and `git add` the conflicted files first")
        for line in number_placeholders(root, trunk) or ["nothing to number"]:
            print(f"numbered {line}" if "→" in line else line)
        # The conflicted merge's last step before its commit, so it closes what a clean one does;
        # a merge stopped after its close (derive.sh failed) has its close in the index already.
        close_merged(root, board, trunk)
        sort_glossary(root)
        ok = setup_and_derive(root, board, "the job")
        if ok:
            print("then `git commit`, then `jig merge --done` right after it, before anything else, "
                  "which removes the job's worktree and branch")
        return 0 if ok else 1
    if not name:
        die("usage: jig merge <job> [-m msg] [--subject ids], or jig merge --number", 2)
    if git("branch", "--show-current") != trunk:
        die(f"merge from {trunk} (the hubnode's checkout)")
    if name not in board.jobs:
        die(f"no job {name}")
    draft = bool(board.jobs[name].get("draft"))
    # Gated is the record that the job's tests passed on the merge. A draft builds nothing for one to judge.
    if not draft and board.jobs[name].get("state") != "gated":
        die(f"job {name} is {board.jobs[name].get('state') or 'in no state'}, not gated: gate it first. "
            + (f"`jig gate {name}`, what it prints, then `jig mark {name} gated`" if check_due(board, name) else f"`jig gate {name}`, then `jig mark {name} gated`"))
    if git("status", "--porcelain", "--untracked-files=no"):
        die("commit or stash first: the merge commit carries the job and its entry, nothing else")
    # The merge stages whatever derived_files matches, so an untracked file there (a draft, a
    # stray output) would be committed as derived.
    globs = board.data.get("derived_files", [])
    stray = sorted(f for f in git("ls-files", "--others", "--exclude-standard", "-z",
                                  cwd=str(root)).split("\0") if f and matches(f, globs)) if globs else []
    if stray:
        die(f"untracked {', '.join(stray)} "
            f"{'matches' if len(stray) == 1 else 'match'} derived_files: remove or commit "
            f"{'it' if len(stray) == 1 else 'them'}")
    waiting = [d for d in board.jobs[name].get("after", []) if d in board.jobs]
    if waiting:
        die(f"R8 job {name} builds after {', '.join(waiting)}, which has not merged")
    branch = board.branch(name)
    if draft:
        # Its read is its only check, so it must be of what lands.
        tip = git("rev-parse", "-q", "--verify", f"refs/heads/{branch}")
        read = draft_read(tip) if tip else None
        if read is None:
            die(f"no read of {branch}'s tip is recorded: a fresh reader checks the draft against its "
                f"sources, the drafter fixes what it reports, then `jig reviewed` in {name}'s worktree")
        if read_blocking(read):
            die(f"the read of {branch}'s tip left {read_blocking(read)} blocking finding(s): the "
                f"drafter fixes them, then the read is recorded again at the new tip")
        if strays := draft_strays(board, name):
            die(f"draft job {name} builds nothing, but {branch} changes {', '.join(strays)}, outside "
                f"{SPECS}, {STAGING}/ and its owns: move that to a job of its own")
    # The gate checked the commit the latest note names; anything built since is unchecked.
    notes = [] if draft else handoff_notes(branch, name)
    if not notes and not draft:
        die(f"{name} has filed no handoff note on {branch}: hand off and gate it first")
    m = re.search(r"^Commit: (\w+)", git("show", f"{branch}:{notes[-1]}"), re.M) if notes else None
    gated = m.group(1) if m else branch
    since = [] if draft else unchecked_since(gated, branch, board)
    if since:
        die(f"{branch} has changed since the commit {notes[-1]} names ({', '.join(since[:5])}): "
            "hand off again and gate that, or merge the gated commit by hand")
    # What came since can break no test, but the quick check is where a page is checked.
    if not draft and (since := changed_since(gated, branch, board)) and exists_at(branch, CHECK):
        quick = quick_result(tree_of(branch))
        if not (quick and quick[0]):
            how = "failed" if quick else "hasn't run"
            die(f"{branch} adds {', '.join(since[:5])} to the commit {notes[-1]} names, and the quick check "
                f"{how} on its tip's files: "
                f"`(cd {shell_word(board.worktree(name))} && {QUICK})`, then merge again")
        if quick[1]:
            print(f"the quick check skipped {quick[1]}")
    # A job gated again and never marked may still have a gate checkout: nothing of it stays behind.
    remove_gate_scratch(name, f"`jig merge {name}`")
    # The subject ends in `merge <job>` either way: the gate's deleted-branch fallback finds
    # the job by it. A caller who already wrote it out isn't given it twice.
    subject = args.subject or ""
    if not re.search(rf"(?:^|: )merge {re.escape(name)}$", subject):
        subject = (f"{subject}: " if subject else "") + f"merge {name}"
    msg = subject + (f"\n\n{args.message}" if args.message else "")
    # A merge on a grant's word names it, so `jig grant --review` lists it and the commit hook
    # refuses it once the grant has ended.
    if getattr(args, "grant", None):
        live = grant_live_here()
        if not live or live[1]["id"] != args.grant:
            die(f"no live grant {args.grant} covers this repo (`jig grant --status`): merge on the owner's word")
        msg += f"\n\nGrant: {args.grant}"
    held = merge_privacy(root, msg)
    if held:
        die(f"the merge message holds {', '.join(held)}, which no commit holds ({RULES_DIR}/rules-workflow.md, "
            "What a push may hold): reword it", 2)
    p = subprocess.run(["git", "merge", "--no-ff", "--no-commit", "-m", msg, branch],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    merging = bool(git("rev-parse", "-q", "--verify", "MERGE_HEAD"))
    if p.returncode and not merging:
        die(f"git merge {branch}: {(p.stderr or p.stdout).strip()}")
    conflicted = git("diff", "--name-only", "--diff-filter=U").splitlines()
    appends = [f for f in conflicted if matches(f, append_globs(board))]
    resolved = sync_resolutions(branch, appends) if p.returncode and appends == conflicted else None
    if resolved:
        # Taken from a replay of the job's sync, not resolved here: on trunk the job is
        # `theirs`, and the rows must come out as the sync and the gate order them.
        for f, text in resolved.items():
            write_raw(Path(f), text)
            git("add", "--", f, check=True)
        # --no-edit keeps the comment lines git added for the conflicts it saw; none is left.
        merge_msg = Path(git("rev-parse", "--path-format=absolute", "--git-path", "MERGE_MSG"))
        write_text(merge_msg, re.sub(r"\n*# Conflicts:\n(#\t.*\n)*", "\n", read_text(merge_msg)))
        print(f"resolved {', '.join(appends)} as `jig sync` would: trunk's lines, then {name}'s")
        p.returncode = 0
    elif p.returncode and appends:
        # Anything sync would stop on is the job's to resolve, beside its checks.
        git("merge", "--abort")
        die(f"merging {branch} conflicts in append files ({', '.join(appends)}): "
            f"`jig sync` the job, then merge again")
    # A job holding a later number of a counter this one used lands after it: its numbers
    # were reserved past this one's, and syncing first shows it what trunk now holds.
    used = held_numbers(board.jobs[name])
    later = []
    for on, ol in board.jobs.items():
        if on == name:
            continue
        for k, nums in held_numbers(ol).items():
            if used.get(k) and any(n > max(used[k]) for n in nums):
                later.append(f"job {on} holds {k} {', '.join(map(str, sorted(nums)))}, after "
                             f"{name}'s {', '.join(map(str, sorted(used[k])))}: it syncs before "
                             "its next handoff")
    # Only what this merge passes: a number passed before was named then, and may be replaced by now.
    for k, spec in (board.data.get("reserve") or {}).items():
        holders = [(on, n) for on, ol in board.jobs.items() if on != name
                   for n in sorted(held_numbers(ol).get(k, ()))]
        if holders:
            was, now = highest_on_trunk(board, k, spec), highest_on_trunk(board, k, spec, branch)
            later += [f"job {on}'s {k} {n} is passed: {trunk} has {now}. Run `jig reserve {on} {k}` and commit "
                      f"{JOBS}; then {on} syncs and renumbers" for on, n in holders if was < n < now]
    board.jobs.pop(name)
    board.save()
    git("add", "--", JOBS, check=True)
    # A branch writes D-?<slug>, so no job waits on the hubnode for a number: they are given
    # here, in the merge commit, where no two branches can take the same one.
    numbered = [] if p.returncode else number_placeholders(root, trunk)
    if not p.returncode:
        sort_glossary(root)
    snap = Snapshot(where="index")
    # A merged job leaves nothing in flight: its spec and bug specs leave in the merge commit,
    # their scopes kept on the note. A conflicted merge closes at `jig merge --number` instead.
    closed = [] if p.returncode else close_specs(
        finished_specs(snap, board, name, job_specs(branch, name, trunk)), snap)
    if p.returncode:
        print(f"conflicts merging {branch}; {name}'s entry is already deleted in the index. "
              f"Resolve these, `git add` each, `jig merge --number` (it numbers the job's "
              f"D-?<slug> ids and runs setup.sh and derive.sh), `git commit`, then `jig merge --done` "
              f"right after it (it removes {name}'s worktree and branch):",
              file=sys.stderr)
        for f in conflicted:
            print(f"  {f}", file=sys.stderr)
        for l in later:
            print(l)
        return 1
    for line in numbered:
        print(f"numbered {line}")
    for line in closed:
        print(line)
    # git runs post-merge only for a merge it commits itself, not this one.
    # This commit isn't a merge, so a metarepo's M4 would refuse derived files in it, and derive
    # doesn't run. A hand merge brought the job's sources in without it, so they may be stale.
    if not merging:
        run_setup(root)
        if board.data.get("derived_files"):
            now = "" if is_meta(root) else f", or run {DERIVE} and commit now"
            print(f"jig: {DERIVE} didn't run: a hand merge leaves derived files stale until the "
                  f"next `jig merge`{now}", file=sys.stderr)
    elif not setup_and_derive(root, board, name):
        return 1
    # msg opens with its subject; the suffix ends that line, not the body's last one.
    commit = ["git", "commit", "-q", "--no-edit"] if merging else \
        ["git", "commit", "-q", "-m", f"{subject}: already in {trunk}, entry deleted{msg[len(subject):]}"]
    if subprocess.run(commit).returncode:
        # A refusal of the job's own change (a page's form, say) is the job's to fix: amended
        # on trunk, the fix would never be gated.
        print(f"the merge isn't committed. If the hook refused {name}'s own change, `git merge "
              f"--abort`, which puts {name}'s entry back, fix it on {branch}, and hand "
              f"off and gate again; if it refused the merge alone, fix that, then `git commit`, "
              f"then `jig merge --done` right after it",
              file=sys.stderr)
        return 1
    print(f"merged {name}; its entry is gone from {JOBS} in the same commit. Sync the clean jobs.")
    clean_up_job(name, branch)
    delete_remote_branch(trunk, branch)
    # Sessions are the host's, so jig only says it: the hubnode closes them with its tool.
    print(f"close the sessions that worked on {name}")
    for l in later:
        print(l)
    return 0


def merge_done(board: "Board", trunk: str) -> int:
    """After a conflicted merge finished by hand (`jig merge --number`, `git commit`): remove the
    merged job's worktree and branch as a clean `jig merge` does, so the hand-finished merge's
    last jig step is the one that removes them."""
    if git("branch", "--show-current") != trunk:
        die(f"`jig merge --done` runs on {trunk}, after the merge's `git commit`")
    if git("rev-parse", "-q", "--verify", "MERGE_HEAD"):
        die("the merge isn't committed yet: `git commit`, then `jig merge --done`")
    m = re.search(r"(?:^|: )merge (\S+)$", git("log", "-1", "--format=%s", "HEAD"))
    second = git("rev-parse", "-q", "--verify", "HEAD^2")
    if not (m and second):
        die(f"HEAD is no job's merge commit: `jig merge --done` follows the `git commit` of a "
            f"conflicted `jig merge <job>`")
    name = m.group(1)
    try:
        job = json.loads(show_at("HEAD^1", JOBS) or "{}").get(name)
    except ValueError:
        job = None
    if not isinstance(job, dict) or name in json.loads(show_at("HEAD", JOBS) or "{}"):
        die(f"HEAD's merge of {name} didn't delete an entry for it: it isn't `jig merge`'s")
    branch = job.get("branch") or name
    tip = git("rev-parse", "-q", "--verify", f"refs/heads/{branch}")
    if tip and subprocess.run(["git", "merge-base", "--is-ancestor", tip, "HEAD"]).returncode:
        die(f"{branch} has commits HEAD's merge doesn't hold: they would be lost. Merge them, or "
            f"look at them, first")
    clean_up_job(name, branch)
    print(f"close the sessions that worked on {name}")
    return 0


def job_specs(rev: str, name: str, trunk: str) -> set[str]:
    """The specs this run of job NAME handed off, by its notes on REV that TRUNK doesn't have: a
    job opened again under an earlier one's name inherits that one's notes, and its specs."""
    return {note_spec(m.group(1)) for n in handoff_notes(rev, name) if not git("cat-file", "-t", f"{trunk}:{n}")
            if (m := re.search(r"^Spec: (\S+)", git("show", f"{rev}:{n}"), re.M))}


def close_merged(root: Path, board: "Board", trunk: str) -> None:
    """In a merge being finished by hand, close what its job leaves, as a clean merge does:
    the job is named by the merge's subject, and its notes are on MERGE_HEAD."""
    first = read_text(Path(git("rev-parse", "--path-format=absolute", "--git-path", "MERGE_MSG"))).split("\n", 1)[0]
    m = re.search(r"(?:^|: )merge (\S+)$", first)
    if not m:
        return
    # The merged job's entry is gone from the index, but HEAD, trunk before the merge, has it.
    try:
        job = json.loads(show_at("HEAD", JOBS) or "{}").get(m.group(1)) or {}
    except ValueError:
        job = {}
    if job and git("config", f"branch.{trunk}.remote"):
        print(f"after `git commit`, the push of {trunk} deletes {job.get('branch') or m.group(1)} on "
              f"{trunk}'s remote, if the merge holds its tip there")
    snap = Snapshot(where="index")
    lines = close_specs(finished_specs(snap, board, m.group(1), job_specs("MERGE_HEAD", m.group(1), trunk)), snap)
    for line in lines:
        print(line)


def clean_up_job(name: str, branch: str) -> None:
    """After a job's merge commit: remove its worktree when nothing is left in it, then its
    branch, which the merge holds. Anything left (an uncommitted edit, an untracked file) is
    named and nothing is removed: it may be work no commit carries."""
    where = None
    for block in git("worktree", "list", "--porcelain").split("\n\n"):
        lines = block.splitlines()
        if f"branch refs/heads/{branch}" in lines:
            where = lines[0].removeprefix("worktree ")
    if where:
        left = git("status", "--porcelain", cwd=where)
        if left:
            print(f"left {where} and its branch {branch}: it holds {len(left.splitlines())} "
                  f"uncommitted or untracked file(s). Save what matters, then `git worktree "
                  f"remove {shell_word(where)}` and `git branch -d {shell_word(branch)}`")
            return
        # git status leaves ignored files out, and the removal deletes them: name what goes.
        ignored = git("ls-files", "--others", "--ignored", "--exclude-standard", "--directory",
                      cwd=where).splitlines()
        p = subprocess.run(["git", "worktree", "remove", where], capture_output=True, text=True, encoding="utf-8")
        if p.returncode:
            print(f"left {where} and its branch {branch}: git worktree remove: "
                  f"{(p.stderr or p.stdout).strip()}")
            return
    p = subprocess.run(["git", "branch", "-d", branch], capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        print(f"left the branch {branch}: git branch -d: {(p.stderr or p.stdout).strip()}")
        return
    print(f"removed {name}'s " + ("worktree and " if where else "") + f"branch {branch}")
    if where and ignored:
        print(f"  with the worktree went {len(ignored)} ignored file(s) or folder(s): "
              + ", ".join(ignored[:5]) + (", …" if len(ignored) > 5 else ""))


def delete_merged_branches(remote: str, trunk: str, refs: list) -> None:
    """In the hubnode's push of trunk: the remote branch of each job merged in the commits it
    carries goes as `jig merge` deletes it. Until a merge finished by hand was committed, trunk's
    board held the job, and `jig merge --done`
    removes only the local worktree and branch. A clean merge already deleted its own."""
    merged = {}
    for _, sha, there, _ in refs:
        if there != f"refs/heads/{trunk}" or set(sha) == {"0"}:
            continue
        for m in git("rev-list", "--merges", "--first-parent", sha, "--not", f"--remotes={remote}").splitlines():
            job = re.search(r"(?:^|: )merge (\S+)$", git("log", "-1", "--format=%s", m))
            try:
                entry = json.loads(show_at(f"{m}^1", JOBS) or "{}").get(job.group(1)) if job else None
            except ValueError:
                entry = None
            if isinstance(entry, dict):
                merged[entry.get("branch") or job.group(1)] = m
    if not merged:
        return
    # One read of the remote for every branch, not one per merge.
    p = subprocess.run(["git", "ls-remote", "--heads", remote], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    heads = {r.removeprefix("refs/heads/"): s for s, r in (l.split("\t", 1) for l in p.stdout.splitlines() if "\t" in l)}
    for branch, m in merged.items():
        if branch in heads:
            delete_remote_branch(trunk, branch, remote=remote, holder=m, tip=heads[branch], out=sys.stderr)


def delete_remote_branch(trunk: str, branch: str, remote: str = "", holder: str = "HEAD",
                         tip: str | None = None, out=None) -> None:
    """After a job's merge commit HOLDER: delete its branch on trunk's remote, where the owner
    pushed it. The merge commit holds every commit of it, and nothing reads a
    merged job's branch again. A tip the merge doesn't hold (pushed after the gate) is left,
    named: it may be work no commit on trunk carries. A failure leaves the merge as it is."""
    say = functools.partial(print, file=out or sys.stdout)
    remote = remote or git("config", f"branch.{trunk}.remote")
    if not remote:
        return
    retry = f"`git push {shell_word(remote)} --delete {shell_word(branch)}`"
    if tip is None:
        p = subprocess.run(["git", "ls-remote", "--heads", remote, f"refs/heads/{branch}"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if p.returncode:
            say(f"couldn't read {remote} for the branch {branch}: {(p.stderr or p.stdout).strip()}. "
                f"If it is there, {retry}")
            return
        tip = p.stdout.split()[0] if p.stdout.split() else ""
    if not tip:
        return
    if subprocess.run(["git", "merge-base", "--is-ancestor", tip, holder], capture_output=True).returncode:
        say(f"left {branch} on {remote}: its tip {tip[:12]} isn't in {trunk}'s merge. Fetch it and "
            f"see what it holds, then {retry}")
        return
    # Leased to the tip just tested: a push since then is left on the remote.
    p = subprocess.run(["git", "push", "-q", f"--force-with-lease=refs/heads/{branch}:{tip}", remote, "--delete", branch],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode and "stale info" in p.stderr + p.stdout:
        # The plain retry has no lease: run blind, it would delete the commit the lease kept.
        say(f"left {branch} on {remote}: it moved past {tip[:12]} after it was read, and the merge may not "
            f"hold its tip. Fetch it and see what it holds")
        return
    if p.returncode:
        say(f"left {branch} on {remote}: git push --delete: {(p.stderr or p.stdout).strip()}. "
            f"The merge stands; {retry}")
        return
    say(f"removed the branch {branch} on {remote}")
