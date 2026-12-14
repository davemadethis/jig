# release-and-rollout: cut 0.21.0, jig's last pre-1.0 release, carrying item-ids, data-standard and pairs, and put every repo on it

Source: the owner, jig hubnode session, 2026-12-01 (staged as release-and-rollout.md)

Source: the owner, 2026-12-01, in jig's hubnode session: "We can get every single repo to the version before 1.0.0, probably .19 or .20, before we introduce 1.0.0." Then: "release is about cutting the release before 1.0, and rollout is about rolling that version out … They definitely go before update to 1.0", and "Then those should both go in the spec before trim, and if there isn't one, we should make it." On why no repo may skip it: "pre-1.0 cannot be skipped by any repo".
Source: the owner, 2026-12-09, on item-ids: "The specs to address problems 1-3 need to be done next and we need to release another jig before 1.0.0"
Source: the owner, 2026-12-11: "we can go ahead and cut 0.20.1, actually its probably 0.21.0", and of item-ids, data-standard and pairs: "include in release".

## Intent
jig cuts 0.21.0, its last pre-1.0 release, carrying item-ids, data-standard and pairs, and every registered repo updates onto it and finishes item-ids' hand migration. Nothing older than 0.21.0 is run anywhere after this, so the trim can remove every older shape.

## Done when
**The release.**
- [ ] item-ids, data-standard and pairs are merged, and the complete check runs on trunk's tip in a detached worktree and passes, recorded with `jig checked`. A failure is traced to its merge and fixed there before the release.
- [ ] On the owner's word, AGENTS.md's release steps: `dist/notes-0.21.0.md` (install line, New / Changed / Fixed, then the hand migration steps item-ids gives, and any data-standard or pairs give); `README.md` brought up to it with `/davewriter:davewriter`; `python3 .jig/jig.py release --feature`; `.jig/process/scripts/publish.sh`.

**The rollout.**
- [ ] Every repo `jig repos` lists, jig included, runs `/jig:update` to 0.21.0 in a session of its own, on its owner's word, with every finding answered, then takes item-ids' hand steps until its dry run lists no item in the old form. A family goes pararepos first, then its metarepo (item-ids' order).
- [ ] Every pararepo that holds a roadmap of its own has moved into its metarepo by then, or the owner has said it stays out. (`trim` decides `jig move-in`'s fate from this.)

## Out of scope
- Removing the old shapes, and the command audit: `trim`, after this.
- Writing into another repo: each repo's own session, on the owner's word.

## Touches
- `dist/notes-0.21.0.md`, `README.md`, `CHANGELOG.md`, jig's own `.jig/` through its update
- Each repo's `.jig/` and staging, through its own session

## Alternatives considered
- Release 0.21.0 without the rollout, and roll out at 1.0.0 — rejected because trim removes the conversions a repo behind would need, so it strands that repo [seen: trim's "Removing a conversion strands any repo that hasn't run it"].

## Decisions
- The owner, 2026-12-01: the release and the rollout come before the trim, in one spec.
- The owner, 2026-12-11: the release is 0.21.0 and carries item-ids, data-standard and pairs ("include in release"), so it waits on all three merging.
- Interpreted: this spec was staged for 0.19. 0.19.0 and 0.20.0 shipped (`CHANGELOG.md`) and the release-0-19 scope is done, so its 0.19 Done when (the jobs to merge first, the standing batch-gate rule ending) is settled history and is left out.
- `--feature`, since the owner named it 0.21.0.

Kept separate from item-ids: an open job builds item-ids, and this spec starts after it merges.
Kept separate from data-standard: an open job builds data-standard, and this spec starts after it merges.
Kept separate from pairs: an open job builds pairs, and this spec starts after it merges.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
