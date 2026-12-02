# smoke-any-folder: the test script runs from any folder

Source: The owner (owner), 2026-12-02, in jig's hubnode session, asked whether to fix the test script so it works in folders with spaces: "Yes, fix it".
Found by `windows-test` steps 3 and 4: all 81 sections stopped with `can't open file '<first word of the repo's path>'`, since the repo's path on the PC has a space. Reproduced on the Mac from a folder with a space in its name.

## Intent
`tests/smoke.sh` runs whole from a folder whose path has spaces, on every system, straight or through `jig queue`.

## Done when
- [ ] From a copy of the repo under a folder named with a space, `bash tests/smoke.sh` and `jig queue -- bash tests/smoke.sh` run every section and pass, as from a folder without one. The token line (`tok=`, tests/smoke.sh:13647) is where it fails first; the commands held in variables (`RMAP`, `JREL`, `UP`, `IJ`, `PJ`) and the helpers beside them (`tests/jrel.sh`, `tests/roadmap.py`) are found the same way.
- [ ] A temp folder whose path has a space works too.
- [ ] One way for every system: no Windows branch, no wrapper per command, no copy of the same workaround. From a folder with no space, what runs is what runs today, and the suite takes no longer.
- [ ] One short case in the suite fails if the script stops working from a spaced path. It doesn't rerun other sections.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` passes, and so does it from the spaced copy.
- [ ] The gate's complete check runs once, from a checkout whose path has a space: that is the proof for every section.

## Out of scope
- `jig.py`, unless a section shows it failing on a spaced path; then say so to the hubnode first.
- What Windows needs beyond this: `windows-test` finds it.

## Touches
- `tests/smoke.sh`, `tests/jrel.sh`, `tests/roadmap.py`, `tests/redocument-fixture.sh`
- `.jig/scripts/check.sh`, if its call needs quoting

## Alternatives considered
- Tell people to use a folder with no space: rejected by the owner: "Yes, fix it". [seen]
- The harness windows-native had (a wrapper on PATH for each command, `SMOKE_ROOT`, and a section that reran others from a clone): taken out of that job, since it changed how every section starts jig on every system. Look at it in git history for what it found, and pick something smaller. [seen]

## Decisions
- The owner's lens for anything across systems, 2026-12-01: "What I ideally want is an OS-independent tool. But, I develop primarily on Mac, so it's the priority. However I want to use my PC and Linux more, so it needs to be compatible."

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
