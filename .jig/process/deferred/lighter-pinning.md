# Deferred: lighter-pinning

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O5: `Works with:` lists each pararepo's latest local tag; nothing checks those versions work together | plugin/templates/jig/jig.py works_with; rules-metarepo.md § Works with | The rule says "as its checkout here has it", and a check is out of the spec's scope (FEATURES row: what it is not) [seen] |
| 1 | optional | O6: `jig sync --answered --in <release>` is still the one release-gated path | plugin/templates/jig/jig.py sync_answered; rules-pararepo.md § The sync buffer | The spec keeps it: an answer outside a proposal names the release that carries it [seen] |
| 3 | optional | "the proposal" has no antecedent in its sentence (e.g. "the proposal that carries it") | plugin/skills/designer/SKILL.md:160 | Wording polish, deferred by the hubnode [seen] |
