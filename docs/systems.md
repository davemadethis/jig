# Systems

A repo is a tree of [systems](glossary.md#system) and subsystems, and the map says which page, code and
tests belong to each. From it jig knows which pages a change has to answer for and which tests it has
to run. The map's file is part of the [board](board.md#the-systems-map).

## Pages follow the code

A handoff has to answer for every
page whose system's code its change touched: still true, or updated.
`jig reading-list` prints [what to read](decisions.md#commands) before a change. List test files, not the helpers they share. A page or a fixture listed among a system's tests is something they read, never a test to run, and a change to it runs those tests. The map also decides [which tests a change runs](reviews.md#what-a-gate-asks-for).

A test file that imports a changed file runs whatever the map says. Write `depends` where one system can break another in a way no import shows, so that a change to the first ends the second's [kept passes](reviews.md#what-a-gate-asks-for): a program a test starts, a path a build tool shortens, a name loaded while running.

## What the map must cover

`jig survey` lists a code file in no system, a system with no tests and a page covering no code. The hook refuses a commit that adds either of the
first two; a new system's page covers no code until its job writes it, so survey alone lists that.

What a code file is comes from the map, never from a guess: a file a system's code claims is
code whatever its ending or folder, and any other product file is code when its ending is in the map's
`code_endings` (jig's twelve source endings where the map has none). Survey and update propose
each other ending of unclaimed product files as a finding the owner answers once. A system is
new only when trunk's map held neither its name, its page nor any of its code globs, so moving
one under another asks for no tests.

## Frozen systems

A system marked `frozen` changes only in a job that has your waiver, as rule R9 says
([Jobs](jobs.md#rules-from-trunk)). A waiver given to `jig open --allow-frozen` is kept, with your words, in the job's `allow_frozen`.

## Commands

- `python3 .jig/jig.py systems [<system, page or path>]` queries `.jig/product/systems.json`: a system's page, code, tests, subsystems and neighbours, and whether its page is a board or a deep subsystem, or the systems claiming a file.
