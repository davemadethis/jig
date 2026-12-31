"""The gate: whether a handoff can merge."""
from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

from jig.base.paths import CHECK, CITES, DECISIONS, DIR, IDEAS, NO_CHECK, SPECS
from jig.base.git import die, differing, git, main_root, matches, show_at
from jig.base.files import python, runs_itself, shell_word
from jig.board.board import Board
from jig.items.specs import bug_for, spec_section
from jig.items.items import is_spec
from jig.workflows.roles import MERGE_WORD, role_settings
from jig.systems.owners import board_pages, frozen_rules, page_globs
from jig.pages.checks import board_refusals
from jig.roadmap.plan import ensure_roadmap
from jig.decisions.records import edited_decisions, entries_at, log_entries
from jig.decisions.touches import (
    SELF, pair_line, peers_of, superseded_ids, touch_names, touching, touching_entries)
from jig.cites.cites import cites_report
from jig.reviews.sync import changed_since, merge_trunk
from jig.reviews.handoff import handoff_notes
from jig.reviews.checkouts import (
    abandon_gate_merge, gate_scratch, remove_checkout, remove_gate_scratch)
from jig.reviews.checks import check_removed
from jig.reviews.steps import last_review, read_blocking


def review_shortfall(root: Path, branch: str, name: str, note: str) -> str:
    """What the note's review fell short of in the spec's Roles section, or "". A warning
    for now: it becomes a refusal only if weak reviews keep reaching the gate."""
    # The board's spec before the note's, and trunk's copy before the branch's, so a branch
    # can't edit what it is judged by. Only a spec trunk lacks (solo work) is read from the
    # branch.
    trunk_board = Board.load(root)
    m = re.search(r"^Spec: (\S+)", note, re.M)
    paths = [(trunk_board.jobs.get(name) or {}).get("spec") or "", m.group(1) if m else ""]
    text = ""
    for path in filter(None, paths):
        text = git("show", f"{trunk_board.trunk}:{path}") or git("show", f"{branch}:{path}")
        if text:
            break
    # Review-change runs at the reviewer's line of the spec's `## Roles`.
    sec = spec_section(text, "Roles")
    out = []
    for step, label, lines in (("review", "Review", ("reviewer",)),
                               ("review-change", "Review-change", ("reviewer",))):
        if label != "Review" and not re.search(rf"^(?:{label}):", note, re.M):
            break
        asked = None
        for line in lines:
            asked = asked or (re.search(rf"^{line}: tier (\d+), effort (\d+)", sec, re.M)
                              if sec else None)
        if not asked:
            continue
        want = f"the spec asks for tier {asked.group(1)}, effort {asked.group(2)}"
        got = re.search(rf"^(?:{label}): tier (\d+), effort (\d+)", note, re.M)
        if not got:
            out.append(f"the {step}'s tier and effort are not recorded; {want}")
        elif int(got.group(1)) > int(asked.group(1)) or int(got.group(2)) > int(asked.group(2)):
            out.append(f"{step} ran at tier {got.group(1)}, effort {got.group(2)}; {want}")
    return "; ".join(out)


def proposed_added(trunk: str, commit: str) -> list[dict]:
    """The ideas COMMIT adds or changes beyond trunk that are proposed: a
    ruling the owner hasn't made, which the hubnode sends up while the job builds."""
    since = git("merge-base", trunk, commit)
    before = {e["id"]: e["block"] for e in log_entries(entries_at(since))} if since else {}
    return [e for e in log_entries(entries_at(commit))
            if e["status"].startswith("Proposed") and before.get(e["id"]) != e["block"]]


