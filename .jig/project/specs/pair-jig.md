# pair-jig: jig becomes the private half of its own pair

Source: the owner, 2026-12-10: "start ... the public/private pair jobs now", on the owner's pair design, 2026-12-09, whose Decided list holds the owner's rulings of 2026-12-09
Source: the owner, 2026-12-02, in scrub-public-history's spec, for the items this spec takes from it (Done when, "From scrub-public-history")
Scope: 1.0.0/privacy

## Intent
jig's repo is private and is the source of truth. The repo the plugin installs from is public and generated from it by `jig pair export`, one squashed commit per release, read by the owner before each push. Every copy of jig on the owner's machines works from the private repo.

Opens after a release carries spec `pairs` and `/jig:update` brings this repo onto it: `.jig/jig.py` is the installed release, and `jig pair` exists here only then.

## Done when
In order. Steps marked (owner) are the owner's by hand; (hubnode) are trunk edits R5 keeps for the hubnode; the rest is the job's branch.

- [ ] (owner) The repo the plugin installs from today is renamed on GitHub and made private. `git ls-remote` without sign-in fails on its new address, and `jig pair` reports it as not readable.
- [ ] (owner) Every clone on this Mac and the PC points `origin` at the private repo's new address before anything takes the old name: `git remote get-url origin` in each prints it. None is a copy made before 2026-12-08: `git merge-base --is-ancestor 363f6fd HEAD` succeeds in each.
- [ ] `.jig/process/export.json` classifies every tracked file: `public` holds `plugin/**`, `docs/**`, `tests/**`, `assets/**`, `scripts/**`, `.claude-plugin/**`, `README.md`, `LICENSE`, `CHANGELOG.md`, `CLAUDE.md`, `.gitignore`, `.gitattributes`; `private` holds `.jig/**` and `AGENTS.md`. `allow` exempts `tests/smoke.sh` from session finds (its made-up ids). `check` is the validator and the syntax check of `plugin/templates/jig/jig.py`.
- [ ] `.jig/process/private-words.txt` holds the words the owner lists (the spellings of private names `jig repos` doesn't carry), written only after the first step.
- [ ] `.jig/process/scripts/publish.sh` pushes the private repo's main and tag, runs `jig pair check <version>` and stops on a difference, pushes the public clone's main and tag, and creates the release with its `.plugin` file on the public repo, failing unless the release lists it.
- [ ] `AGENTS.md` says this repo is the private half and the public repo is its export, and its release line names the publisher's export between `jig release` and `publish.sh`.
- [ ] In a scratch clone of the branch with `side: private` and `pair` set, the commit hook passes and `jig pair export` on the newest tag finds nothing, builds, and writes a tree with no `.jig/` and no `AGENTS.md` but the generated one.
- [ ] (hubnode) After the merge, `.jig/process/config.json` gets `side: private` and `pair: "jig-public"`; the commit passes the hook.
- [ ] (owner) A new public repo takes the old name, so the install line in `README.md` doesn't change, and is cloned to a `jig-public` folder beside this one and added with `jig repos`. `jig pair` shows both sides matching their visibility.
- [ ] (owner) At the next release, the publisher's first export is read by the owner line by line, then `publish.sh` runs. `jig pair check <version>` exits 0.

From scrub-public-history:
- [ ] A new clone of the public repo passes `jig pair check <version>` (its tree is the scanned export, its one commit under the no-reply address), and the plugin installs and updates from it on this Mac and the PC, after each machine's marketplace is removed and added again (its history is new).
- [ ] This Mac and the PC work from fresh copies of the private repo, and no old copy can push the old history back: covered by the second step.
- [ ] (hubnode, on the owner's mark) jig's roadmap scopes hold the staged files they list, in place of the `roadmap-1-0-0-*.md` files. Other repos' names stay: `.jig/` is private now. `jig roadmap show` lists no `roadmap-1-0-0-` holder.

## Out of scope
- The pair mechanism: spec `pairs`.
- jig's 22 releases before the first export: they stay on the private repo. The public repo starts with the first export's release (the design: "Releases don't carry over").
- Copies other people hold: the design found 0 forks, and the owner's request to GitHub support to clear caches stays the owner's (scrub-public-history's Out of scope).

## Touches
- `.jig/process/export.json` (new), `.jig/process/private-words.txt` (new), `.jig/process/scripts/publish.sh`, `AGENTS.md`
- Trunk only, the hubnode's: `.jig/process/config.json` (`side`, `pair`), `.jig/project/roadmap.json` (the holds)
- By hand, the owner's: the GitHub repos' names and visibility, each clone's `origin`, the `jig-public` folder, `jig repos`, each machine's plugin marketplace
- Process (Homes): how this repo is released is `AGENTS.md`'s release line and `publish.sh`, a script

## Alternatives considered
- Keep jig public and rewrite history again whenever private text slips in — rejected because the owner ruled "make it private and publish a scrubbed copy as a new public repo" — reason is [seen]
- Set `side: private` before the classification lands — rejected because the commit hook would then refuse every commit on trunk for unclassified files — reason is [assumed]

## Decisions
- jig: make it private and publish a scrubbed copy as a new public repo (the owner's ruling from the pair design).
- Every repo stays flat in one folder; the existing folder is the private source and the generated clone is `<name>-public` (the owner's ruling).
- Interpreted, unanswered: the GitHub names. Options: (a, recommended) rename today's repo and make it private, and give the new public repo the old name, because the plugin's install line, the marketplace address and every machine's marketplace keep working with one re-add; (b) keep today's name for the private repo and name the public one `jig-public`, because no clone's `origin` would ever point at a public repo by mistake, at the cost of a new install line for every user and a README change.
- Interpreted: under (a), every clone's `origin` must move before the new public repo takes the old name, or an old clone's plain push sends private history to the public repo. The pre-push guard refuses that only where `side: private` is set and the hooks run.
- Interpreted: `check` in `export.json` is jig's quick check without `.jig/` (the validator and the syntax check). The smoke stays the private half's complete check.
- Interpreted: the private words are the owner's to list; no session writes private names into a file a public remote could receive.
- Interpreted: scrub-public-history's three open items fold in here. The pair replaces the reason the roadmap files had to wait ("names taken out first"), and the flip moves every clone anyway.

## Risks
- Under (a), an old clone pushing after the new public repo takes the old name publishes private history. The second step closes it, before the public repo exists.
- The first export publishes whatever the classification calls public: the owner's read of that first diff is the check.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
