"""The scarce numbers a job reserves."""
from __future__ import annotations

import re
from pathlib import Path

from jig.base.paths import CONFIG, JOBS
from jig.base.git import at_rev, die, git, in_index, matches, since_trunk
from jig.board.board import Board


def highest_on_trunk(board: "Board", counter: str, spec: dict, rev: str = "") -> int:
    """The highest value of a counter actually present on trunk, so a number taken
    outside the board is never handed out again. With REV, at that commit instead."""
    rev = rev or board.trunk
    if not isinstance(spec, dict) or not spec.get("pattern"):
        return 0
    pat = re.compile(spec["pattern"], re.M)
    top = 0
    for f in git("ls-tree", "-r", "--name-only", rev).splitlines():
        if f and matches(f, spec.get("files") or ["**"]):
            for m in pat.finditer(git("show", f"{rev}:{f}")):
                try:
                    top = max(top, int(m.group(1)))
                except ValueError:
                    pass
    return top


def held_numbers(job: dict) -> dict[str, set[int]]:
    """What a job holds, per counter. `jig reserve` turns one value into a list."""
    out: dict[str, set[int]] = {}
    for k, v in (job.get("reserved") or {}).items():
        out.setdefault(k, set()).update(int(x) for x in (v if isinstance(v, list) else [v])
                                        if str(x).isdigit())
    return out


def next_number(board: "Board", counter: str, spec: dict) -> int:
    """The next free number: above everything trunk has and everything an open job holds,
    so two jobs open at once never get the same one."""
    held = [n for l in board.jobs.values() for n in held_numbers(l).get(counter, ())]
    return max([highest_on_trunk(board, counter, spec), *held]) + 1


def reserved_refusals(root: Path, board: "Board", holds: dict[str, set[int]],
                      who: str, staged: bool, takes: bool = True) -> list[str]:
    """R6. A scarce number (migration step, schema version) belongs to one job.
    A number is taken when the base has no match for it in the counter's files and the
    index adds one. A dotted number under a whole number the base already has takes nothing,
    and editing or moving a match nets to zero. A counter with "unique" also refuses a number
    whose count rises past one: a second migration 17 is a collision of its own. Numbers
    compare as ints, so D-002 is the 2 a job holds; a refusal shows the text it matched.
    A number below the base's highest is passed: a runner already there would never run it.
    With TAKES false (no job open, so nobody to collide with) only "unique" is checked."""
    out: list[str] = []
    # A counter without a pattern matches nothing; update refuses one.
    counters = {k: v for k, v in (board.data.get("reserve") or {}).items()
                if isinstance(v, dict) and v.get("pattern") and (takes or v.get("unique"))}
    if not counters:
        return out
    at = since_trunk(board.trunk)
    touched = git("diff", "--name-only", "--no-renames", at,
                  *(["--cached"] if staged else [])).splitlines()
    tree = git("ls-tree", "-r", "--name-only", at).splitlines()
    for counter, spec in counters.items():
        pat = re.compile(spec["pattern"], re.M)
        globs = spec.get("files") or ["**"]
        held = holds.get(counter)
        files = {p for p in touched if p and matches(p, globs)}
        # Counted over every file the counter covers at the base, so a number defined in a
        # file this change doesn't touch is still one the base has.
        before: dict[int, int] = {}
        after: dict[int, int] = {}
        shown: dict[int, str] = {}

        def count(text: str, *into: dict[int, int]) -> None:
            for m in pat.finditer(text):
                try:
                    n = int(m.group(1))
                except ValueError:
                    continue
                shown.setdefault(n, m.group(1))
                for d in into:
                    d[n] = d.get(n, 0) + 1

        for p in tree:
            if p and matches(p, globs):
                count(at_rev(at, p), before, *([] if p in files else [after]))
        for p in files:
            count(in_index(p, staged), after)
        for n in sorted(after):
            got = shown[n]
            if spec.get("unique") and after[n] > max(1, before.get(n, 0)):
                out.append(f"R6 {counter} {got} already exists: a {counter} is unique, and this "
                           f"change adds another" if n in before else
                           f"R6 {counter} {got} appears twice in this change: a {counter} is unique")
            if n in before or not takes:
                continue
            if not held:
                out.append(f"R6 this change takes {counter} {got}, but this branch holds no "
                           f"{counter}: ask the hubnode to reserve one")
            elif n not in held:
                out.append(f"R6 this change takes {counter} {got}, but {who} holds "
                           f"{counter} {', '.join(str(h) for h in sorted(held))}")
            elif before and n < max(before):
                out.append(f"R6 {counter} {got} is passed: {board.trunk} has {shown[max(before)]}. Ask the "
                           f"hubnode for another (`jig reserve <job> {counter}`) and renumber")
    return out


def cmd_reserve(root: Path, args) -> int:
    """Another number for an open job, by the rule `open --reserve` uses: a hand edit of the
    board is checked by nothing, so a number taken that way can collide."""
    board = Board.load(root, working_tree=True)
    if git("branch", "--show-current") != board.trunk:
        die(f"reserve from {board.trunk} (the hubnode's checkout)")
    job = board.jobs.get(args.name)
    if job is None:
        die(f"no open job {args.name}")
    spec = (board.data.get("reserve") or {}).get(args.counter)
    if not (isinstance(spec, dict) and spec.get("pattern") and spec.get("files")):
        die(f"counter '{args.counter}' needs a \"pattern\" and \"files\" in reserve.{args.counter} "
            f"of {CONFIG}: the pattern is how jig knows which numbers are taken")
    n = next_number(board, args.counter, spec)
    reserved = job.setdefault("reserved", {})
    had = reserved.get(args.counter)
    reserved[args.counter] = n if had is None else [*(had if isinstance(had, list) else [had]), n]
    board.save()
    print(f"job {args.name}: {args.counter} {n} reserved. Commit {JOBS} on {board.trunk}.")
    return 0
