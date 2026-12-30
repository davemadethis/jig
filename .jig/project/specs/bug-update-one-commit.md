---
id: 01MB00YEEDNJP6T5GA2BCC0BSW
target: jig
kind: spec
change: new
destination: .jig/project/specs/bug-update-one-commit.md
source: the owner / 2026-12-28
---
# `jig update` and its hook say to commit the config's keys alone, and that commit is refused

Source: the owner, 2026-12-28: "correct the 0.24.0 notes on GitHub and stage a fix for what jig update prints".
Source: the owner, 2026-12-28, on where it goes and when: "put the update fix with the small fixes, built after the split".

Rests on: none

Build after `jig-modules`

## Intent
Every hand step jig prints for an update can be followed as printed: no hook refuses the commit it describes.

## Why
1. Why is the config commit refused? Its hook says a staged file "is tracked, and no roadmap entry holds it".
2. Why does no entry hold it? Once the update is committed, the checker reads a scope's `entries`, and the roadmap still says `holds`.
3. Why is it still `holds`? jig says to rename it later, in two places. `jig update` prints "in a trunk commit after the update's and the config's". `unmoved_family`, which refuses every other commit while the config holds a removed family key, says "By hand first, in a commit of its own".

## Givens
- [seen] This repo's own update, 2026-12-28: the config alone was refused for 12 staged files. The config and the rename in one commit passed.
- [seen] A throwaway family, 0.23.0 to 0.24.0, its head's roadmap holding one staged file, with the real hooks: the config alone was refused in the head. Head update, member update, head config and rename together, then member config: every one passed.
- [seen] The rename alone is refused while the config holds a key of `REMOVED_FAMILY_KEYS`. So a repo whose roadmap holds no staged file takes the config first, then the rename, or both in one commit.
- [seen] The refusal comes from `entries_rules` and suggests `git rm --cached`, which would untrack a file the roadmap does hold. Its pararepo branch, a message of its own, suggests the same when the head's roadmap still says `holds`.
- [seen] `jig update` prints the config's keys under Warnings and the roadmap's step under Repo files to review, so nothing shows that they are one commit.
- [seen] The notes of 0.24.0 on GitHub were corrected on 2026-12-28. The changelog's 0.24.0 section, which is frozen, still gives the old order.

## Done when
- [ ] In a repo whose config holds a removed family key and whose roadmap has a scope with `holds` naming a tracked staged file, `jig update` says the keys and the rename are one commit, in both places it lists them. Followed as printed, with the real hooks, no commit is refused (smoke, `update`; the old config and roadmap are planted with the hooks off). Source: the owner's words above
- [ ] In the same repo, `unmoved_family`'s refusal says to put the rename in the same commit. With no `holds` left, it reads as it does now (smoke, `update`). Source: Why 3
- [ ] While the roadmap the commit would leave has a scope with `holds`, `entries_rules` says to rename it to `entries` in this commit, and doesn't suggest `git rm --cached` (smoke, `entries`). Source: the Givens
- [ ] In a pararepo whose head holds the roadmap, while the head's still says `holds`, that refusal says to commit after the head's rename, and doesn't suggest `git rm --cached` (smoke, `families`). Source: the Givens
- [ ] In that family, the head's run prints: commit the update, then once each member has committed its own, the config and the rename in one commit. A member's run prints: commit the update, then the config after the head's rename. Followed so, no commit is refused (smoke, `families`). Source: the Givens
- [ ] A family's head whose config holds a removed key, its glossary holding a `Binds:` term, is told nothing about its glossary, nor once its config is moved; a glossary really out of form is still reported then (smoke, `families`). Source: the Intent, and the hubnode's ruling, 2026-12-29, on seeing a head on jig that would lose its `Binds:` terms
- [ ] `CHANGELOG.md`, Unreleased, Fixed, says the 0.24.0 section's order was wrong and gives the right one. Source: the Givens
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh update entries families` pass. Source: AGENTS.md

## Out of scope
- Converting the file: a format change ships a check and hand steps.
- Letting through anything the hooks refuse today, but one: the commit that makes a repo docs-only is judged as a docs-only repo's, so its roadmap may hold other repos' items. Otherwise only what their messages say changes.

## Touches
- `plugin/templates/jig/jig.py`, or the modules it is built from once `jig-modules` has merged: `items_by_hand` and the config-key warnings in `update`, `unmoved_family`, and both messages of `entries_rules`; `glossary_out_of_form`; `roadmap_rules` and `Family`, for the commit that makes a repo docs-only
- `tests/smoke.sh`, or the tests by module: `update`, `entries`, `families`
- `CHANGELOG.md` (Unreleased, Fixed)

## Alternatives considered
- The hook accepts a tracked staged file while a scope still says `holds`, so either order passes — rejected because it lets an old shape through for good, to save one edit in one commit — reason is [seen]
- `jig update` renames `holds` itself — rejected because a format change ships a check and hand steps, never conversion code — reason is [seen]
- Correct the changelog's 0.24.0 section — rejected because a released section is frozen — reason is [seen]

## Decisions
- Interpreted: "the small fixes" is the roadmap's scope of reported fixes, and "the split" is `jig-modules`.
- Interpreted: the smoke plants the state just after the update's own commit: this release's `jig.py`, an old config key and a roadmap with `holds`. Committing the update under the older hook is [seen] in the Givens, and no older `jig.py` enters the tests.
- `entries_rules` and `roadmap_rules` judge the commit that makes a repo docs-only by the config that commit leaves: else no order of commits passes in a head whose roadmap holds its own staged doc and a member's item, or names a product. The hubnode's pick, put to the owner on 2026-12-29: "Let the hook judge the commit that switches a family's settings by the new settings". The owner took it: "Take all your picks". The hook's other rules judge it as before: jig prints no step that puts a glossary change or code into that commit, and M4 would refuse it for being no merge.
- Interpreted: a pararepo's run reads the head's roadmap through its config's `head`, since it reads as an orthorepo until the head's config says `docs_only: true`.
- Interpreted: a repo already on 0.24.0 that still holds a removed key gets no case of its own: every commit there is refused, the update's too, and the refusal names the right first step.

## Roles
<!-- `python3 .jig/jig.py roles`'s output when this spec was written, as printed. The
     repo's settings, not this task's: never edit a role here. -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
