---
id: 01MA26XHVRKZYND2SDBNN6HXTY
kind: spec
target: this
change: new
destination: .jig/project/specs/empty-check.md
source: a session, 2026-12-05, after a read of every registered repo (staged as empty-check.md)
---
# empty-check: a check that runs nothing fails before it starts, and one that skips a step whose tool is missing never counts as a pass

Source: a session, 2026-12-05, after a read of every registered repo (staged as empty-check.md)

Source: the owner, 2026-12-05, after a read of all sixteen registered repos (jig-?no-silent-skip, staged beside this spec): "agreed we wont fix them now by repo, but rather jig 1.0.0 should fix all of them." In the same message: "It should also be a massively shrunken version of jig, since it's bloated right now."
Source: the owner, 2026-12-08, on these two specs: "yep stage those, too. Put them at the end of the scope to build 1.0.0".
Source: the owner, 2026-12-30, on "a check that ran nothing can't count as a pass": "if this even starts, thats a failure".

What it rests on, from the stager's read on 2026-12-05 (no repo named):
- The template `check.sh` has every command commented out under a TODO; unedited, it prints "check: quick" and exits 0. Four registered repos run it unedited. [seen]
- One repo's check prints "idf.py not found, skipping firmware build" and exits 0; another runs its interface tests only inside `if command -v node`, silently. Two others test for their tool and fail with how to install it. [seen]
- `check-records` has `jig checked` record what ran; a skipped step isn't in that record, so the run reads as complete. [the stager's inference]

## Intent
A check script that runs no check is a failed check: jig refuses it before it starts, and says how to fix it. A repo with nothing to check says so once, with its reason. A step whose tool is missing fails the check with how to get the tool, and a step a repo marks optional, when skipped, leaves its run recorded as not complete.

## Done when
**From empty-check:**
- [ ] An empty `check.sh` is one with no line, comments and blank lines aside, beyond those of a template jig ships or shipped. Deleting the template's own exit line leaves it empty. It fails wherever jig runs one or asks for its result: the stop hook, `jig queue` when it is given `check.sh`, a gate, `jig checked`, a release. It is refused before it starts, in one line that names both fixes: add a command, or declare `nothing_to_check`. `jig status` shows it as failed (smoke, one case each).
- [ ] The template's `check.sh` ends its quick part with a line that exits 2 with the same words, to delete once a command runs above it, so the unedited template fails run by hand too (smoke).
- [ ] A check with a command in its quick part and none added under `--full` is not empty: `--full` runs both parts, and the quick part ran (smoke).
- [ ] `jig update`'s dry run names a repo's empty check, before it applies, with both fixes (smoke).
- [ ] A repo with nothing to check declares it once, with a reason, as `nothing_to_check` in `.jig/process/config.json`. jig then shows "nothing to check" and the reason in place of a pass, asks for no check, and refuses none (smoke).
- [ ] `jig survey` lists an empty `check.sh` (smoke).

**From no-silent-skip:**
- [ ] The template's `check.sh` has one helper that fails when a named tool is absent and prints how to install it. Every example step in the template uses it.
- [ ] `jig survey` lists each line of a repo's `check.sh` that goes on when a tool is absent, unless the line carries the marker `# optional: <reason>` (smoke: a stock check with a silent skip, one with the marker, one with the helper).
- [ ] A marked step that did not run is in that run's record as not run, with its reason: today's `.git/jig/checked.log`, which `check-records`, built after this, carries over. `jig status` doesn't show that run as a complete check, and a release doesn't accept it (smoke).

**Both:**
- [ ] The handoff note gives, without naming repos, how many registered repos have an empty check (expected four) and a flagged line (expected two), and the lines this job adds to and removes from jig's source and rulesets.
- [ ] `marketing/FEATURES.md` has a row for each, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building. The gate runs the tests the change touches, and the complete suite runs once per batch.

## Out of scope
- What a repo's check should hold: the code and test rulesets, `standards-rulesets`.
- Steps that hide their output with `>/dev/null 2>&1`: no input asks for it to change, and no rule forbids it.
- What no check can see, such as hardware: the test ruleset's.
- Editing any other repo: each takes this in on its next update.

## Touches
- `plugin/templates/jig/process/scripts/check.sh`
- `plugin/templates/jig/jig.py` (survey; wherever a check's result is read; the record `jig checked` writes; the config reader)
- `plugin/scripts/check.sh` (the stop hook)
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-release.md`
- `plugin/skills/init/SKILL.md`, `update/SKILL.md`
- `tests/` (the systems' test files)
- `docs/hooks.md` (the page that describes `check.sh`), `docs/commands.md`, `marketing/FEATURES.md`

## Alternatives considered
- Show an empty check as empty, neither a pass nor a failure, as this spec first said: rejected, reading the owner's words of 2026-12-30 as Decisions gives them. The stager's worry, that a repo with nothing to check would write a fake one to pass, is answered by `nothing_to_check`. [assumed]
- Read `check.sh` to judge whether it runs anything: rejected, since a repo may write it in any language, and a wrong guess would lock a working repo out of its own check. Only an exact match with a template is refused. [seen]
- Have jig run each step itself, so it knows what ran: rejected by the stager, since it moves every repo's check into jig, which grows it. [assumed]
- Change only the template: rejected, since the repos with the fault have their own scripts. [seen]

## Decisions
- Interpreted: the "nothing to check" declaration lives in `.jig/process/config.json`, as the stager suggested, so its reason is in git.
- Interpreted: the marker is `# optional: <reason>` on the step's line; the code ruleset sets no marker syntax.
- Interpreted: a pattern plus the helper is good enough to find a silent skip, as the stager read; a skip no pattern sees is still caught when the step's tool is used through the helper.
- Interpreted: the owner's "if this even starts, thats a failure" is about the empty check, not this job: an empty check fails, and jig stops it before it runs.
- Interpreted: a registered repo that still runs the unedited template fails its next check after it updates, until it adds a command or declares `nothing_to_check`.
- Interpreted: the "serious edit" the owner suggested on 2026-12-05 is `trim`; this lands before `check-records` and adds to the record `jig checked` writes today.
- Interpreted: the two staged specs are one job: both change the template check, survey and the check record, and the owner placed them together.
- The owner, 2026-12-30, on a wave of the work that speeds up checks, ahead of the build wave: "it's goal is to build everything that could speed up checks". It is built first in that wave, before `check-records`, and no longer waits for `skills-point-only`.
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": it lands before `check-records`, the files it was missing, and the suite once per batch.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
