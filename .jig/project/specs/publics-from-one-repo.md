---
id: 01MAK94HG5M1W0Y5SD62249C00
target: jig
kind: spec
change: new
destination: .jig/project/specs/publics-from-one-repo.md
source: the owner / 2026-12-23
after: family-declaration.md
---
# publics-from-one-repo: one private repo publishes several products, each to its own public with that product's folder as the public's top level

Source: the owner, 2026-12-23, on what replaces a family of related public tools: "all we really need is the ability to export some of a private repo to a public one." He raised keeping related tools in one private repo that publishes each as a separate public, and on that being unspecced: "spec it"

Build after `family-declaration`

## Intent

Related products can live in one private repo, each in its own folder, and each be published as a public repo that looks like it was written on its own: the product's folder is the public's top level. A release writes only the publics whose files changed. The owner asked for the arrangement to be specced; how it works is this spec's design, each part marked below.

## Givens

- `[seen]` A private repo already exports to one or more publics, each with its own classification in `.jig/process/export.json`, keyed by the public's name: `public` and `private` globs, `allow`, and `check` (`rules-export.md`, The classification).
- `[seen]` The export "builds the public's tree from the tag: every file its `public` globs match", at the path each file has in the private repo. Nothing moves a folder to the public's top level.
- `[seen]` The export "replaces every tracked file in the public's clone with the tree, commits it as one commit" and "tags it with the release's tag" (`rules-export.md`, The export), whether or not that public's files changed.
- `[seen]` The commit hook refuses a tracked file that is in neither or in both of any public's lists, so with several publics every file is classified once per public.

## Decisions

- The owner, 2026-12-23: "spec it".
- The owner, 2026-12-23, on where products live: "software products each have their own repo, hardware products belong to a software repo". Then, 2026-12-24: "I'm relaxing the spec that a repo must have one software product... software product is a loose term here, sometimes a few things can share a repo. And regardless, any amount of publics can come from one repo."
- `Interpreted:` The config's `publics` stays the one list of a private repo's export targets, as `family-declaration.md` says. The classification file says, for each name on that list, which files go.
- `Interpreted:` A public's classification may carry `root`, a folder of the private repo. With it, only files under that folder can be public for that public, and the export writes each at its path below the folder, so `<root>/README.md` becomes the public's `README.md`. The public's `check` runs in that tree.
- `Interpreted:` With `root` set, every tracked file outside the folder is private for that public without being listed, so a repo of several products does not list every other product's files in each classification. Inside the folder the default-deny rule is unchanged.
- `Interpreted:` Two publics' `root` folders may not be the same folder or one inside the other. The commit hook refuses that, naming both.
- `Interpreted:` One release, one version. `jig release` tags the private repo once, and every public it writes takes that tag. A public whose exported tree is the same as its last export gets no commit and no tag, and the export says so. `jig export --check` passes for such a public when its clone matches the export of the newest tag that changed it.
- `Interpreted:` A product's own `README.md`, `LICENSE` and changelog are files under its folder, exported like any other. jig writes none of them.
- `Interpreted:` How the owner arranges his own tools across repos is his to decide and is not part of this spec. This spec makes the arrangement possible.

## Done when

- [ ] With a throwaway private repo holding `a/` and `b/` and two publics whose classifications set `root` to each, `jig export` writes `a/README.md` to the first public as `README.md` and nothing from `b/`, and the reverse for the second (smoke).
- [ ] A commit that adds a file under `a/` with no classification in the first public is refused; the same file needs no line in the second public's classification (smoke).
- [ ] Two classifications whose `root` folders are the same, or nested, are refused at commit, naming both (smoke).
- [ ] After a release that changed only files under `a/`, the first public has one new commit and the tag, the second has neither, and `jig export --check` passes for both (smoke).
- [ ] Each public's `check` runs in a bare copy of its own tree and a failure refuses that public's export only (smoke).
- [ ] A classification with no `root` exports as it does today (the `export` smoke section passes unchanged in what it asserts).
- [ ] `rules-export.md` states `root` and the unchanged-public rule.

## Out of scope

- A version per product. One release tags the repo; a product whose files did not change is not republished.
- Moving any existing repo's tools into one repo: hand steps under `moves-by-hand.md`, on the owner's word.
- Where the classification file lives and selection by system: the staged `unified-exports.md`, which builds after this and is to carry `root` into its own file. Its writer has been told; nothing in this batch waits on it.
- Selecting what a public gets by layer, which the owner noted and did not ask for: "these become simpler with layers I think".
- Several private repos feeding one public. Nothing needs it today, and the owner dropped the staged file that asked for it (2026-12-24): "drop several-pairs"

## Touches

- `plugin/templates/jig/jig.py` (`pairs`, the commit hook's classification check, `cmd_export`, `cmd_release`)
- `plugin/templates/jig/process/rules/rules-export.md`
- `plugin/skills/publisher/SKILL.md`
- `docs/commands.md`, `marketing/FEATURES.md`
- `tests/smoke.sh` (`export`)

## Alternatives considered

- A private repo per tool: still possible, and unchanged by this spec. This adds the other arrangement the owner raised, "perhaps those could move into one repo", and takes nothing away. Reason is [seen].
- Export each product at its path in the private repo and leave the public with a nested folder: rejected because a public whose content sits two folders down does not read as a repo of its own. Reason is [assumed].
- A version and a release per product: rejected because it makes release a per-folder command; one tag with unchanged publics skipped gives each public its own history of real changes. Reason is [assumed].

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
