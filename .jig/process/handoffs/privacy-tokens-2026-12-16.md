# Handoff: privacy-tokens

Commit: 5c91a8109ad146551820ecdc142a7c83a2f8aac5
Date: 2026-12-16
Spec: .jig/project/specs/privacy-tokens.md
Id: 01MA26XHYM15FA2GNFPXFD1S9G
Scope: 1.0.0/privacy
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-privacy-rewrite-misses-job-branches.md)
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-source-line-hides-provenance.md)
Source: the owner, chat with Claude, 2026-12-09 (staged as scrub-public-history-provenance-note.md)
Deferred: .jig/process/deferred/privacy-tokens.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change (a stale clause removed after random-ids, one docs line), waived by the owner

## Built
The owner's details never enter a commit, and a registered repo outside this repo's family is
written only as its token, both checked in a repo with a public remote (pre-commit, commit-msg,
pre-push backstop). Tokens are HMAC-SHA256 under `~/.config/jig/token-key`; families are one name
per `jig repos` entry. Every writer of another repo's name into committed text goes through
`repo_ref`, and every reader through the token-aware match (`name_in`, `with_tokens`): proposal
branches and their opening commits, `- meta:` lines, citations, move-in and roadmap claims, the
pin bump, the end message, the move log, staged files' `source:`/`from:`, sync's pin commits.
`jig privacy history` lists what history-cleanup rewrites. The pair exemption, the `related`
list, the word list, the unpushed rewrite and the production-host check are gone.