def cmd_gate(root: Path, args) -> int:
    """Hubnode-side verification. Prints what to run; refuses what it can decide."""
    board = Board.load(root, working_tree=True)
    trunk = board.trunk
    ensure_roadmap(root, trunk)
    name = args.name or git("branch", "--show-current") or trunk
    job = board.jobs.get(name)
    if args.name and job is None:
        die(f"no job {args.name}")
    if (job or {}).get("draft"):
        die(f"{name} is a draft job: no note, gate or check. Once its read is recorded at its tip, "
            f"`jig merge {name}` on {MERGE_WORD}")
    bad = []
    for dep in (job or {}).get("after", []):
        if dep in board.jobs:
            bad.append(f"R8 job {name} builds after {dep}, which has not merged")
    branch = board.branch(name) if job is not None else name
    notes = handoff_notes(branch, name)
    if not notes:
        bad.append(f"{name} has filed no handoff note on {branch}: run `jig handoff`")
    for b in bad:
        print(b, file=sys.stderr)
    if bad:
        return 1
    note = notes[-1]
    body = git("show", f"{branch}:{note}")
    sec = re.search(r"^## Fold-in\n(.*?)(?=^## )", body, re.S | re.M)
    if sec:
        # Every open line says why it is open, so the fix is found on the first read: an answer's
        # own problem first, then a blank, then a board page's claim on the answer, then a box
        # left unticked on an answered line. Checklist items only — the instructions above them
        # contain ___ by design.
        # Code a registered board page covers runs on that board: "no page needed" is not an
        # answer for it. The note's UNOWNED line predates the board's docmap entry (trunk's,
        # read here), or was written by hand. An unregistered page has no such teeth.
        docmap = board.data.get("docmap") or {}
        open_lines = []
        for l in sec.group(1).splitlines():
            t = l.strip()
            if not t.startswith("- ["):
                continue
            why = pair_problem(l)
            if not why and "___" in t:
                why = "blank: replace ___ with its answer"
            if not why and (o := re.search(r"UNOWNED (.+?) — .*no page needed", t, re.I)):
                page = next((p for p in board_pages(board.data)
                             if matches(o.group(1), page_globs(docmap, p))), None)
                if page:
                    why = f"{page} is a board page covering it: code that runs on a board needs its page"
            unticked = t.startswith("- [ ]")
            if why and unticked:
                why += ", and tick the box"
            elif unticked:
                why = 'not ticked: answered lines read "- [x]"'
            if why:
                open_lines.append(f"{t}   <- {why}")
        if open_lines:
            print(f"the fold-in in {note} has open lines:", file=sys.stderr)
            for l in open_lines[:10]:
                print(f"  {l.strip()}", file=sys.stderr)
            if len(open_lines) > 10:
                print(f"  … and {len(open_lines) - 10} more", file=sys.stderr)
            return 1
    m = re.search(r"^Commit: (\w+)", body, re.M)
    commit = m.group(1) if m else branch
    if job is not None and (removed := check_removed(trunk, name, commit)):
        print(removed, file=sys.stderr)
        return 1
    unpaged = board_refusals(board.data, trunk, commit)
    if unpaged:
        for u in unpaged:
            print(u, file=sys.stderr)
        return 1
    # What a commit with the hooks off left, or a system frozen since. The board as trunk has it: a
    # waiver counts once committed.
    changed = differing(trunk, git("merge-base", trunk, commit), commit)
    if frozen := frozen_rules(Board.load(root), [name] if job is not None else [], sorted(changed)):
        for f in frozen:
            print(f, file=sys.stderr)
        return 1
    if job is not None:
        # `jig handoff` refused all this once; a note written by hand, or a review recorded since, went past it.
        found = last_review(git("rev-list", "--first-parent", commit, f"^{trunk}", "--").splitlines())
        if not found or changed_since(found[0], commit, board, review=True):
            print(f"no review of {commit[:12]} is recorded: `jig checkout review {name}`, then a new handoff", file=sys.stderr)
            return 1
        if read_blocking(found[1]):
            print(f"the review of {found[0][:12]} left {read_blocking(found[1])} blocking: Fix first", file=sys.stderr)
            return 1
    label = f"job {name}" if job is not None else name
    print(f"{label}: gate {commit[:12]} from {note} on {branch}")
    weak = review_shortfall(root, branch, name, body)
    if weak:
        print(f"warning: {weak}", file=sys.stderr)
    # Reported, never refused: the release refuses (rules-docs.md, Cites).
    for line in cites_report(root, show_at(commit, CITES))[0]:
        print(f"warning: {line if line.startswith(CITES) else f'{CITES} {line}'}; `jig release` refuses it",
              file=sys.stderr)
    for e in proposed_added(trunk, commit):
        print(f"warning: {e['file']} § {e['id']} {e['title']} is Proposed: it merges unruled unless "
              "the owner said to gate it as proposed", file=sys.stderr)
    # The commit the note names, never the job's live worktree, which may have moved on; and
    # trunk merged in the way `jig sync` merges it, so the gate checks the merge a sync makes.
    scratch = gate_scratch(name)
    where = main_root() / scratch
    # A gate whose checks failed is gated again after a new handoff, with no mark between.
    remove_gate_scratch(name, f"`jig gate {name}`")
    subprocess.run(["git", "worktree", "add", "--detach", str(where), commit], stdout=subprocess.DEVNULL)
    if not where.exists():
        die(f"git worktree add {scratch} {commit[:12]} failed")
    try:
        stuck = merge_trunk(board, where)
    except SystemExit:
        # The merge failed without conflicts; the checkout holds nothing of anyone's.
        problem = abandon_gate_merge(where, scratch)
        if problem:
            print(f"jig: {problem}", file=sys.stderr)
        raise
    if stuck:
        # Nothing in it is anyone's: the half-done merge is jig's own, so jig aborts it first.
        gone = not abandon_gate_merge(where, scratch)
        print(f"merging {trunk} into {scratch} needs a hand in {', '.join(stuck)}: the job resolves "
              f"that by `jig sync` and hands off again. "
              + ("The checkout is removed." if gone else
                 f"Remove the checkout: git worktree remove --force {shell_word(scratch)}"), file=sys.stderr)
        return 1
    # Pairs are found at handoff against the trunk of then; a job merged since may rule on the
    # same page, and the merge here is where the two first meet.
    base = git("merge-base", trunk, commit)
    left, new, other = gate_pairs(where, trunk, sec.group(1) if sec else "", base, commit)
    if left or new or other:
        gone = not remove_checkout(where, scratch)
        # The merge itself went through, so answering is all the job owes: no sync, no new
        # review, no new handoff. The note is bookkeeping a merge doesn't count as a change.
        print(f"the note doesn't answer these pairs: add each to the fold-in of {note} on {branch}, "
              f"ticked and answered agrees, narrows: <how> or conflicts: <resolution> (on a line of "
              f"several ids, naming one), commit the note alone, and gate again. `jig sync` only when "
              f"the merge itself needs a hand" + ("." if gone else
              f". Remove the checkout: git worktree remove --force {shell_word(scratch)}"), file=sys.stderr)
        # Each list names the cause jig found: a pair it listed at the handoff asks about an
        # entry the job already read; one new on trunk asks about one it has never seen.
        for head, lines in (("left out of the note, though jig listed them at the handoff:", left),
                            (f"new on {trunk} since the job's base:", new),
                            ("in another repo's log, read as it stands now:", other)):
            if lines:
                print(head, file=sys.stderr)
                for l in lines:
                    print(f"  {l}", file=sys.stderr)
        return 1
    holds = f"{scratch} holds {commit[:12]} with {trunk} merged in."
    if (where / CHECK).is_file():
        say_check(board, where, scratch, holds)
    else:
        print(f"{holds} {NO_CHECK}\n")
    # The merge closes the job's spec and its `Bug-for:` specs alike (close_specs).
    closing = []
    if job is not None:
        own = list(dict.fromkeys(x for x in [(job or {}).get("spec") or ""] + [
            f for f in git("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", commit, "--",
                           SPECS).splitlines() if is_spec(f) and bug_for(git("show", f"{commit}:{f}")) == name] if x))
        for f in own:
            lines = closes_with(git("show", f"{commit}:{f}"))
            closing += ([f"{f}:"] + [f"  {l}" for l in lines]) if lines and len(own) > 1 else lines
    if closing:
        # The merge deletes the spec: this is the owner's last look at what goes with it.
        print("Closes with the spec at merge:")
        for l in closing:
            print(f"  {l}")
        print()
    if job is not None:
        print(f"Then: jig mark {name} gated, which removes {scratch}, and on {MERGE_WORD}: "
              f"jig merge {name}")
    else:
        # No job, no state change to hang the removal on.
        print("Then merge it, and remove the checkout (no job: solo work, so there is no board "
              f"state to mark):\n  git worktree remove --force {shell_word(scratch)}")
    return 0


