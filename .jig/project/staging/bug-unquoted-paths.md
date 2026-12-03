---
staged: true
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-unquoted-paths.md
source: jig's hubnode session on Windows / 2026-12-03 / the owner asked for it
status: staged
---
# bug-unquoted-paths: printed commands break on a path with spaces
Not independently investigated: this is the hubnode's own report, laid out as a spec.

Source: jig's hubnode session on Windows / 2026-12-03: "jig prints cleanup commands that don't work when a folder path has spaces in it."

## Intent
Every command jig prints for someone to run works as pasted, whatever the folder is called.

## Why
1. Why does the command fail? The shell splits the folder's name at the space.
2. Why is it split? jig prints the path with no quotes.
3. Why no quotes? Each message builds its own command text. None goes through one shared helper.

## Givens
- [seen] In a throwaway repo, `git worktree remove` on a path with a space fails without quotes and leaves the worktree. The same command with quotes works.
- [seen] `jig.py` prints unquoted paths in `worktree_refusals`, `clean_up_job` and the gate messages (read in the code, not each one run).
- [seen] Some print a path relative to the repo, so a space shows only when it is in that part.
- [assumed] Other printed commands may have the same fault. They weren't all read.

## One layer up
- The messages are siblings with the same fault, so fix them together.

## Correction
A correction: one helper quotes a path for a printed command, and every printed command uses it.

## Done when
- [ ] Smoke: in a repo whose path has a space, each printed `git worktree` command, pasted into a POSIX shell, works.
- [ ] The original symptom is gone: the worktree refusal and a merge's "left" message print a quoted path.
- [ ] A path with no space prints as it does today.

## Out of scope
- Renaming or moving anyone's folders: jig adapts to the repo as it is.

## Touches
- `plugin/templates/jig/jig.py`
- `tests/smoke.sh`

## Alternatives considered
- Print only relative paths: rejected because a job's name or an outside worktree can still hold a space. This reason is [assumed].

## Decisions
- None yet.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
