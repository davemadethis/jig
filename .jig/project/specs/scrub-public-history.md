# scrub-public-history: the owner's public repos hold no private details, before 1.0.0

Source: jig hubnode session / 2026-12-02 / the owner (staged as scrub-public-history.md)

Source: the owner, 2026-12-02, in jig's hubnode session: "stage a spec to scrub the repo before 1.0.0." On this spec's questions: "scrub my email, name and session IDs too", and "scrub all my public repos". Asked whether commits show the GitHub user name and GitHub's no-reply address in place of the real name and email: "yes, exclusively, anywhere".
Scope: 1.0.0/privacy

## Intent
Before 1.0.0, the history of each of the owner's public repos (files, commit messages, authors, tags and releases) holds no unrelated repo's name, no private detail of jig, and not the owner's email, name, home folder or session ids. jig goes first, then the others one at a time.

## Done when
- [ ] The list of public repos is read from GitHub and approved by the owner. Each repo gets its own steps below, its own copy and its own word.
- [ ] A read-only search lists every mention on every branch and tag: files in every commit, file names, commit and tag messages, authors and committers, release notes and attached files. It searches for what `jig privacy` refuses in a push. The owner sees it before anything changes. A rough count on 2026-12-02, with loose matching, found names in up to 108 handoff notes and 32 public commit messages.
- [ ] The owner approves the list of what to replace, remove or keep.
- [ ] A full copy of the repo as it was (every branch, tag and release file) is saved off this disk and checked by restoring it.
- [ ] The rewrite is done on a fresh copy. The same search finds nothing there, and the files on main differ only where planned. The complete check passes there.
- [ ] On the owner's word, main, the branches and the tags are replaced on GitHub, and each release still points at its tag with its file attached.
- [ ] A new clone from GitHub passes the search, and the plugin installs and updates from it.
- [ ] This Mac and the PC work from fresh copies, and no old copy can push the old history back.
- [ ] Commit ids quoted in notes, specs and decisions are updated or dropped.
- [ ] After the scrub, jig's roadmap scopes hold the staged files they list, with other repos' names taken out first, in place of the `roadmap-1-0-0-*.md` files (the owner, 2026-12-02: "roadmap A now, then B after the privacy scrub").

## Out of scope
- Copies other people already have, and pages search engines or GitHub keep for a while: GitHub support can be asked to clear its cached copies, which is the owner's request to make.

## Owner's answers
The owner, 2026-12-07, after pushing 0.20.0 under the real email: "its okay if we push now, but immediately after we should clean up that commit and release and all priors." On the open questions: "1a, 2a, 3a":
1. The old handoff notes keep their place in history, with the names edited out.
2. Every release before 1.0.0 stays, rewritten clean and re-pointed at its rewritten tag, with its file attached.
3. `jig privacy identity --apply` ran on this Mac on 2026-12-07: new commits carry the GitHub name and no-reply address.

## Touches
- The whole history of each public repo: `.jig/process/handoffs/**`, `.jig/process/retros/**`, `.jig/project/**`, `CHANGELOG.md`, `README.md`, every file in every commit, commit and tag messages, authors and committers
- The GitHub releases and their attached files
- No file on main changes except where the approved list says

Kept separate from cards-every-turn.md: the scrub rewrites history and builds no feature; the overlap is only its Touches naming all of `.jig/project/**`.
Kept separate from hubnode-guardrails.md: the same reason.

## Alternatives considered
- Delete the public repos and push fresh ones with one squashed commit — rejected because the owner chose to keep the releases and the old handoff notes in history (answers 1 and 2) — reason is [seen]
- Rewrite only the newest commits — rejected because the owner asked for "that commit and release and all priors" — reason is [seen]

## Decisions
- Past commits and tags show the GitHub user name with its no-reply address (the owner, above).
- Interpreted: "exclusively" keeps the GitHub user name, and the plugin's marketplace name, public.
- Interpreted: the registered repos whose names `jig privacy identity` calls possible ordinary words stay searched as names; none is marked with `jig repos word` (the owner, 2026-12-07: "they're my product names almost certainly").

## Risks
- Rewriting changes every later commit id. Links to commits break, and an old copy that pushes would bring the names back.
- A wrong rewrite can lose work. The saved copy is the way back.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
