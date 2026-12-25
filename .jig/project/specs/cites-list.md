---
id: 01MAK8DYBRVBNT7CJ90YEPH2S2
target: jig
kind: spec
change: new
destination: .jig/project/specs/cites-list.md
source: the owner / 2026-12-23
---
# cites-list: each repo keeps one list of the text it relies on in other repos, and a held row is its pin

Source: the owner, 2026-12-23: "the row can stay, the difference does not - that's what the buffer was for and it was a better solution. the staged spec is enough imo, that's the record." On pins: "pinning to a meta could be generalized from something they do to a meta to just a dependency/requirement tool". On the two lists being one: "agreed that's one tool".

## Intent

A repo that relies on text in another repo says so in one file, a row per cited doc or section. `jig cites` shows which rows' text has changed and walks each to an end, the commit hook ties a row to the files that implement it, and `jig release` refuses while a row is changed or a held row is behind. A row may hold a tag of the cited repo; that is the pin, and it works on any registered repo.

This spec adds the new way. `family-machinery-goes.md` removes the old one.

## Givens

- `[seen]` Today a pararepo cites its metarepo through a pointer grammar, a gitignored cache filled from the pinned release, a `pin` key and a sync buffer of claims it has moved away from (`rules-metarepo.md`, `rules-pararepo.md`).
- `[seen]` The owner's roadmap and docs design sessions on 2026-12-23 proposed one file per citing repo, named `.jig/product/cites.json`.
- `[assumed]` About 350 lines come in for this spec. The design session's estimate, not traced.

## Decisions

The owner, 2026-12-23, each quoted:

- One list per citing repo; the row stays. "the row can stay"
- No difference is recorded on the list. "why are we recording a difference on a list that we're about to resolve in a staged spec? that line goes stale within a day and accumulates as junk"
- Changed text is reported, and release refuses. "report definitely, but how can we make sure that report gets where it needs to go and gets acted on? we need to know that loop closed.", then to "refuse at release?": "yes, refuse at release"
- A pin is optional. "The pin should be optional"
- The pin names what is consumed. "the pinning repo needs to know what's actually being consumed and that needs to be in the pin"
- No committed copy. "I dont think we need copy outside of the source, that's the very thing the docs repo is for." and "the pin is the single source, period"
- A held row may not sit behind. "agreed, release should refuse when a pin is behind"
- No zip. "no need for a zip at all"
- Any registered repo. "a cites row with a pin may name any registered repo"
- A changed row ends one of two ways. To the proposal "`jig sync` walks each changed cites row to one of two ends: re-stamped, or a spec for the change, the row staying changed until that lands": "yes"
- That walk is `jig cites`' own, and no command on a trunk is called sync. Asked whether sync keeps its name for a repo reading what it cites: "Fold it into cites" (2026-12-24)
- The changelog line stays where it earns its place. To "keep it for a docs repo that has pinned dependents only": "its worth it, keep it."

Filled in by the trim session:

