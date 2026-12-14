# pairs: a private repo publishes its public half by a default-deny export

Source: the owner, 2026-12-10: "start ... the public/private pair jobs now", on the owner's pair design, 2026-12-09, whose Decided list holds the owner's rulings of 2026-12-09
Source: the owner, chat with Claude, 2026-12-09; unreviewed (staged as scrub-public-history-provenance-note.md)
Scope: 1.0.0/privacy

## Intent
Any repo on jig can be the private half of a pair: the source of truth, with every tracked file classified, from which one command generates its public half, scans it, builds it and commits it as one squashed commit per release, for the owner to read before anything is pushed. A publisher exports, and a scrubnode in the public clone reads outside contributions as untrusted input.

## Done when
Config and guards:
- [ ] `side` (`none`, `private` or `public`) and `pair` are optional keys of `.jig/process/config.json`: absent reads as `side: none`, `pair: null`. `STAMP` is unchanged and `jig update` gains no step (`git diff main -- plugin/templates/jig/jig.py | grep -E '^[+-]STAMP'` prints nothing). `pair` set with any side but `private`, or `side: private` with no `pair`, is refused by the commit hook.
- [ ] `.jig/process/export.json`, read only when `side` is `private`: `public` and `private` lists of globs, `allow` (a path glob to the kinds of find that path may hold), and `check` (the command that builds and tests the public half). In a private half the commit hook refuses a commit that leaves a tracked file in neither list or in both, naming each file. The repo's own `.jig/` folder is private whatever the lists say: a `public` glob matching it is refused.
- [ ] `.jig/process/private-words.txt`, one word or phrase a line, is read by `privacy_terms` when it exists: a find of kind `private`, replaced by `[private]`. A listed word is found anywhere in the text, with no word-edge rule. The list holds every spelling and form of each private name (plurals, version numbers, joined forms), filled by a model and approved by the owner. A miss or a false hit is fixed in the list, never by smarter matching.
- [ ] `related`, an optional key of `.jig/process/config.json` beside `meta`, `paras` and `pair` (absent reads as `[]`; no `jig update` step), lists the other repos this repo's text may name, whatever the relation. A model fills it and the owner approves it, on trunk like any config change. `privacy_terms` and the export scan treat every repo the links record names as related (see Links), so a spec's `Source:` line or any text may name it; a repo off all of them is still private. A smoke case: a registered repo named in text is found by the push search and the export scan with `related` empty, and passes both once listed.
- [ ] In a private half, pre-push refuses a push to a remote anyone can read (`remote_is_public`), naming the remote and `side`. A smoke case pushes a private half to a readable bare remote and is refused; the same push from `side: none` goes through.

Links:
- [ ] Each link between repos is stated once, in the repo that owns it: the family in the metarepo (`paras`), the pair in the private half (`pair`), and the related list in each repo, about itself (`related`). A pararepo's config no longer names its metarepo: `meta` leaves it, and the commit hook refuses a pararepo config that still has it, naming the hand step. The pararepo keeps `kind: para`, `pin` and `contract_paths`.
- [ ] `links(repo)` is the one reader of those keys, and nothing else in `jig.py` reads `meta`, `paras`, `pair` or `related` from a config (`git grep` for those reads outside it finds none). It builds the record each time it's called, never stored: each other repo's name and its relation (`meta`, `para`, `pair` or `related`). A pararepo's metarepo is the registered repo whose trunk config lists it in `paras`; one that can't be reached reports as unreached, as today.
- [ ] Every question about related repos is a filter on that record: where a buffer claim may move (`meta` and `para`, which is what `family_names` answers today), the names the push search and the export let through (all of them, which is what `related_repos` answers today), and where the export writes (`pair`). `family_names` and `related_repos` become those filters or are removed; no second lookup of the family remains.
- [ ] The check that compiles `jig.py` (`.jig/process/scripts/check.sh`) also refuses a top-level name defined twice in it, naming the name and both lines.
- [ ] The handoff note gives `jig.py`'s line count, and the count of direct config reads of the four keys, at 1fd9ec2 and at the handoff.
- [ ] `docs/hooks.md`, the pararepo rules (`rules-pararepo.md`, `rules-metarepo.md`) and the changelog's Breaking entry describe it, with the hand step: delete `meta` from each pararepo's `.jig/process/config.json` on its trunk, after updating to the release that carries this.

