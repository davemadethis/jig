---
id: 01MA26XHVVWMNJVXM4Q0JR44M1
kind: spec
target: this
change: new
destination: .jig/project/specs/lighter-pinning.md
source: the owner, a family's coordinator session, 2026-12-03 (staged as lighter-pinning.md)
---
# lighter-pinning: a pararepo pins its metarepo only for an artifact it consumes, and syncs only when something it cites changes

Source: the owner, a family's coordinator session, 2026-12-03 (staged as lighter-pinning.md)

Source: the owner, 2026-12-03, in a family's coordinator session: "I think we should also move away from requiring metas and paras to pin and require updates so much. We can probably use that more sparingly." On the coordinator's third recommendation: "3. agreed". What the owner agreed to:
- "A para pins the meta only for an artifact it consumes, not for decisions and docs."
- "Replace "must update to the new tag" with a works-together statement the meta publishes."
- "A sync is required only when something the para actually cites changes."

## Intent
A pararepo reads its metarepo's decisions and docs at the metarepo's trunk, as it already reads the roadmap. A pin exists only for an artifact the pararepo consumes from the metarepo, and a release says which pararepo versions work with it, so no pararepo is made to move to every tag.

## Done when
- [ ] A pararepo's citation of a metarepo decision or page resolves against the metarepo's trunk (the cache `jig sync` keeps), not the pinned release (smoke: a pararepo citing a decision added after its pin passes).
- [ ] `pin` in a pararepo's config is needed only when its `contract_paths` name an artifact the metarepo holds (code, a schema, a fixture, test vectors). With none, `jig init --para` writes no pin, and no rule asks for one (smoke).
- [ ] A metarepo's `jig release` writes a `Works with:` line under the release in its `CHANGELOG.md`, naming each pararepo and the release of it the metarepo checked against (smoke).
- [ ] `jig sync` in a pararepo reports a change only when something the pararepo cites changed, and requires nothing otherwise (smoke).
- [ ] `rules-pararepo.md` and `rules-metarepo.md` say the above, and every pin rule that no longer applies is removed with its tests; the handoff note gives the lines removed.
- [ ] `marketing/FEATURES.md`'s pin rows say what changed and why.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `para` and `meta` smoke sections pass while building.

## Out of scope
- A pin between sibling pararepos: `meta-para-shape` has the others cite a contract's leading repo, not pin it.
- Anything a metarepo pins of its pararepos: nothing does today.

## Touches
- `plugin/templates/jig/process/rules/rules-pararepo.md`, `rules-metarepo.md` (its pin rules)
- `plugin/templates/jig/jig.py` (the pararepo's citation check, `cmd_sync`, `jig init --para`, `cmd_release` in a metarepo)
- `tests/smoke.sh` (`para`, `meta`), `docs/metarepos.md`, `marketing/FEATURES.md`

## Alternatives considered
- Keep every pin and only add the works-together statement: rejected, since the pin on docs and decisions is what made a pararepo cite a decision "on trunk" to get round it. [seen: the request's evidence]

## Decisions
- Answered: how much of the pin goes. (1, recommended) decisions and docs are read at trunk, and a pin stays only for a consumed artifact, so a metarepo holding none (the shape `meta-para-shape` gives it) has no pins; (2) pins stay on everything, and only the required move to each tag is replaced by the works-together line. Because 1 removes the most pin code and is what "not for decisions and docs" says. The owner, 2026-12-17, taking (1): "pinning: decisions and docs read at trunk, a pin only for a consumed artifact".
- Interpreted: the works-together statement is one `Works with:` line per release in the metarepo's `CHANGELOG.md`, a file every release already writes.
- Interpreted: a consumed artifact is a file on the metarepo's trunk that the pararepo's `contract_paths` match, apart from its entry files, root docs and `.jig/`; `init --para` pins the latest release only when one exists. Rejected: a second list of artifact paths, since `contract_paths` already names what the pararepo builds against.
- Interpreted: a pin-bump request stays, staged only in a pararepo that pins a release, and only when a newer release changes a file it consumes, listing those files and the Breaking lines. Rejected: dropping pin-bump requests, which leaves a pinned artifact's change unannounced.
- Interpreted: the buffer settles when the metarepo's trunk merges a proposal (`meta: <name>: take B1`, no config change), and the gate waits for that merge, not a release. Rejected: settling at a release with a pin move, since docs and decisions no longer pin.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