- The command is `jig cites`. The owner, 2026-12-24: "commands are jig cites and jig links"
- The owner, 2026-12-24: "cites stays one file, a row holding both"
- The owner, 2026-12-24: "a re-stamp alone needs no new review". A commit that only re-stamps rows is on the list of changes that need no review-change, with notes and records.
- `Interpreted:` The file is `.jig/product/cites.json`. A row has `cite` (`<repo>/<path>`, with an optional `#<heading>` for one section), `hash` (of that text as last read), `at` (the cited repo's commit it was read at), an optional `guards` (globs of this repo's files that implement it) and an optional `hold` (a tag of the cited repo).
- `Interpreted:` `<repo>` is the cited repo's name in the machine's list of repos. A repo that is not on this machine is named as not reached. Its rows cannot be read, so they count as neither changed nor unchanged in a report, and `jig release` refuses on them. The owner, 2026-12-24: "release refuses, naming the repo"
- `Interpreted:` A row with no `hold` is read at the cited repo's trunk. A row with `hold` is read at that tag, and it is behind when the cited repo has a newer tag in which the cited text differs.
- `Interpreted:` `jig cites`, with no action, lists each changed, missing or behind row. `jig sync` does nothing between repos any more and names no other command. What it does on a job's branch stays until that job is renamed `jig catch-up` by another spec; after that the command is gone. The owner, 2026-12-24, on what is left of it: "not just unknown, unnamed, nonexistent, gone" For each, the session either re-stamps it (nothing here needs to change; the commit that re-stamps it is the record that someone read the change) or writes a spec for the change here, the row staying changed until that spec's work re-stamps it. `jig cites stamp <cite>` writes `hash` and `at`; `jig cites stamp <cite> --hold <tag>` moves a held row.
- `Interpreted:` A stamp also records this repo's side: `guarded`, the blob id of each file under the row's `guards` as it stands when stamped. C1 passes a guarded file the branch changed only when the file stands as `guarded` says, so a stamp made after the change answers it even where the cited text stood still, and a row never stamped answers nothing. Per file, so two jobs changing different guarded files under one row each answer for their own; when their syncs meet in `cites.json`, the job keeps both sides' rows, guards and holds, then re-stamps, and only a result that matches both sides apart from stamps counts as a re-stamp. Rejected: one combined hash per row, which makes every second job under a row re-stamp after the first merges even when it never touched that file; and comparing the row with its copy at the branch's base, which a re-stamp of unmoved text can't change. No reason and no difference is recorded.
- The commit hook refuses a change to a file under a row's `guards` unless the branch also re-stamps that row. That is the only answer the hook takes. The owner, 2026-12-24: "only a re-stamped row answers the hook" A repo working ahead of a cited doc re-stamps the row and stages its request to the doc's repo, and the staged request is the only record of the difference.
- `Interpreted:` `jig release` refuses while any row is changed, missing, behind or not reached, naming each. `jig cites`, `jig gate` and `jig rig` report them and refuse nothing.
- The owner, 2026-12-24: "fill an uncommitted folder with only the cited files". A build or test that reads held text asks `jig cites path <cite>`, which prints a path where that text is at the held tag. jig fills it on demand from the cited repo's checkout on this machine, under `.git/jig/`, with only the cited paths, and checks it against the row's hash each time. Nothing is committed and nothing is fetched from a zip. With the cited repo not on the machine the command fails, naming it.
- The owner, 2026-12-24: "add pinned text to the hash, so moving a pin re-runs the check"
- `Interpreted:` Cited text is an input to whatever reads it. A commit that changes `cites.json`, a re-stamp or a moved `hold` included, is never counted as a change that can break no test, so it still spends a check, though a re-stamp alone spends no review, and where a check records a hash of its inputs, the text `jig cites path` gives is one of them.
- `Interpreted:` The list is written by a session and approved by the owner, a row at a time, and found again with a plain search. jig suggests no rows.
- `Interpreted:` A docs-only repo that some row holds a tag of keeps the rule that a changed doc needs a line in `CHANGELOG.md`. jig asks for it where the repo's own config says its text is held by others (`held: true`), since a repo cannot see who cites it. `held` is this spec's key and says nothing about a family. The owner, 2026-12-24: "keys are docs_only, head, family and held"

## Done when

- [ ] With a row whose cited file changed on the cited repo's trunk, `jig cites` lists the row as changed; after `jig cites stamp`, it lists nothing; `jig sync` on that trunk reads no other repo and prints no pointer to another command (smoke, two throwaway repos).
- [ ] A row citing one heading is unchanged when another section of the file changes, and changed when its own section does (smoke).
- [ ] A row whose file or heading no longer exists is listed as missing (smoke).
- [ ] A commit that changes a file under a row's `guards` and not the row is refused, naming the row; with the row re-stamped on the branch it passes (smoke).
- [ ] `jig release` refuses with a changed row and with a held row that is behind, naming each, and passes with neither (smoke).
- [ ] A held row is not listed as changed when the cited repo's trunk moves and no newer tag exists (smoke).
- [ ] `jig cites path <cite>` prints a path holding the text at the held tag, byte for byte, with nothing new in `git status`; with the cited repo absent it exits non-zero, naming it (smoke).
- [ ] `jig release` refuses when a row's repo is not on the machine, naming it (smoke).
- [ ] A docs-only repo with `held: true` refuses a commit that changes a doc with no line in `CHANGELOG.md`, and one without the key does not (smoke).
- [ ] A row may cite a repo that is not docs-only and is in no family (smoke).
- [ ] `rules-docs.md` gains one section on cites, the section `family-machinery-goes.md` later folds the surviving metarepo rules into, and `docs/commands.md` and `marketing/FEATURES.md` each gain the rows for `jig cites`.

## Out of scope

- Removing pointers, the cache, the `pin` key and the buffer: `family-machinery-goes.md`.
- Showing, from the cited repo's side, which citing repos are behind: `links-report.md`.
- Moving any repo onto the list: hand steps, listed in `family-machinery-goes.md`.
- Fetching a cited repo that is not on the machine.

## Touches

- `plugin/templates/jig/jig.py` (a new `cites` part; `cmd_sync`, the commit hook, `cmd_release`, `cmd_gate`, `cmd_rig`)
- `plugin/templates/jig/process/rules/rules-docs.md`, `rules-release.md`
- `plugin/templates/jig/product/` (a template for the file), `plugin/templates/jig/process/config.json` (`held`)
- `docs/commands.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (a new `cites` section; `release`)

## Alternatives considered

- Record on the row that this repo is ahead of the doc: rejected by the owner, "that line goes stale within a day and accumulates as junk". Reason is [seen].
- Keep a committed, hashed copy of held text in the citing repo: rejected by the owner, "the pin is the single source, period". Reason is [seen].
- Deliver held text as a worktree of the cited repo at the tag: rejected because it writes into another repo's git folder and brings every file, where the row names the few that are consumed. Reason is [assumed].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