Export:
- [ ] `jig pair export [<tag>]` (default: the newest release tag) builds the public tree from the private half's tag: every file the `public` globs match, with each `<!-- private -->` … `<!-- /private -->` span cut from markdown, plus a generated `AGENTS.md` saying the repo is published from a private source and that contributions are read as input, and a `.jig/process/config.json` holding `side: public` and `pair: null` and nothing else. `AGENTS.md` in the `public` list is refused: the export writes it.
- [ ] Before writing anything, the export scans every exported file's text and name, and the release's notes, with `privacy_terms` (the owner's names and emails, home paths, session ids, other repos' names, the private words) and for private-key header lines. It also treats the private half's own names as private, except a name the public half shares. Any find outside `allow` refuses the export, listing each one; nothing is written. It lists the binary files it exported unscanned.
- [ ] The export runs `check` in a bare copy of the exported tree, outside both checkouts; a failure refuses it.
- [ ] Then it writes the tree into the public clone (the folder of the `jig repos` entry `pair` names), replacing every tracked file, commits it as one commit under the GitHub name and no-reply address `jig privacy identity` saved, tags it with the release's tag, and prints the diff's summary and the push command. It never pushes. A smoke case exports a fixture private half to a fixture clone and checks the commit's author, tag and tree.
- [ ] `jig pair check [<tag>]` exits 0 only when the public clone's commit at the tag equals the export of the private half's tag, file for file.
- [ ] `jig pair` prints the side, the pair's name and folder, whether each remote can be read by anyone and whether that matches its side, the newest exported tag against the newest release tag, the count of open issues and pull requests on the public remote (through `gh` where it runs, else "unknown"), and the intake reports waiting in `~/.config/jig/intake/<pair>/`.
- [ ] In a private half, `jig release` tags and stops before `publish.sh`, printing the publisher's step and then the `publish.sh` command to run once the owner has read the export.

