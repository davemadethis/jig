"""The rules a commit is judged by, run in one place."""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from jig.base.paths import (
    CHANGELOG, CHECK, CHECK_TEMPLATE, CONFIG, DECISIONS_INDEX, DIR, EXPORT, FIRMWARE_RULES, GLOSSARY, JOBS, LOG, ROADMAP,
    is_idea, is_record)
from jig.base.git import (
    at_rev, changed_paths, differing, git, in_index, is_main_worktree, main_root, matches,
    merging_commits, on_trunk, since_trunk, tracked, worktrees_dir)
from jig.base.files import file_safe
from jig.board.board import Board, KIND_NAMES, config_of, docs_only, gone_key_rules
from jig.board.map import SYSTEMS, checks_need_script, systems_problems, with_map
from jig.family.family import family_problems, kind_of, links_of, load_meta, unmoved_family
from jig.workflows.roles import role_settings
from jig.systems.owners import coverage_rules, frozen_rules, frozen_systems
from jig.pages.homes import homes_rules
from jig.pages.checks import heading_rules, page_form_rules, stray_rules
from jig.pages.findings import REMAP, contradiction_fix, remap_contradictions
from jig.pages.glossary import term_owners
from jig.pages.tuneup import snooze_problems
from jig.roadmap.states import family
from jig.roadmap.held import entries_rules
from jig.roadmap.edit import glossary_rules, roadmap_rules
from jig.decisions.ledgers import ideas_rules, workaround_rules
from jig.decisions.records import LOG_HEAD, log_line_rule, log_rules, only_grows
from jig.decisions.numbers import numbers_given
from jig.cites.cites import cites_rules
from jig.staging.items import item_rules
from jig.staging.staging import attachment_rules
from jig.data.data import DEV_MARK, d23_problems, data_config_problems
from jig.reviews.gate import pair_problem
from jig.export.export import classify_rules
from jig.jobs.numbers import held_numbers, reserved_refusals
from jig.jobs.docs_only import meta_rules
from jig.hooks.text import boundary_rules, documents_rules


def existed_on_trunk(trunk: str, path: str) -> bool:
    return bool(git("ls-tree", "-r", "--name-only", trunk, "--", path))


def jobs_carried(board: Board, branch: str, name: str | None) -> list[str]:
    """The jobs whose work the change here is: NAME, on its own branch; on trunk, those a merge in
    progress brings in; on a detached HEAD off trunk, the gate's scratch checkout, the job it is of.
    A detached trunk carries none, or a fast-forward could take onto it what is only a job's."""
    if name:
        return [name]
    ahead = lambda rev, of: subprocess.run(["git", "merge-base", "--is-ancestor", rev, of],
                                           capture_output=True).returncode != 0
    if branch == board.trunk:
        tips = set(merging_commits())
        at_tip = [n for n in board.jobs if tips
                  and git("rev-parse", "-q", "--verify", f"refs/heads/{board.branch(n)}") in tips]
        # A gated commit its branch has since moved past is the job's all the same.
        return at_tip or [n for n in board.jobs if any(not ahead(t, f"refs/heads/{board.branch(n)}") for t in tips)]
    head = "" if branch else git("rev-parse", "HEAD")
    if not head or not ahead(head, board.trunk):
        return []
    return [n for n in board.jobs if not ahead(head, f"refs/heads/{board.branch(n)}")]