def say_check(board: Board, where: Path, scratch: str, holds: str) -> None:
    """Print the complete check to run in the gate's checkout WHERE, and the command that records it."""
    print(f"{holds} Run the project checks there; jig never runs them:\n")
    # As the hooks run it: itself when executable (any language), through bash when not.
    check = f"./{CHECK}"
    # A subshell: a shell left inside the checkout would sit in a deleted folder once it's removed.
    # The complete level: the gate is the check step's, the one place it runs per job.
    # Through the queue: two complete checks at once each run slower than both in turn.
    print(f"  (cd {shell_word(scratch)} && {python()} {DIR}/jig.py queue --full -- "
          f"{'' if runs_itself(where / check) or os.name == 'nt' else 'bash '}{check} --full)")
    step = role_settings(board.data)[0]["checker"]
    print(f"\nThe check step runs it: tier {step['tier']}, effort {step['effort']}. When it passes, "
          f"record it there, with the seconds it took:")
    print(f"  (cd {shell_word(scratch)} && {python()} {DIR}/jig.py checked --tier {step['tier']} "
          f"--effort {step['effort']} --seconds <s>)")
    print()


def closes_with(spec: str) -> list[str]:
    """What the merge closes along with SPEC: every `## Out of scope` line, gone with the spec.
    Work not built stays on the roadmap, unspecced: nothing of it closes here."""
    if not spec:
        return []
    prose = re.sub(r"<!--.*?-->", "", spec_section(spec, "Out of scope") or "", flags=re.S)
    return [f"out of scope  {l.strip()}" for l in prose.splitlines() if l.strip()]


