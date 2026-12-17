---
id: 01MA26XHVMQZ9CSRXCTAJH7CEB
kind: spec
target: this
change: new
destination: .jig/project/specs/coordinator-subnode.md
source: the owner, a family's coordinator session, 2026-12-03 (staged as coordinator-subnode.md)
---
# coordinator-subnode: the coordinator is a jig skill, loaded in a fresh subnode the metarepo's hubnode starts

Source: the owner, a family's coordinator session, 2026-12-03 (staged as coordinator-subnode.md)

Source: the owner, 2026-12-03, in a family's coordinator session, on the coordinator's second recommendation: "agree on the coordinator skill moving into jig, let's not make it one session that's persistent but rather spin up a subnode with fresh context when the coordinator is needed and load the skill there. Keep what worked, update what's missing." On the relay rule: "relay/send may get an update later". Reported from a fork of that session: "It seems excessive to me for only three repos to need two more to work together (a meta and a coordinator)", and "Agreed with settlements living in its own session in meta."

## Intent
When a change crosses a family's repos, the metarepo's hubnode starts a subnode with fresh context that loads `/jig:coordinate`. Everything it needs is in files, and its settlement is committed in the metarepo, so no family needs a separate coordinator repo or plugin.

## Done when
- [ ] `plugin/skills/coordinate/SKILL.md` exists and keeps what worked: positions collected blind; parts that trade against each other settled as one package, argued once; an objection changes a point only with a new fact or a shown harm to the product; facts snapshotted from each trunk first; one reply each, two rounds at most; each point tagged by what it rests on (the owner's words, agreement, or the coordinator's call), only the last argued; product, then project, then process; the owner's words quoted and dated.
- [ ] It adds what was missing: before any cross-repo update lands, each hubnode rehearses it in a throwaway copy with hooks on; before anything lands, each hubnode puts one decision card of everything it still needs from the owner (`/jig:decision-cards`) and reports the answers; a point resting on a question the owner holds is placed and left until the owner answers.
- [ ] The hubnode skill, in a metarepo, says when to start it: a change whose Touches cross two or more of its repos. It starts it as a subnode in a detached worktree of the metarepo's trunk, naming the change and the hubnodes to message (`jig repos`).
- [ ] Positions reach the coordinator, and its questions reach each hubnode, by `jig send`, never by editing another repo. Its settlement is a staged `decisions` item in the metarepo (`.jig/project/staging/`), which the metarepo's hubnode resolves into decision records on the owner's word; each point's rulings cite the positions.
- [ ] `marketing/FEATURES.md` has a row for the coordinator, before the skill.

## Out of scope
- A relay rule for rulings the owner gives in another repo's session: the owner, "relay/send may get an update later".
- A persistent coordinator session or repo: the owner ruled it out.
- What a metarepo holds: `meta-para-shape`.

## Touches
- `plugin/skills/coordinate/SKILL.md` (new), `plugin/skills/hubnode/SKILL.md` (when to start it)
- `docs/metarepos.md`, `marketing/FEATURES.md`

## Alternatives considered
- A settlements folder of its own in the metarepo: rejected for the metarepo's staging and decision records, which already carry a ruling and its owner's word (reuse what exists). [assumed]
- Keep the separate `coordinate` plugin: rejected by the owner, "moving into jig". [seen]

## Decisions
- Interpreted: the metarepo's hubnode starts the subnode; the owner said only "when the coordinator is needed".
- Interpreted: "settlements kept in a committed folder there" is met by a staged `decisions` item resolved into records, so a settlement needs no new folder or ledger.
- Interpreted: the coordinator is a subnode with no job and no role of the five: it runs in a detached worktree and commits nothing, as a drafter from files does.
- Interpreted: the separate `coordinate` plugin is retired once this lands; that is the owner's to do outside jig.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
