# Deferred: bug-wrapped-invariants

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | 3: a top-level `- …` inside a fence in a page's Invariants is now skipped, where before it was flagged | `plugin/templates/jig/jig.py` section_items | The reviewer's note only: it matches page_sections and a renderer, and the hubnode ruled no action [seen] |
| 2 | optional | 1: `wraps` reads a continuation line opening `2.`-`9.` or a bare marker as a nested item, so a wrapped holder after it gives a false "held only by prose"; the fix is `1[.)]` and text required after the marker | `plugin/templates/jig/jig.py` wraps | Rare in practice: a wrapped line rarely opens with a number and a dot, and the result is a false flag, not a missed one; the hubnode put it here [assumed] |
