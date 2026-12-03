# push-privacy: a push names only the repos this one is related to

Source: jig hubnode session / 2026-12-02 / the owner (owner) (staged as push-privacy.md)

Source: The owner (owner), 2026-12-02, in jig's hubnode session, after 0.19.0: "We also need to make sure all future pushes from all repos are scrubbed of jig and other-repo references, except for repos they're related to via jig."

Source: The owner (owner), 2026-12-02, on this spec's questions: "repos may mention jig as a tool, but not jig's private details", and "scrub my email, name and session IDs too". Asked whether the rules check public repos only: "y".
Scope: 1.0.0/privacy

Source: The owner (owner), 2026-12-02, asked whether jig only refuses a push or also offers to rewrite: "offer to rewrite and re-check the docs it rewrote". Asked whether commits show the GitHub user name and GitHub's no-reply address in place of the real name and email, in every repo: "yes, exclusively, anywhere".

## Intent
No push to a public repo, from a repo on jig, holds jig's private details, the owner's email, name or session ids, or a mention of another of the owner's repos it isn't related to through jig (a metarepo and its pararepos). Naming jig as the tool in use is fine.

## Done when
- [ ] A push whose new commits name an unrelated repo is refused before anything is sent. The message says where: file and line, commit message, tag message or branch name.
- [ ] The names come from the machine's own repos list at push time (listed names, aliases, folder names). No list of names is written into any repo, jig's included.
- [ ] A refused push offers to rewrite the text it found. It shows each change first and makes none without the owner's yes. Afterwards the same search runs again on every doc it rewrote, and jig's own checks of those docs run again. The push goes only when both pass.
- [ ] Text already in an unpushed commit, commit message or tag is covered by the offer too. Nothing already pushed is rewritten.
- [ ] Every commit and tag, in every repo on jig, is made with the owner's GitHub user name and GitHub's no-reply address and nothing else. Git's settings are changed on the owner's yes. A push of a commit made under any other name or address of the owner's is refused, with the same offer.
- [ ] A repo's own names, and those of its metarepo or pararepos, pass.
- [ ] Every way out is covered: a hand-typed `git push`, `jig release`'s publish step, and release notes.
- [ ] jig stops writing such names itself: handoff notes, specs' `Source:` lines, merge messages, and the release commit's list of staged files.
- [ ] A name that is also an ordinary word doesn't refuse an innocent push.
- [ ] The owner can let one push through, on their word, and the message says how.
- [ ] check and the touched smoke sections pass.

## Out of scope
- What is already public: `scrub-public-history.md`.
- Private repos: the text check doesn't run there (the owner, above). The author name and address apply there too ("anywhere"). One made public later is scrubbed first.

## Decisions
- jig's name as a tool is fine, so `.jig/` can be pushed. Its private details are the jig repo's own specs, reports, sessions and work (the owner, above).
- Interpreted: "anywhere" covers private repos, and both of the owner's computers.
- Interpreted: "re-check the docs it rewrote" means the privacy search and the repo's own checks of those docs, and no full test run.
- Interpreted: paths on the owner's computer hold their name, so they count too.

## Touches
- `plugin/templates/jig/jig.py` (a pre-push check, handoff, merge and release text)
- `plugin/templates/jig/process/rules/*.md`, the skills that write `Source:` lines, `docs/hooks.md`
- `tests/smoke.sh`, `marketing/FEATURES.md`

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