# One line per entry, page and peer log, listing every peer there: a busy page asks once, not
# once per entry that ever touched it. The pointer in parentheses is a path with no blank or
# parenthesis, then for a glossary term ` § <term>` with no parenthesis, so an answer may hold both.
PAIR_LINE = re.compile(r"^- \[[ xX]\] (\S+) vs (\S+) § ([^\s,]+(?:, [^\s,]+)*) \(([^()\s]+(?: § [^()]+)?)\): (.*)$")
# Any ticked or open checklist line with ` vs ` tries to be one: a line reshaped anywhere is
# refused by name, never read as missing. A line with no checkbox is the job's own note.
PAIR_SHAPED = re.compile(r"^- \[.\] \S+ vs ")
UNREAD = "not read for peers"


def pair_lines(root: Path, trunk: str, rng: str) -> list[str]:
    """Fold-in: one line per page each entry the branch adds or changes meets peers on, per peer
    log, answered agrees, narrows or conflicts. Two of the branch's own entries that are peers
    are asked once. Trunk's entries are read from trunk, so a branch can't drop a peer by
    editing it."""
    right = rng.partition("..")[2].lstrip(".") or "HEAD"
    edited = edited_decisions(root, rng)
    names = touch_names(root, trunk)
    at_right = entries_at(right, root)
    head = log_entries(at_right)
    gone = {s for e in head for s in superseded_ids(e)}
    changed = [e for e in touching_entries(at_right, SELF, DECISIONS, names)
               if e["id"] in edited and e["id"] not in gone]
    if not changed:
        return []
    every, unread = touching(root, trunk, entries_at(trunk, str(root)))
    every += changed
    groups: dict[tuple[str, str, str], list[str]] = {}
    seen = set()
    for e in changed:
        for o, ptr in peers_of(e, every):
            pair = frozenset([(SELF, e["id"]), (o["writer"], o["id"])])
            if pair in seen:
                continue
            seen.add(pair)
            groups.setdefault((e["id"], o["label"], ptr), []).append(o["id"])
    # In number order, so a reader finds an id where they'd look for it.
    out = [pair_line(e, label, sorted(ids, key=lambda i: [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", i)]), ptr)
           for (e, label, ptr), ids in groups.items()]
    out += [f"- [ ] {UNREAD}: {u} — read it beside the changed entries, or why not: ___" for u in unread]
    return out


def pair_keys(line: str) -> list[tuple[str, str, str]]:
    """The pairs a pair line covers, one per peer id on it."""
    m = PAIR_LINE.match(line.strip())
    return [(m.group(1), m.group(2), i) for i in m.group(3).split(", ")] if m else []


def pair_problem(line: str) -> str:
    """Why a fold-in line shaped like a pair line isn't answered as one, or ''."""
    l = line.strip()
    if not PAIR_SHAPED.match(l):
        return ""
    m = PAIR_LINE.match(l)
    if not m:
        return "keep a pair line's shape: `<id> vs <log> § <id>, … (<page>): <answer>`"
    a = m.group(5).strip()
    if re.match(r"agrees\b", a, re.I):
        return ""
    w = re.match(r"(narrows|conflicts)\b[ \t]*:?[ \t]*(.*)$", a, re.I)
    if w:
        word, rest = w.group(1).lower(), w.group(2)
        what = "how" if word == "narrows" else "resolution"
        if not re.search(r"\w", rest):
            return f"{word} needs its {what}: `{word}: …`"
        ids = m.group(3).split(", ")
        # One answer for several peers: a narrows or conflicts says which of them it is about.
        if len(ids) > 1 and not any(re.search(rf"(?<![\w?-]){re.escape(i)}(?![\w-])", rest) for i in ids):
            return f"{word} on a line of several ids names at least one of them: `{word}: <id>, <{what}>`"
        return ""
    return "answer agrees, narrows: <how>, or conflicts: <resolution>"


def gate_pairs(where: Path, trunk: str, fold: str, base: str,
               commit: str) -> tuple[list[str], list[str], list[str]]:
    """The pairs the job's entries make with trunk as the gate merged it, that the note's
    fold-in doesn't answer, each line holding only the ids left uncovered. Split by cause where
    jig can know it: a pair with this repo's log that jig also finds at the note's commit against
    its base was listed at the handoff and left out of the note; the rest are new on trunk since
    the base. Another repo's log is read as it stands now, not as it stood at the base, so a pair
    with it gets no cause."""
    have = {k for l in fold.splitlines() for k in pair_keys(l)}
    then = {k for l in pair_lines(where, base, f"{base}...{commit}") for k in pair_keys(l)}
    left, new, other = [], [], []
    for l in pair_lines(where, trunk, f"{trunk}...HEAD"):
        m = PAIR_LINE.match(l)
        if not m:
            continue
        e, label, ptr = m.group(1), m.group(2), m.group(4)
        open_ids = [i for i in m.group(3).split(", ") if (e, label, i) not in have]
        if label not in (DECISIONS, IDEAS):
            if open_ids:
                other.append(pair_line(e, label, open_ids, ptr))
            continue
        was = [i for i in open_ids if (e, label, i) in then]
        if was:
            left.append(pair_line(e, label, was, ptr))
        if now := [i for i in open_ids if i not in was]:
            new.append(pair_line(e, label, now, ptr))
    return left, new, other
