# source-provenance: a staged file's `source:` names its real origin, and only a public copy is scrubbed

Source: the owner, 2026-12-09 (jig-?feedback-2026-12-09-source-line-hides-provenance): "Lol then now there's no point to the source line at all." And: "docs need provenance or there's no point to having a source, the sources typically match the repo anyway so there's no conflict, jig can change the source to "another repo's designer" (for example) when it actually is another repo's designer".
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-source-line-hides-provenance.md)


## Intent
Whoever stages a file names its real role and repo in `source:`, and the private repo keeps it. A name that must not be public is replaced only where a public copy is made, by the pair export, so no writer blanks a source and jig rewrites nothing at commit.

## Done when
- [ ] The stage skill, the drafter skill and `rules-staging.md` tell the writer to name the real role and repo in `source:`, and agree with the stage skill's line on designers. `rules-workflow.md` (What a push may hold) says a public copy is scrubbed by the pair export, and anything committed to a repo with no pair keeps today's rule.
- [ ] `jig staging check` warns at a hand-blanked `source:` ("another repo's …") in a repo that has a public pair: a writer should not blank it (smoke).
- [ ] The symptom is gone: a file staged from a designer or sketcher of the target shows that role in its spec's `Source:` line in the private repo.
- [ ] By hand, the owner's: `pairs`' export of a spec carrying a private repo's name in `Source:` writes the public copy with it replaced.

## Out of scope
- A person's name or a session id in `source:`: they stay out, as now.
- The export and its scrub: `pairs` (and `pair-jig`), drafted with the public/private pair work, which also takes the staged provenance note on scrub-public-history.

- A repo with no public pair: its committed text keeps today's privacy rule, unchanged.

## Touches
- `plugin/skills/stage/SKILL.md`, `plugin/skills/drafter/SKILL.md`
- `plugin/templates/jig/process/rules/rules-staging.md`, `rules-workflow.md` (What a push may hold)
- `plugin/templates/jig/jig.py` (`jig staging check`)
- `tests/smoke.sh` (`staging`)

## Alternatives considered
- Rewrite `source:` at the commit that resolves it (the report's own fix): it puts rewrite code in resolve, and under `item-ids` a staged file moves into `specs/` whole, with no mark to rewrite. [seen: item-ids' resolve]

## Decisions
- Interpreted, unanswered (the owner's): where provenance is scrubbed. (1, recommended) real sources stay in the private repo, and the pair export scrubs the public copy, with no rewrite code; (2) jig rewrites an unrelated repo's name where the line is first committed, as the report asks. Because 1 needs no rewrite code and keeps provenance whole where the owner works, and the pair export already has to scrub.
- Interpreted: this waits on `pairs` for its last Done-when line; the rest can land before it.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