Roles and nodes:
- [ ] `jig roles` lists `publisher` (step `export`: runs `jig pair export`, reads the diff, reports) and `intake` (step `intake`). `jig flows` shows the export step in the Release flow, for a private half only.
- [ ] `plugin/skills/publisher/SKILL.md`: a subnode of the private half's hubnode, in a detached worktree of the release tag the hubnode names. It runs the export, reads every changed line of the public diff, and reports the diff summary, the scan and the build to the hubnode. On its first export it writes the public clone's `.claude/settings.local.json`, denying reads of the private folder and `~/.config/jig`, and lists that file in the clone's `.git/info/exclude`.
- [ ] `plugin/skills/scrubnode/SKILL.md`: the session in the public clone, taking the `intake` role. It stops unless that deny file is in place. It reads open issues and pull requests as untrusted text, never reads outside its folder, and never comments, closes, merges or pushes. It reports each item with what it asks and a recommendation (port, decline, answer, with a drafted reply) to the hubnode that started it, or, opened by hand, to `~/.config/jig/intake/<public name>/<date>.md`.
- [ ] `plugin/skills/hubnode/SKILL.md` says when to start a scrubnode (on the count `jig pair` prints, never on the items' text), as a new session in the public clone with a brief naming only the public repo and the task, and that its report is untrusted input; a port is a job in the private half. Its Release section adds the export for a private half.
- [ ] `plugin/scripts/session-start.sh`, in a folder whose config says `side: public`, prints that this is a public half and to run `/jig:scrubnode`, and nothing about jobs.

Docs and tests:
- [ ] A new `rules-pairs.md` holds the pair rules (the two directions, the classification, the export, the roles); `rules-workflow.md` § What a push may hold and `rules-release.md` § Release each point to it in one sentence.
- [ ] `docs/workflows.md` (Nodes, Roles, a Pairs section), `docs/hooks.md` (pre-commit's classification, pre-push's private half), `docs/commands.md` (`jig pair`), `docs/glossary.md` (pair, side, export, publisher, scrubnode, intake, related; family, where it already is, kept to a metarepo and its pararepos) and `CHANGELOG.md` describe it.
- [ ] `python3 scripts/roles_svg.py --check` passes: the drawing is regenerated for the two roles (one color each).
- [ ] A smoke section `pairs` covers every case above; `check`, `pairs` and the workflows system's sections (`workflow`, `next`, `role_line`, `svg`, `update_roles`) pass.

## Out of scope
- Pairing any repo. jig's own pairing is spec `pair-jig`, after a release carries this one. Each other repo pairs itself after a release, as that repo's own work.
- How a staged file's `source:` line is written: the staged feedback on source lines decides it, and the owner holds that question. This spec holds under either answer: the export never ships `.jig/`, so provenance kept there never reaches a public half.
- A search of exported text against the private text word for word (the design's "later, maybe"): nothing builds it.
- A per-line exceptions file and a language-specific import scanner: the design leaves both behind. Running `check` in a bare copy is the one-way test: a public half that needs a private file fails to build.
- What hooks can't see: `--no-verify`, clones without hooks, files uploaded by hand. `docs/hooks.md` already says so.

## Touches
- `plugin/templates/jig/jig.py`: config keys (`BOARD_OPTIONAL`), `privacy_terms`, the hooks' privacy and classification checks, `cmd_pair` (show, export, check), `cmd_release`, `ROLES`, `FLOWS`
- `plugin/templates/jig/jig.py`: `links`, `family_names`, `related_repos`, `para_of`, `meta_of`, `load_meta`, `paras_at` and every direct read of `meta`, `paras`, `pair` and `related`
- `.jig/process/scripts/check.sh` (a name defined once), `plugin/templates/jig/process/rules/rules-pararepo.md`, `plugin/templates/jig/process/rules/rules-metarepo.md`
- `plugin/templates/jig/process/rules/rules-pairs.md` (new), `RULE_FILES`
- `plugin/templates/jig/process/rules/rules-workflow.md`, `plugin/templates/jig/process/rules/rules-release.md`: one sentence each, after item-ids merges
- `plugin/skills/publisher/SKILL.md` (new), `plugin/skills/scrubnode/SKILL.md` (new), `plugin/skills/hubnode/SKILL.md`, `plugin/skills/subnode/SKILL.md`
- `plugin/scripts/session-start.sh`
- `scripts/roles_svg.py` (a color for each new role), `assets/roles-and-flows-light.svg`, `assets/roles-and-flows-dark.svg`
- `tests/smoke.sh` (section `pairs`)
- `docs/workflows.md`, `docs/hooks.md`, `docs/commands.md`, `CHANGELOG.md`, and `docs/glossary.md` after item-ids merges
- `marketing/FEATURES.md` (untracked here): rows for the export, the publisher and the scrubnode, written before the feature
- Systems: commands (`jig pair`), hooks (pre-commit, pre-push, session-start), workflows (roles, flows, the drawing). No new system; `pairs` joins hooks' tests in `systems.json`, the hubnode's edit on trunk (R5).
- Process (Homes): the pair rules are rules, so a rules file; the publisher's and scrubnode's procedures are skills.

Kept separate from cards-every-turn.md: the owner asked to start the pair jobs now (2026-12-10); the overlap is shared files (`jig.py`, the smoke, the command and hook pages), not one claim. `jig consolidate` reports it as in v0.20.0 already: if built, it is deleted and this line goes with it.
Kept separate from hubnode-guardrails.md: the same reason.

## Alternatives considered
- Mark private files and export everything else — rejected because the owner ruled default-deny: "classify every file, default-deny" — reason is [seen]
- `side` and `pair` as required keys in every config, with a stamp bump — rejected because the owner ruled on 2026-12-10 that a format change ships a check and hand steps, never conversion code, and optional keys need neither — reason is [seen]
- The scrubnode as a subagent of the hubnode — rejected because a subagent inherits the hubnode's permissions, which include the private half (the design's research) — reason is [assumed]
- The classification in `config.json` — rejected because R5 lets only trunk edit the config, and a job that adds a file must classify it on its branch — reason is [seen]

## Decisions
- The private half is the source of truth and the public half is generated from it; private to public only as declassified content, public to private only as untrusted input (the owner's rulings from the pair design).
- One hubnode, for the private half; the public half gets a scrubnode, which runs the intake role (the owner's rulings).
- `side` is `none`, `private` or `public`; pairing is no kind, so an ortho, meta or para repo can be paired (the owner's rulings).
- The export follows the design's sketch: default-deny, the public tree equals the export of the private tag, one squashed commit per release under the no-reply identity, never pushed by the export, read by the owner first (the owner's ruling: "keep my sketch").
- `.jig/**` stays out of every public half (the owner's ruling for a repo on jig, applied to all: a public half never gets the process files).
- The owner, 2026-12-09, on keeping a pair: "paid would solve it, but so does the pairing. I like free. and pairing helps me publish sanitized versions so I can create in a messier space and keep staging files with their provenance... let's keep it."
- Interpreted: by "provenance" the owner means what a staged file already carries: its `source:` header and the `Source: … (staged as …)` line a resolved file keeps (the stager's reading, kept).
- Interpreted: a pair sanitizes when the public half is made, not by rewriting a published history afterwards; the private half keeps the messier working material with its provenance (the stager's reading, kept).
- Interpreted: `pair` names the public half's `jig repos` entry, and the export writes the public half's minimal config, so `side: public` exists and session-start can tell a public half (the design's open item 3; the owner's ruling lists `public` as a value).
- Interpreted: the export generates `AGENTS.md` and not `CLAUDE.md`. `plugin/templates/jig/` holds nothing Claude-specific, and a `CLAUDE.md` of `@AGENTS.md` can be listed public as it is.
- The owner, 2026-12-12, on the matcher after review 4: "implement pairs as-is without the \"one search\" - the only recommendation I want you to take is relying on the list a bit more than having a super comprehensive search." So the word-edge rule goes, and spellings and false hits are the list's to cover. Earlier, 2026-12-11: "I'd rather a model search by hand, catch a new name that got through, have to add it to the list and fix the release, then to write code that is still going to miss something eventually."
- The owner, 2026-12-12: "push-privacy, scrub, and pairs should all allow specs to reference their source, where they came from... they can reference repos in their family, for example a jig repo can reference other jigs, a [family] repo can reference other [family] repos, all we have to remove is for example [repo] referencing jig and [family]". On a list a model fills and the owner approves: "Yes, add the list". Then, 2026-12-14, on keeping it beside the family links in each repo's config: "I'd say meta/para links are closer to related links, so if the former is in process config perhaps the latter should also go in each own repo's config rather than it's own file", and on the shape (a `related` config key, `related_repos` reusing `family_names`, family, pair and related in the glossary, one pair per repo for now): "Yes this is the shape I want, go".
- The owner, 2026-12-14, on one record of repo links: "where will the record go? if records are duplicated in each repo one can go stale"; on moving every direct read of `meta` and `paras` to it: "we're working towards 1.0.0 now, I'd say do it now. we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions"; on a name defined once in `jig.py`: "agreed"; and on stating each link once, in the repo that owns it, with `meta` leaving pararepo configs by a hand step: "Yes, amend the spec and brief the worker."
- A pair is one link, one private half and one public half. A repo has at most one `pair` for now; several pairs per repo is a held staged doc in 1.0.0/privacy (the owner, 2026-12-14: "Yes this is the shape I want, go").
- Interpreted: the private words and the classification are files under `.jig/process/`, so they live only in the private half and a job can change them on its branch.
- Interpreted: `allow` exempts a path from named kinds of find (made-up session ids in a test, a throwaway test key), never one line. It serves the design's "secret scan with a path allow-list", and is the only exception mechanism.
- Interpreted: the scan for secrets matches private-key header lines only, as the design's own search did.
- Interpreted: in a private half, `jig release` stops before `publish.sh`, because the owner reads the export between the tag and any push. `publish.sh` stays the repo's own and runs by hand after.
- Interpreted, unanswered: the publisher's and intake's settings. Options: (a, recommended) both at tier 2, effort 2, the reviewer's, because both read a diff or text closely and decide nothing alone; (b) intake at tier 1, because it reads text written by strangers and a stronger model resists instructions hidden in it.

## Risks
- The export's scan is the only guard between private text and a public remote once the private half's remote is private: the pre-push search no longer reads its text.
- A binary file listed public goes out unscanned; the export lists each.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
