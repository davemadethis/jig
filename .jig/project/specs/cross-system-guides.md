# cross-system-guides: a walkthrough across systems has a home, and is checked against the pages it draws on

Source: the owner, jig hubnode session, 2026-11-30 (staged as cross-system-guides.md)

Source: the owner, 2026-11-30, in a repo on jig (jig-?feedback-2026-11-30-cross-page-docs): "I agree restating there could drift... let's just revert and take it out of core. File a /jig:feedback that there's no safe place to store meta-documentation that covers multiple docs and could drift".
Source: a repo on jig / 2026-11-30 (staged as feedback-2026-11-30-cross-page-docs.md)
Source: the owner, 2026-11-30, in jig's hubnode session, on whether it should fold into `systems-map`: "agreed on both, a new spec and a fold in." Then: "Settled, finalize all specs."
Source: the owner, 2026-12-09, in a repo on jig (jig-?feedback-2026-12-09-promises-home), on that repo's always-read page: "I think part of the issue for me is "core" doesn't mean much anymore", and "I dont think a lone doc called core is a very jig way of holding them".
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-promises-home.md)
Scope: 1.0.0/build-any-order

## Intent
An explanation that spans several systems, like a walkthrough or a diagram of a flow, is a guide. It lives above the systems it draws on. It states ideas and order, never the figures its source pages hold, and the fold-in asks about it whenever a section it draws on changes.

## Done when
- [ ] A guide is `docs/guides/<name>.md`, from `templates/guide.md`. Its header line `Draws on:` lists the page § sections it explains. `systems.json` lists guides apart from systems: a guide covers no code, and `rules-systems.md` says where they live (smoke).
- [ ] When a change's systems include a section a guide draws on, the handoff's fold-in gains a line for that guide ("still true?"), and the gate refuses it unanswered, as it does a page's line (smoke).
- [ ] The hook refuses a guide that states a figure, a constant's name or a quoted limit that one of its sources holds, naming the source. A guide's anchors are checked like any link (smoke).
- [ ] A guide may hold a diagram as source, SVG or Mermaid, in the repo, under the same `Draws on:` check.
- [ ] Guides are never always-loaded, and `jig reading-list` lists one only when a job touches a section it draws on.

- [ ] `marketing/FEATURES.md` has a row for guides, before the code. `docs/` describes them.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched test files pass while building.

## Out of scope
- Writing any repo's guides: each repo's own work does that.
- Generating diagrams from code.
- What an always-read page may hold: a repo's principles and hard rules get their home in `promises`.

## Touches
- `plugin/templates/jig/jig.py`, through its modules: the systems map's reader, the fold-in, the hook's page checks, `reading-list`, survey
- `plugin/templates/jig/process/rules/rules-systems.md`, `rules-docs.md`
- `plugin/templates/jig/process/templates/guide.md` (new)
- `tests/` (the modules' test files)
- `docs/`, `marketing/FEATURES.md`

## Alternatives considered
- A walkthrough on the always-read page: rejected by the owner in that repo. It restates other pages' claims, and drifts. [seen: the report]
- A list of links with no explanation: rejected, because what the owner found useful was the written walk and the diagram. [seen: the report]

## Decisions
- Interpreted: the home is `docs/guides/`, as the report proposes. `docs/flows/` would also fit.
- Builds after `systems-map`, which defines the systems a guide spans.
- Interpreted: the line saying what the always-read page may hold (principles, hard rules, stack, layout) is dropped. The owner's words on 2026-12-09, above, reject a lone core page as the home for principles and hard rules, which `promises` gives a home of their own; guides, `Draws on:` and the fold-in stand.


## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
