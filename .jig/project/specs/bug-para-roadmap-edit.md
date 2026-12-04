# A pararepo's roadmap edit: the claim's id, and the trunk checkout

Source: the investigator on the proposal-branch question, 2026-12-04, two findings [seen]: a pararepo's `jig roadmap --edit` "prints `added the claim None in .jig/project/buffer/ …`", and "run in a job's worktree writes the claim and the `roadmap-<date>.md` spec into the trunk checkout's working tree, not the job's, then prints 'commit them here'". The owner, 2026-12-04: "fix the None line now, as a small job; and refuse it like the others, in the same small job".

## Intent
A pararepo's `jig roadmap --edit` prints the id of the claim it wrote, and runs only in the pararepo's trunk checkout on trunk, refused elsewhere as the metarepo's and a stand-alone repo's edit already is (R5).

## Done when
- [ ] `record_roadmap_row` returns the claim's id, as its docstring says. Smoke: a pararepo's `--edit` prints `added the claim B<n>` with the id the buffer holds, and never `None`. The assertion fails with jig.py from 61755cb.
- [ ] A pararepo's `--edit` in a job's worktree, or in the trunk checkout on another branch, is refused with the same R5 message the metarepo's gets, and writes nothing: no claim, no spec, no commit on a `propose/` branch. Smoke, beside "--edit in a job worktree is refused (R5)": fails with jig.py from 61755cb.
- [ ] A pararepo's `--edit` in its trunk checkout on trunk works as before: the existing roadmap_edit cases pass unchanged.
- [ ] `rules-roadmap.md` (Edits) says a pararepo's edit is refused outside its trunk checkout too. `CHANGELOG.md` has a Fixed line for the id and a Breaking line for the refusal.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass.

## Out of scope
- `num` in `roadmap_edit`, which builds a `row[0]` that `write_claim` never reads: harmless, and not either finding.
- Making `open_roadmap_proposal` and `roadmap_spec_path` read `main_root()` themselves: every caller already passes it, so the investigator found no symptom to fix.

## Touches
- `plugin/templates/jig/jig.py`: `record_roadmap_row`'s return; the trunk-checkout check in `roadmap_edit`
- `plugin/templates/jig/process/rules/rules-roadmap.md`: the Edits paragraph
- `tests/smoke.sh`: roadmap_edit cases
- `CHANGELOG.md`

## Alternatives considered
- Allow a pararepo's edit in a job's worktree, writing the claim and spec there instead of in the trunk checkout — rejected because the roadmap and its claims are trunk's (R5), the metarepo and stand-alone repos already refuse, and the owner chose refusal — reason is [seen]
- Keep allowing it, writing into the trunk checkout and saying so — rejected because it leaves uncommitted files in a checkout the session didn't work in, and "commit them here" names the wrong folder — reason is [seen]

## Decisions
- The owner, 2026-12-04, asked "pararepo roadmap edits in a job's folder: refuse it like the others, or allow it and say so in the rules?": "refuse it like the others, in the same small job".

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
