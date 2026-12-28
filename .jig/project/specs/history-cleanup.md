---
id: 01MA26XHVS5BQ8PY76MX4X186T
kind: spec
target: this
change: new
destination: .jig/project/specs/history-cleanup.md
source: the owner, 2026-12-15, in jig's hubnode session: "#3 Retroactive cleanup. Once the two above are taken care of, I want to retroactively clean up all the repos in my github folder." On the proposal: "Yes, draft both".
---
# history-cleanup: every repo in the owner's GitHub folder is cleaned to the privacy rules, history included

Source: the owner, 2026-12-15, in jig's hubnode session: "#3 Retroactive cleanup. Once the two above are taken care of, I want to retroactively clean up all the repos in my github folder." On the proposal: "Yes, draft both".
Source: the owner, 2026-12-02, in jig's hubnode session: "scrub my email, name and session IDs too", "scrub all my public repos", and on commits showing the GitHub user name and no-reply address: "yes, exclusively, anywhere".
Source: jig hubnode session / 2026-12-02 / the owner (staged as scrub-public-history.md)
Source: a repo on jig, 2026-12-17: "A history rewrite leaves notes naming commits that are gone": its items read as never ended, and the checker refused closed specs' holds. The owner, 2026-12-23: "point history-cleanup's line at rewrite-steps".

## Intent
Each repo in the owner's GitHub folder, one at a time and on the owner's word for each, has its whole history (files in every commit, file names, commit and tag messages, authors and committers, releases and their files) rewritten to `privacy-tokens`' rules: a repo outside its family, the family's name and an id leaving the family as their tokens, names inside the family left plain, the owner's details as "the owner", `~` or `[id]`, every commit under the GitHub name and no-reply address.

Opens once 0.22.0, which carries `privacy-tokens` (its `jig privacy history`), is released and installed in each repo by `/jig:update`.

## Done when
- [ ] The repos are the folders in the owner's GitHub folder that `jig repos` lists, approved by the owner as a list. Each gets the steps below and its own word.
- [ ] Per repo, by hand: `jig privacy history` lists the finds and the owner approves the replacements `--replacements` writes; a full copy (every branch, tag and release file) is saved off this disk and checked by restoring it; the rewrite runs on a fresh copy with `git filter-repo` and those files; `jig privacy history` there finds nothing and the files on main differ only where the replacements say; the repo's complete check passes there.
- [ ] Per repo, on the owner's word: main, the branches and the tags are replaced on GitHub, each release points at its rewritten tag with its file attached, and a new clone passes `jig privacy history`.
- [ ] This Mac and the PC work from fresh clones of each cleaned repo; `privacy-tokens`' push check refuses an old copy's text if one ever pushes.
- [ ] Per repo, right after its rewrite and with no job open: the one trunk commit `rules-workflow.md` (What a push may hold) names, rewriting each note's `Commit:` and each record's `idea NN (<commit>)` from filter-repo's commit map, passes the hook without `--no-verify`; other commit ids quoted in notes, specs and decisions are updated or dropped.
- [ ] Repos cleaned on 2026-12-08/09 (jig, carbon-jig, zenshape) are searched the same way; their "another repo" lines stay, and only what the search still finds is rewritten.

## Out of scope
- Copies other people hold, and pages GitHub or search engines cache: GitHub support can be asked to clear its cached copies, which is the owner's request to make.
- Any repo outside the owner's GitHub folder.

## Touches
- jig's own notes, specs and decisions where they quote old commit ids
- By hand, the owner's: each repo's history on GitHub, its releases, the backups, each machine's clones
- Process (Homes): the per-repo steps are a runbook this spec's Done when holds; nothing outlives it

## Alternatives considered
- Delete each public repo and push one squashed commit — rejected because the owner kept the releases and the old handoff notes in history (scrub-public-history's answers 1 and 2, 2026-12-07) — reason is [seen]
- A rewrite command inside jig — rejected because migrations are by hand: jig writes the search and the replacements (built in `privacy-tokens`), and `git filter-repo` does the rewrite — reason is [seen]

## Decisions
- Inside a family, names stay plain (the owner, 2026-12-15: "yes keep this exemption"; one family name per repo, in the jig config).
- The old handoff notes keep their place in history, edited; every release stays, rewritten and re-pointed (the owner, 2026-12-07: "1a, 2a, 3a").
- One repo at a time, each on its own word: every repo but jig is another repo, read-only without the owner's word.
- The plan covers one repo, another flavor of jig, as the owner ruled on 2026-12-28. Every other repo waits for the owner to ask.

## Risks
- Rewriting changes every later commit id; links to commits break.
- A wrong rewrite can lose work; the saved copy is the way back.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
