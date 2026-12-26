---
id: 01MAR94DW7RTDJDG8GGNM8NBV1
target: this
kind: spec
change: new
destination: .jig/project/specs/push-guard.md
source: the owner / 2026-12-25
---
# push-guard: nothing is pushed from a job's worktree

Source: the owner, 2026-12-25, on a guard after a reviewer's test script pushed main to the public repo by mistake: "draft the push guard spec and show me"

## Intent

jig's pre-push hook refuses every push made from a worktree. Only the trunk checkout, where the hubnode works, can push.

## Givens

- `[seen]` On 2026-12-25 a reviewer's test script failed to enter its throwaway repo, ran in a job's worktree instead, and pushed local main to the public remote: 252 commits no release held.
- `[seen]` The hook allows it. In a throwaway repo set up by `jig init`, `git push origin main` and `git push origin <tag>` from a linked worktree both reach the remote, with jig's hooks installed.
- `[seen]` The rule exists only as text. The subnode skill says "never push", the worker skill "every push and merge happens in the hubnode's session", the checker's "Push any branch" is under what it never does. `rules-jobs.md` says less: a subnode "never pushes trunk".
- `[seen]` The pre-push hook already runs in every repo on jig and can tell a linked worktree from the main checkout (`cmd_hook` and `is_main_worktree` in `jig.py`).
- `[seen]` No jig command pushes from a worktree. A merged branch's deletion runs in the trunk checkout, inside the push of trunk. The word an end sends to a metarepo is pushed from that repo's own checkout.

## Decisions

- `Interpreted:` Every push from a linked worktree is refused, whatever it sends: trunk, the job's own branch, another branch, a tag or a deletion. One rule is easier to hold than a list of allowed refs, and the skills already say it.
- `Interpreted:` A gate's scratch checkout and any other detached worktree count as worktrees.
- `Interpreted:` A job's branch that has to reach the remote is pushed from the trunk checkout: `git push origin <branch>` works there whatever is checked out.
- `Interpreted:` There is no flag or config key that lets one through. The way through is the trunk checkout.
- The owner, 2026-12-26: "build the push guard now as drafted, in alpha/build, so 0.24.0 has it". Offered with it and not taken: a push from the trunk checkout needing the owner's recorded word too.

## Done when

- [ ] From a job's worktree, `git push` of main, of the job's branch, of a tag and of a deletion each exit non-zero, and the remote is unchanged (smoke, a throwaway repo with a local bare remote).
- [ ] The same is refused from a detached worktree, and with an empty `HOME`, which is how the 2026-12-25 script ran (smoke).
- [ ] The refusal comes before the hook reads the board or the config, so a worktree whose `.jig/` doesn't load is refused too. It names the trunk checkout and the command to run there (smoke).
- [ ] From the trunk checkout, pushing main, a tag, `--follow-tags` and a job's branch works as today (the smoke cases that already do it pass, any that pushed from a worktree moved to the trunk checkout).
- [ ] `rules-jobs.md` says a subnode never pushes, in place of "never pushes trunk", and says the hook holds it.
- [ ] `docs/hooks.md` says it in one sentence, `CHANGELOG.md` has its line, and `marketing/FEATURES.md` has its row (sent to the hubnode).

## Out of scope

- A push made in the trunk checkout by a script that landed there: the hook can't tell it from the hubnode's own. The sessions' written rule covers it.
- A push with the hooks switched off (`--no-verify`, another `core.hooksPath`): a git hook can't see it.

## Touches

- `plugin/templates/jig/jig.py` (`cmd_hook`)
- `plugin/templates/jig/process/rules/rules-jobs.md`
- `docs/hooks.md`, `CHANGELOG.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (`worktrees`, and the merged-branch cases, whose `mjob` helper pushes a job's branch from its worktree)

## Alternatives considered

- Refuse only trunk and tags from a worktree, and let a job push its own branch: rejected, because no role does that, and a script that lands in a worktree could still publish unreviewed work. Reason is [seen].
- Keep the rule in the workers' briefs alone: rejected, because the brief already said to push nothing and the script pushed anyway. Reason is [seen].
- Set git's own `pushInsteadOf` in each worktree's config so a push has nowhere to go: rejected, because it needs per-worktree config in every repo and gives a puzzling error where the hook can give a clear one. Reason is [assumed].

## Roles

drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
