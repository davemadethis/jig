# push-privacy: a push names only the repos this one is related to

Source: jig hubnode session / 2026-12-02 / the owner (owner) (staged as push-privacy.md)

Source: The owner (owner), 2026-12-02, in jig's hubnode session, after 0.19.0: "We also need to make sure all future pushes from all repos are scrubbed of jig and other-repo references, except for repos they're related to via jig."

Source: The owner (owner), 2026-12-02, on this spec's questions: "repos may mention jig as a tool, but not jig's private details", and "scrub my email, name and session IDs too". Asked whether the rules check public repos only: "y".
Scope: 1.0.0/privacy

Source: The owner (owner), 2026-12-02, asked whether jig only refuses a push or also offers to rewrite: "offer to rewrite and re-check the docs it rewrote". Asked whether commits show the GitHub user name and GitHub's no-reply address in place of the real name and email, in every repo: "yes, exclusively, anywhere".

## Intent
No push to a public repo, from a repo on jig, holds jig's private details, the owner's email, name or session ids, or a mention of another of the owner's repos it isn't related to through jig (a metarepo and its pararepos). Naming jig as the tool in use is fine.

## Done when
- [ ] A push whose new commits name an unrelated repo is refused before anything is sent. The message says where: file and line, file path, commit message, tag message, branch name or tag name.
- [ ] The names come from the machine's own repos list at push time (listed names, aliases, folder names). No list of names is written into any repo, jig's included.
- [ ] A refused push offers to rewrite the text it found. The refusal names `jig privacy`, which shows each change and changes nothing; the owner's yes is `jig privacy --apply <code>`, the code standing for exactly the changes shown. Afterwards the same search runs again on every doc it rewrote, and jig's own checks of those docs run again. The push goes only when both pass.
- [ ] Text already in an unpushed commit, commit message or tag is covered by the offer too. Nothing already pushed is rewritten.
- [ ] The rewrite refuses while an open job's branch holds a commit it would rewrite, naming the job and the one-push permit. It moves no job's branch.
- [ ] A name in a file path, branch name or tag name refuses the push and the message shows the rename command. jig renames nothing itself.
- [ ] The owner's first name alone refuses a push: whole word, exact case.
- [ ] `LICENSE`, `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` give the GitHub name, and no other name or email of the owner's.
- [ ] Every commit and tag, in every repo on jig, is made with the owner's GitHub user name and GitHub's no-reply address and nothing else. Git's settings are changed on the owner's yes. A push of a commit made under any other name or address of the owner's is refused, with the same offer.
- [ ] A repo's own names, and those of its metarepo and all the metarepo's pararepos, pass.
- [ ] Every way out is covered: a hand-typed `git push`, `jig release`'s publish step, and release notes.
- [ ] jig stops writing such names itself: handoff notes, specs' `Source:` lines, merge messages, and the release commit's list of staged files.
- [ ] A name that is also an ordinary word doesn't refuse an innocent push, once the owner has marked it with `jig repos word <name>`.
- [ ] The owner can let one push through, on their word, and the message says how.
- [ ] check and the touched smoke sections pass.

## Out of scope
- What is already public: `scrub-public-history.md`.
- Private repos: the text check doesn't run there (the owner, above). The author name and address apply there too ("anywhere"). One made public later is scrubbed first.

## Decisions
- jig's name as a tool is fine, so `.jig/` can be pushed. Its private details are the jig repo's own specs, reports, sessions and work (the owner, above).
- Interpreted: "anywhere" covers private repos, and both of the owner's computers.
- Interpreted: "re-check the docs it rewrote" means the privacy search and the repo's own checks of those docs, and no full test run.
- The owner, 2026-12-03: "rewrite offer: a command I say yes to".
- The owner, 2026-12-03: "first name: stop the push".
- The owner, 2026-12-03: "LICENSE and plugin files: use my GitHub name instead".
- The owner, 2026-12-03: "open jobs: wait until they close, or I let that push through".
- The owner, 2026-12-03: "file, branch and tag names: stop the push and show the rename command".
- Interpreted: the family is the metarepo and all its pararepos, so sibling pararepos are related.
- Interpreted: every listed name refuses by default. One marked with `jig repos word <name>` refuses only (a) after an account the owner's own remotes use (`account/name`), in any URL or ssh address of one, or as `name.git`; (b) as a sibling or home path to the checkout (`../name`, `~/.../name`, the checkout's own path). Nothing else: an innocent push passing decides.
- Interpreted: jig's private details, seen from another repo, are pointers into jig's own `.jig/project` and `.jig/process`, its checkout path, and session ids. Its spec names are ordinary phrases and don't count.
- Interpreted: a rewrite keeps another person's authorship, and drops the signature of a commit it rewrites, saying so first.
- Interpreted: a UUID is a session id when its line speaks of a session, a resume or a chat, whatever the punctuation or link round it; a bare one passes, since firmware uses them.
- Interpreted: after a rewrite jig runs `jig check` on what the rewrite changed, never the repo's `check.sh`.
- Interpreted: no `repos.json` is a warning and the other searches run; an invalid one refuses the push.
- Interpreted: only text is searched, not binary files or built artifacts.
- Interpreted: hooks can't stop `--no-verify`, `core.hooksPath`, a clone with no hooks installed, or an upload made by hand; `docs/hooks.md` says so.
- Interpreted: the release notes file is `release.notes` in the config, `dist/notes-{version}.md` by default, since jig has no other way to find it.
- Interpreted: paths on the owner's computer hold their name, so they count too.
- Interpreted: a commit that holds no jig is checked by the privacy search alone, rewritten, and its files named as unchecked.

## Touches
- `plugin/templates/jig/jig.py` (a pre-push check, handoff, merge and release text)
- `plugin/templates/jig/process/rules/*.md`, the skills that write `Source:` lines, `docs/hooks.md`
- `plugin/templates/jig/process/templates/spec.md`, `docs/commands.md`, `CHANGELOG.md`
- `LICENSE`, `plugin/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`
- `tests/smoke.sh`, `marketing/FEATURES.md`

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
