---
id: 01MA26XHVRKZYND2SDBNN6HXTY
kind: spec
target: this
change: new
destination: .jig/project/specs/empty-check.md
source: a session, 2026-12-05, after a read of every registered repo (staged as empty-check.md)
---
# empty-check: jig never starts a check that has nothing to run, and a step whose tool is missing never counts as a pass

Source: a session, 2026-12-05, after a read of every registered repo (staged as empty-check.md)

Source: the owner, 2026-12-05, after a read of all sixteen registered repos (jig-?no-silent-skip, staged beside this spec): "agreed we wont fix them now by repo, but rather jig 1.0.0 should fix all of them." In the same message: "It should also be a massively shrunken version of jig, since it's bloated right now."
Source: the owner, 2026-12-08, on these two specs: "yep stage those, too. Put them at the end of the scope to build 1.0.0".
Source: the owner, 2026-12-30, on a check that runs nothing: "if this even starts, thats a failure"; and, on a draft that made it fail: "failing wont stop the workflow right? technically the check wasn't needed if its empty so why's it there in the first place? failing them sounds like a response vs. simply finding why an empty one would ever start".

What it rests on, from the stager's read on 2026-12-05 (no repo named):
- The template `check.sh` has every command commented out under a TODO; unedited, it prints "check: quick" and exits 0. Four registered repos run it unedited. [seen]
- jig is where the empty check comes from: `jig init` writes that template into every repo, and the stop hook, the gate and the release then run it. With no `check.sh` in the repo, the stop hook already runs nothing. [seen: `plugin/scripts/check.sh`]
- One repo's check prints "idf.py not found, skipping firmware build" and exits 0; another runs its interface tests only inside `if command -v node`, silently. Two others test for their tool and fail with how to install it. [seen]
- `check-records` has `jig checked` record what ran; a skipped step isn't in that record, so the run reads as complete. [the stager's inference]

## Intent
jig starts a check only in a repo that has one to run. A repo with nothing to check has no `check.sh`: nothing starts, nothing is recorded as a pass, and work goes on. A step whose tool is missing fails the check with how to get the tool, and a step a repo marks optional, when skipped, leaves its run recorded as not complete.

## Done when
**From empty-check:**
- [ ] `jig init` writes no `check.sh`. The template moves to `.jig/process/templates/check.sh`, and `/jig:init` writes the repo's `check.sh` from it once the code shows a command to put there. Where it shows none, no `check.sh` is written and nothing is asked. The quick part it writes always has a command: the build, a lint, or the language's own syntax check (smoke; the skill's text reviewed).
- [ ] `jig update` removes a `check.sh` that has no line, comments and blank lines aside, beyond those of a template jig ships or shipped. Its dry run lists that under Removed, with how to add one. Any other `check.sh` is the repo's and stays (smoke, one case each).
- [ ] In a repo with no `check.sh`, a job goes from open to release with no check started, asked for or refused: the stop hook, `jig next`, `jig gate`, `jig mark gated`, `jig merge` and `jig release` each go on. `jig gate`, `jig status` and `jig release` say "no check: this repo has none", and nothing is recorded as passed (smoke, the whole run).
- [ ] With no `check.sh`, `jig survey` doesn't list it as missing, and the `AGENTS.md` template has no `check:` line until `/jig:init` writes the script. When `jig update` removes one, it names the `AGENTS.md` line to take out (smoke).
- [ ] When a system names `tests` and the repo has no `check.sh`, `jig next` and `jig survey` say which systems' tests nothing runs, and how to add the command. It is a line to read, and stops nothing (smoke).
- [ ] A `check.sh` with commands in its quick part alone is a whole check: `--full` runs both parts, and the quick part ran (smoke).

**From no-silent-skip:**
- [ ] The template's `check.sh` has one helper that fails when a named tool is absent and prints how to install it. Every example step in the template uses it. Its optional form takes a reason, lets the step be skipped, and writes the step and the reason to the file `jig queue` names in `JIG_SKIPPED`.
- [ ] `jig survey` lists each line of a repo's `check.sh` that goes on when a tool is absent, unless it uses the helper (smoke: a stock check with a silent skip, one with each form of the helper).
- [ ] An optional step that did not run is in that run's record as not run, with its reason, read from the `JIG_SKIPPED` file of the newest finished `jig queue --full` run in this checkout: today's `.git/jig/checked.log`, which `check-records`, built after this, carries over. `jig status` doesn't show that run as a complete check, and a release doesn't accept it (smoke).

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
- `plugin/templates/jig/jig.py` (init, update, survey; `jig next`, the gate, merge, release and status, wherever they name or read a check; the record `jig checked` writes)
- `plugin/scripts/check.sh` (the stop hook), and where `jig init` and `jig update` write a repo's scripts
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-release.md`
- `plugin/skills/init/SKILL.md`, `update/SKILL.md`, `worker/SKILL.md`, and `plugin/templates/AGENTS.md`
- `tests/` (the systems' test files)
- `docs/hooks.md` (the page that describes `check.sh`), `docs/commands.md`, `marketing/FEATURES.md`

## Alternatives considered
- Show an empty check as empty, as this spec first said, or fail it before it starts, as a draft of 2026-12-30 said: rejected by the owner, who asked why an empty one would ever start. Failing it would also stop a repo that has nothing to check. [seen]
- Have a repo with nothing to check declare it, as `nothing_to_check` in its config: rejected, since having no `check.sh` says the same with nothing to keep up to date. [seen]
- Read `check.sh` to judge whether it runs anything: rejected, since a repo may write it in any language, and a wrong guess would delete a repo's own check. Only a file with nothing beyond a template is removed. [seen]
- Have jig run each step itself, so it knows what ran: rejected by the stager, since it moves every repo's check into jig, which grows it. [assumed]
- Change only the template: rejected, since the repos with the fault have their own scripts. [seen]

## Decisions
- Interpreted: an optional step is one that uses the helper's optional form, not one with a comment beside it: a comment tells jig nothing when the step is skipped.
- Interpreted: a pattern plus the helper is good enough to find a silent skip, as the stager read; a skip no pattern sees is still caught when the step's tool is used through the helper.
- Interpreted: a repo with nothing to check is one with no `check.sh`.
- Interpreted: `jig mark gated` refuses a run that skipped an optional step, since such a run is never shown as a complete check. The refusal names the step and its reason, and says to install the tool and run it again. `--batch` works as before: it claims no complete check.
- Interpreted: a script a person writes that runs nothing is theirs. jig only stops putting one there and removes the ones it put.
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