## Done-when evidence
Runs: at 547929c (sweep plus sync), `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc 0, and smoke privacy pairs staging repos inbox metarepo data pararepo family family_items family_report movein move moves pin_bump touches roadmap_edit folders ideas_labels ideas_meta buffer_answered entry_globs glossary pararepo_commands spaces supersede sync_buffer waiting: 1105 PASS, 0 FAIL. At 892cfe1 (the roadmap --edit fix), check rc 0, and smoke family_items roadmap_edit family family_report: 155 PASS, 0 FAIL.
- identity.json and `--home`: smoke privacy (identity, `--apply`, `--home <path> --apply` cases) PASS.
- token-key written once, 32 bytes, never in a repo: smoke privacy (key cases) PASS; the isolation case says the real config folder is unchanged.
- token form, `jig repos` prints it: smoke repos and privacy PASS.
- family field, `repos family`, `--remove`, outside-family warning: smoke repos ("repos family: one family name on each repo named…") and privacy PASS.
- a token finds its repo (`repo_matches`): smoke staging, inbox, metarepo, family PASS.
- commit hook refusals and plain family names: smoke privacy (outside-family refused, token passes, family passes, home folder refused, merge resolution and file-name cases) PASS.
- jig writes tokens outside the family, readers token-aware: smoke family, movein, move, pararepo (new: "a citation written with the metarepo's token…" and "outside the family, the branch, its opening commit and the spec's line name no plain repo or folder"), pin_bump, family_items (new: claim/spec/subjects and staged label by token) PASS. Item ids are ULIDs since random-ids, so no id carries a repo.
- commit check only with a public remote, push backstop: smoke privacy (no public remote passes, refused once it has one, private push not searched) PASS.
- removals: `grep -rn 'private-words|related_repos|repos word|hash-host' plugin/ docs/` finds only `production_host` in plugin/templates/skills/database/SKILL.md, dev-database-only's file, which I may not edit; `TOOL_NAME = "jig"` at jig.py:10469.
- `jig privacy history` and `--replacements`: smoke privacy (history cases on a test repo) PASS.
- `pairs` export searches these terms: smoke pairs PASS.
- staged `source:`/`from:` by token, names beside tokens in `jig staging`/rig: smoke staging PASS.
- production-host check gone, `jig schema check` says the key is no longer read: smoke data PASS; rules-data.md D19, docs/data.md and docs/commands.md say so.
- rules and skills state the two rules: rules-workflow.md:62-70, rules-pairs.md, rules-staging.md, the stage/drafter/feedback/hubnode skills, docs/commands.md:120-121 (read, and checked by the reviews).
- hubnode skill sentence: `grep -c "Relay a subnode's report in its facts" plugin/skills/hubnode/SKILL.md` → 1.
- privacy section's made-up names: smoke privacy uses vexaro, zorvil-app, quartz-lamp, ember-* (no prose words), PASS.
- check and smoke privacy pairs staging repos inbox metarepo pass: above.
Test sections run: the 28 above.

## Review
Round 1, review-work main...c4c7aa7: 3 blocking (merge refused for committed lines: fixed; ids rewritten outside the family: dropped by the owner's id ruling, ids_to removed; TOOL_NAME: the spec line amended on the owner's word); taken: 8 should-fix (S10 dropped by ruling with the host check removed), 3 optional; deferred: 0
Round 2, review-change c4c7aa7..cc93940: 2 blocking (merge refused for committed file names; pin bump plain), both fixed; taken: 3 should-fix, 2 optional; deferred: 0
Round 3, review-change cc93940..2952911: 3 blocking (readers literal; plain `now` targets; proposal branches and opening commits plain), fixed as one principle sweep, recorded without Bug on the owner's word (2026-12-16); taken: 1 should-fix (sync pin commits); deferred: 1 (optional)
Round 4, review-change 2952911..547929c (the sweep and the sync onto random-ids): 1 blocking (roadmap --edit/hold's claim, subject and label), fixed at 892cfe1, recorded without Bug on the owner's word (2026-12-16); taken: 0 should-fix; deferred: 1 (optional)
Round 5, review-change 547929c..892cfe1: waived by the owner (2026-12-16, "skip the review and hand off privacy-tokens")
Docs-only lines after the review (waived, docs-only review-change):
- f8859b1, plugin/templates/jig/process/rules/rules-workflow.md:67-68: the clause "an item id's repo prefix is such a name too" goes. Item ids are ULIDs since random-ids (`new_item_id`), so none carries a repo.
- 5c91a81, docs/metarepos.md:53: "the repo by its token outside the metarepo's family" states jig.py:14265-14266, open_proposal's `me = repo_ref(main_root().name, loc)` and `branch = proposal_branch(me, slug)`.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: `repos` (family, tokens), `privacy` (identity, history), and `schema check` telling a config still holding `data.production_host` to delete it   (5 files)
- [x] docs/data.md — updated: `production_host` is no longer read; D19 is the owner's   (2 files)
- [x] docs/hooks.md — updated: the commit check with a public remote, the token to write, the push backstop   (1 file)
- [x] docs/jobs.md — no change because R5 names `propose/` branches without saying how a repo is written in them, and that still holds   (1 file)
- [x] docs/metarepos.md — updated: `propose/<repo>-<slug>` names the repo by its token outside the metarepo's family   (1 file)
- [x] docs/records.md — no change because its buffer claims and labels name no repo and how one is written; ids it mentions are ULIDs since random-ids   (3 files)
- [x] docs/workflows.md — updated: what a push may hold (the family plain, every other repo its token)   (4 files)

## Shared files changed
- plugin/templates/jig/jig.py: the privacy search, tokens, families, and every writer and reader of another repo's name.
- tests/smoke.sh: privacy cases, token expectations outside a family, `famall`/`fam` setups where a section is about something else.
- CHANGELOG.md: the Unreleased lines for the two rules and what's gone.
- docs/commands.md, docs/glossary.md, docs/hooks.md, docs/workflows.md, docs/data.md: the commands, terms, hooks and the removed host check.
- rules-workflow.md, rules-pairs.md, rules-staging.md, rules-data.md; the stage, drafter, feedback and hubnode skills: the two rules and the family question.
- tests/fixtures/data/config.json: the removed `production_host`.

## Test by hand
In a scratch repo with a public GitHub remote: `jig privacy identity --apply`, `jig repos family` two repos, then commit a line naming a third registered repo: refused, naming its token; write the token and it passes. A pararepo outside its metarepo's family: `jig propose` makes `propose/repo-…-<slug>` there.

## Left
Nothing of the spec. The two optionals are rows in the Deferred file. history-cleanup (its own spec) runs `jig privacy history` in each repo once a release carries this.