def check_rules(root: Path, board: Board, *, staged: bool) -> list[str]:
    """Return a list of refusals. Empty means pass."""
    out: list[str] = []
    branch = git("branch", "--show-current")
    trunk = board.trunk
    name, job = board.job_for_branch(branch)
    paths = changed_paths(trunk, staged)
    guarded = changed_paths(trunk, staged, removed=True)
    meta = load_meta(trunk)
    if meta is not None:
        out += meta_rules(board, staged)
    # C2: a repo whose text others hold keeps a changelog line for each change.
    if board.data.get("held") is True and not merging_commits():
        out += log_line_rule(trunk, staged)
    out += cites_rules(trunk, staged)
    records = [p for p in guarded if is_record(p) or is_idea(p) or p == DECISIONS_INDEX]
    if LOG in guarded or records:
        out += log_rules(trunk, staged, on_trunk(trunk, branch))
    # A glossary change re-checks the ideas' labels: a term dropped or
    # renamed re-points the label in the same commit.
    if any(is_idea(p) for p in guarded) or GLOSSARY in guarded:
        out += ideas_rules(trunk, staged, on_trunk(trunk, branch))

    # R1 the trunk checkout stays on trunk (only when jobs are open: solo, one checkout
    # with a feature branch is normal and nobody else's tree is being moved)
    if board.open_jobs() and is_main_worktree(root) and branch and branch != trunk:
        out.append(
            f"R1 the {trunk} checkout stays on {trunk}; it is on {branch}. "
            f"Work in a worktree: {worktrees_dir()}/{branch}"
        )

    # R5 the board is the hubnode's.
    for f in (CONFIG, SYSTEMS, JOBS):
        if f in guarded and branch != trunk:
            out.append(f"R5 the board is the hubnode's: {f} is edited on {trunk} only")
    # A phase or a scope is the owner's decision: the roadmap changes on trunk alone.
    if ROADMAP in guarded and branch != trunk:
        out.append(f"R5 the roadmap is the owner's: {ROADMAP} is edited on {trunk} only")
    if meta is not None and (GLOSSARY in paths or ROADMAP in paths):
        now = term_owners(in_index(GLOSSARY, staged))
        if GLOSSARY in paths and branch == trunk:
            # A product's term and the phases it owns land in one merge: its
            # headings are read by the commit's own glossary, as by the commit's own roadmap.
            family(main_root(), trunk).owners = now
    if GLOSSARY in paths or meta is not None and ROADMAP in paths:
        out += glossary_rules(meta is not None, staged)
    out += roadmap_rules(board, branch, staged, paths, guarded)
    out += item_rules(trunk, branch, staged, guarded)
    if branch == trunk and staged:
        out += entries_rules(board, paths, guarded)
        out += attachment_rules(staged)
    if CONFIG in paths:
        out += gone_key_rules(staged)
    out += boundary_rules(trunk, branch, staged, paths, meta, board.data.get("not_docs") or [])
    out += page_form_rules(root, board, trunk, staged, guarded)
    out += stray_rules(root, with_map(dict(board.data), in_index(SYSTEMS, staged)), trunk, staged)
    out += heading_rules(trunk, staged, paths, board.data.get("not_docs") or [])
    if CONFIG in paths and (raw := in_index(CONFIG, staged)):
        try:
            new_cfg = json.loads(raw)
            out += role_settings(new_cfg)[1]
            out += family_problems(new_cfg) if isinstance(new_cfg, dict) else []
            out += data_config_problems(new_cfg) if isinstance(new_cfg, dict) else []
            out += snooze_problems(new_cfg) if isinstance(new_cfg, dict) else []
            if isinstance(new_cfg, dict) and new_cfg.get("firmware", True) is not True:
                out.append(f"{CONFIG}: `firmware` must be true, or left out: listed `boards` turn "
                           f"{FIRMWARE_RULES} on too, so false would turn nothing off")
        except ValueError as e:
            out.append(f"{CONFIG} is not JSON: {e}")
    # A private repo that exports classifies every file it tracks for each entry of its list, judged
    # by the config this commit leaves (rules-export.md).
    cfg = config_of(in_index(CONFIG, staged)) if CONFIG in paths else board.data
    if CONFIG not in paths and (unmoved := unmoved_family(cfg)):
        out.append(unmoved)    # a commit of the config itself is gone_key_rules' to refuse
    # An empty file is still a list, one that can't be read.
    if git("ls-files", "--", EXPORT):
        out += classify_rules(staged, in_index(EXPORT, staged), links_of(cfg).visibility)
    if SYSTEMS in paths and (raw := in_index(SYSTEMS, staged)):
        out += systems_problems(raw)
    if {SYSTEMS, CHECK} & set(guarded) and not in_index(CHECK, staged):
        if keys := checks_need_script(config_of(in_index(SYSTEMS, staged))):
            out.append(f"{SYSTEMS}: {', '.join(keys)}: this repo has no {CHECK}, so nothing would run it: copy "
                       f"{CHECK_TEMPLATE} there and put a command in its quick part")
    # Genre folders are a metarepo's docs tree alone: judged by the config as this commit leaves it.
    if (SYSTEMS in paths or CONFIG in paths) and "genres" in config_of(in_index(SYSTEMS, staged)):
        conf = config_of(in_index(CONFIG, staged)) or board.data
        if not docs_only(conf):
            out.append(f"{SYSTEMS}: `genres` names a metarepo's genre folders, and this is {KIND_NAMES[kind_of(conf)]}: remove it")
    out += coverage_rules(trunk, staged, paths)
    # The homes (rules-docs.md, Homes): a document taken in leaves its map entry, a guide restates
    # nothing its sources hold, and an invariant is stated in promises.md, never on a page.
    out += documents_rules(trunk, staged, guarded)
    out += homes_rules(trunk, staged, paths)
    # A remap that keeps a page where survey moves it overrides jig's rule: the owner's
    # exception must be on record first, or one line of prose approves it unseen.
    if REMAP in paths and (raw := in_index(REMAP, staged)):
        cfg = board.data
        if (CONFIG in paths or SYSTEMS in paths) and branch == trunk:
            try:
                cfg = with_map(json.loads(in_index(CONFIG, staged)), in_index(SYSTEMS, staged))
            except ValueError:
                pass
        out += [f"the remap contradicts survey: {contradiction_fix(c, trunk)}"
                for c in remap_contradictions(root, tracked(root), cfg, raw)]

    # R7 a workaround's comment and its record stay in step — job or not; code only, prose may
    # quote it. Only the marker right after a comment opener is the comment the rule names: a
    # string or regex that mentions it isn't. jig's own checker is skipped too, since the previous
    # checker, which may match the marker anywhere, judges every update of it.
    out += workaround_rules(trunk, staged, guarded)

    # D23 (rules-data.md) a migration that drops or deletes carries the owner's word and a restore
    # point: a second migration can't bring back what it removed. Read by the config this commit leaves.
    data_cfg = (config_of(in_index(CONFIG, staged)) if CONFIG in paths else board.data).get("data")
    if isinstance(data_cfg, dict) and data_cfg.get("migrations"):
        for f in paths:
            if matches(f, data_cfg["migrations"]) and (text := in_index(f, staged)):
                out += d23_problems(f, text)
                if (at := text.find(DEV_MARK)) >= 0:
                    out.append(f"D19 {f}:{text.count(chr(10), 0, at) + 1} holds `{DEV_MARK}`, the development "
                               "database's mark: a database built from the migrations must never carry it")

    # R6 on a job branch always; on trunk only while jobs are open, since solo
    # there is nobody to collide with and the numbers are yours
    held: dict[str, set[int]] = {}
    carried = jobs_carried(board, branch, name)
    who = "the job being merged" if carried and branch == trunk else f"job {carried[-1] if carried else name}"
    for n in carried:
        for k, v in held_numbers(board.jobs[n]).items():
            held.setdefault(k, set()).update(v)
    if job is None and branch == trunk:
        # The numbers the merge itself gave the job's new entries are the job's too.
        given = numbers_given(trunk) if merging_commits() else set()
        for k, v in (board.data.get("reserve") or {}).items():
            if given and isinstance(v, dict) and matches(LOG, v.get("files") or []):
                held.setdefault(k, set()).update(given)
    # Working alone the numbers are yours, but a second migration 17 still breaks a database:
    # "unique" applies with no jobs open too.
    out += reserved_refusals(root, board, held, who, staged,
                             takes=job is not None or bool(board.open_jobs()))

    # R9 a frozen system's code changes only in a job holding the owner's waiver. Judged as the
    # branch's squash would be too: a commit putting a file back as trunk had it is how a job without
    # a waiver leaves the system alone again.
    # A merge into trunk also carries what derive.sh rewrote: a derived file is built from other
    # files, and those are what a freeze protects.
    differs = differing(trunk, since_trunk(trunk), *(["--cached"] if staged else [])) if frozen_systems(board.data) else set()
    derived = board.data.get("derived_files") or [] if branch == trunk and merging_commits() else []
    out += frozen_rules(board, carried, [p for p in guarded if p in differs and not matches(p, derived)])

    if job is None:
        if branch and branch != trunk and board.open_jobs():
            out.append(
                f"R2 branch {branch} is on no job. Ask the hubnode to open one, "
                f"or work on {trunk}"
            )
        return out

    # R2 a job is built in its worktree
    wt = board.worktree(name)
    expect = (main_root() / wt).resolve()
    here = Path(git("rev-parse", "--show-toplevel")).resolve()
    if expect.exists() and here != expect:
        out.append(f"R2 job {name} is built in {wt}, not here")

    common = board.data.get("common", [])
    owns, shares = job.get("owns", []), job.get("shares", [])
    others = {n: l for n, l in board.open_jobs().items() if n != name}

    # A note's pair lines are answered when committed, not first at the gate: the gate is
    # the costliest place to find a blank. Only this job's own notes: a sync brings in other
    # jobs' notes, which this job can't fix.
    own = re.compile(rf"{re.escape(file_safe(name))}-\d{{4}}-\d{{2}}-\d{{2}}(?:-\d+)?\.md")
    if staged:
        for p in git("-c", "core.quotePath=false", "diff", "--cached", "--name-only",
                     "--diff-filter=AM", "--", f"{DIR}/process/handoffs/").splitlines():
            if not own.fullmatch(Path(p).name):
                continue
            sec = re.search(r"^## Fold-in\n(.*?)(?=^## |\Z)", in_index(p, staged), re.S | re.M)
            for l in (sec.group(1).splitlines() if sec else []):
                if why := pair_problem(l):
                    out.append(f"{p}: fold-in line `{l.strip()}`: {why}")

    for p in guarded:
        if p.startswith(f"{DIR}/process/handoffs/"):
            continue
        # R4 another open job's owns wins, even over this job's lists
        for on, ol in others.items():
            if matches(p, ol.get("owns", [])):
                out.append(f"R4 {p} is owned by job {on}: ask the hubnode before touching it")
                break
        else:
            # Any job may record a decision or a change, whatever its lists say, since C2 asks
            # a metarepo job for its line: a new record, a record's status line (record_rules
            # judges both), an idea, which changes in place, and lines added to the changelog,
            # which a rewrite would take others' lines with.
            if is_record(p) or is_idea(p):
                continue
            if p == CHANGELOG:
                since = since_trunk(trunk)
                was = at_rev(since, CHANGELOG)
                # A release log the repo kept before jig is the repo's until adoption makes it jig's.
                if only_grows(was, in_index(CHANGELOG, staged)) or (was and LOG_HEAD not in was):
                    continue
                out.append(f"R3 {CHANGELOG}: a job adds lines to the changelog; it rewrites none")
                continue
            # R3 only this job's files, or a file new to the repository. Removing a file is
            # changing it: one trunk has must be declared; one only this job added never was trunk's.
            if matches(p, owns) or matches(p, shares) or matches(p, common):
                continue
            if not existed_on_trunk(trunk, p):
                continue
            out.append(f"R3 {p} is not job {name}'s: ask the hubnode to add it to shares")

    return out


def cmd_rules(root: Path, args) -> int:
    board = Board.load(root)
    refusals = check_rules(root, board, staged=args.staged)
    for r in refusals:
        print(r)
    if not refusals:
        print("ok")
    return 1 if refusals else 0
