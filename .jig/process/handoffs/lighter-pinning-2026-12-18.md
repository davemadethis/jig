# Handoff: lighter-pinning

Commit: 57be43690b6bbbf86e797ba46dee028d527967eb
Date: 2026-12-18
Spec: .jig/project/specs/lighter-pinning.md
Id: 01MA26XHVVWMNJVXM4Q0JR44M1
Deferred: .jig/process/deferred/lighter-pinning.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
<!-- what this delivers, in a few lines -->
A pararepo reads its metarepo on the metarepo's trunk: the gitignored cache holds that trunk's
entry files, with `AT` naming the commit (and a `reported` mark: what `jig sync` last reported up
to). Citations, the sync buffer (settled by `meta: <name>: take B…` once the trunk merges the
proposal), proposal/pointer states, the gate and the schema-name check all resolve there.
`jig init --para` pins a release only when `contract_paths` name a file the metarepo holds (a
consumed artifact). A metarepo's `jig release` writes `Works with: <para> <release>, …` under its
CHANGELOG heading, and stages a pin-bump request only in a pinned pararepo whose consumed files the
gap from its pin changed (the files and Breaking lines). `jig sync` reports what changed on the
metarepo's trunk since it last reported, only in what this repo cites; a release or init refill
keeps that mark for it. Rules, skills and docs say so.

## Done-when evidence
<!-- one line per spec item: the command run and what it printed. One more line names the
     test sections run, or says the change's touched set can't be named (a move or rename
     across the tree). -->
- Citation of a decision added after the pin passes: pin_bump "a decision merged on M's trunk after its release, cited in B, passes sync" — PASS (`jig queue -- bash tests/smoke.sh pin_bump`).
- No pin without a consumed artifact: pin_bump "init pins A (schemas/**), not B (api/**)" and pararepo "init --para writes … (no pin: …)" — PASS; rules-pararepo.md § Reading and pinning, rules-metarepo.md § A pin-bump request.
- `Works with:` line: pin_bump "M's release writes Works with: A v0.2.0, B (no release yet)." — PASS.
- Sync reports only cited changes: pin_bump (no change silent, uncited change silent, cited supersede reported), sync_buffer "a cited decision reworded on the metarepo's trunk is still reported after a release here read that trunk first", "reported once, the next sync is quiet", "a sync whose take commit is refused keeps the report's mark" — PASS.
- Rules say the above; removed pin rules with their tests: see Shared files changed and the removed-tests list below.
- FEATURES rows: the new row "`Works with:` line and the consumed-artifact pin (spec `lighter-pinning`)" and the pin wording in the release, init --para/sync/propose, metarepo citations, gate, sync buffer and propose --buffer rows, in the trunk checkout's marketing/FEATURES.md (the hubnode kept them).
- check: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` rc=0 at 57be4369.
- Sections run (through the queue), last at 57be4369: sync_buffer buffer_answered pararepo pararepo_commands designer — 231 PASS, 0 FAIL; at 7e7a82e0: data staging roadmap pararepo sync_buffer buffer_answered pin_bump — 503 PASS; at f34f878d: + pin_bump pointers touches metarepo — 447 PASS; earlier on the build: metarepo pararepo pararepo_commands sync_buffer buffer_answered pointers pin_bump moves move movein release touches removals kinds family ideas_meta repos update entry_globs decisions findings supersede folders roadmap glossary touches_terms phase_types ideas_labels rig update_roles meta_docs family_report staging, every failure fixed and rerun. The full suite is the gate's.

## Review
<!-- findings from the adversarial review, and what you did about each. One line per round:
     `Round N, <review> <range>: B blocking … taken: N should-fix, M optional; deferred: K`.
     Every finding not taken is a row of the Deferred file above, with its round, rank, where
     and reason [seen/assumed]; with none, delete that file and write `Deferred: none`. -->
Round 1, review-work main..e32fffad: 2 blocking (B1 family report paragraph restored; B2 sync's report survives release/init refills via AT's reported mark) taken: 2 should-fix (S3 stale pin wording swept, plus the schema check and five newly shared files; S4 withdrawn-but-merged notice), 0 optional; deferred: 2 (O5, O6)
Round 2, review-change e32fffad..7e7a82e0: 0 blocking taken: 1 should-fix (S1 designer re-pin line), 1 optional (O2 report mark moved only after printing); deferred: 0
Round 3, review-change 7e7a82e0..57be4369: 0 blocking taken: 0 should-fix, 0 optional; deferred: 1 (designer "the proposal" antecedent)

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — no change because its init, propose, family and staging lines say nothing of pins or the cache   (6 files)
- [x] docs/data.md — updated: the schema name is checked against the metarepo's on its trunk   (1 file)
- [x] docs/hooks.md — no change because its hook lines name no pin, cache or release reading   (1 file)
- [x] docs/jobs.md — no change because R5's exception (a pararepo's branch may move its pin) still holds for a pinned pararepo   (1 file)
- [x] docs/metarepos.md — updated: trunk reading, the consumed-artifact pin, Works with, the gate and buffer on the metarepo's trunk   (4 files)
- [x] docs/records.md — no change because its roadmap and labels lines don't describe pins or the cache   (7 files)
- [x] docs/workflows.md — no change because its family line points at `jig family`, unchanged   (2 files)

## Shared files changed
<!-- each shared/common file, and why this job had to touch it -->
- plugin/templates/jig/jig.py: the trunk read, refill_cache/fill_cache/cache_reported/mark_reported, consumed, init's pin, sync_meta, artifact_changes/newer_release/stage_pin_bumps, works_with, the gate, buffer settling, withdraw, schema check, wording.
- tests/smoke.sh: tests follow the trunk reading; pin rules that went are removed with their tests (list below).
- plugin/templates/jig/process/rules/rules-metarepo.md, rules-pararepo.md: the rule text.
- Added to shares by the hubnode for the pin sentences: docs/metarepos.md; rules-release.md, rules-decisions.md, rules-staging.md; plugin/skills/hubnode/SKILL.md, plugin/skills/update/SKILL.md; then rules-roadmap.md, plugin/skills/redocument/SKILL.md, plugin/skills/stage/SKILL.md, docs/data.md, docs/glossary.md; then plugin/skills/designer/SKILL.md.
- marketing/FEATURES.md (trunk checkout, gitignored): rows as in Done-when evidence.

Rule lines removed (rules-metarepo.md, A pin-bump request): the request selected by a broken citation or a removed/superseded id; the citations to rewrite with each new home; moved items listed as moved with `n moved` counts; "a job there rewrites the uses the request lists". (rules-pararepo.md): reading the metarepo at the pin; the stale-pin and pin-bump-to-settle-the-buffer sentences; the gate waiting for the pinned release to hold a proposal; `--answered` limited to a release at or below the pin.

Tests removed with those rules (smoke.sh), the rest rewritten to the trunk reading:
- pin_bump: request for a broken citation and its rewrite lines; the token-named request outside the family; B's superseded-id rewrite; no pararepo moved its pin / C got nothing; rig lists the request; resolve refuses while trunk pins v0.1.0; a waiting spec takes it; merging the job builds it; `rig --close` resolves it; a request the pin holds resolves; an answered or below-pin request overwritten by a breaking release; a release breaking a citation opens a request; an open request with nothing broken left as is; the D- superseded-path selection; the three "renumbered" request rewrites.
- moves: the release staging L's pin bump with every move; "on the new pin" citation of superseded 0001.
- folders: "a citation that already dangled at the 0.17 tag isn't in the request".
- gate: "released after the pin, it is refused, saying to bump the pin"; init "a metarepo clone without the pinned tag".
- buffer/answered: the pin-bumped-by-hand settle; "a release after a newer metarepo release, pin not bumped, warns"; every "above the pin" refusal; "a proposal a release above the pin holds is refused, saying to bump the pin".
- touches: "a cache at another pin is a line to answer, naming both pins" (now: no cache, here or in the main checkout).
- Hand pin bumps made only to see a change: supersede, glossary, move, pararepo_commands.

## Test by hand
<!-- what a person should click or watch -->
In a metarepo M with a pararepo P (`jig init --para M --contract 'api/**'`): config.json's pin is null and
AGENTS.md says "read on its trunk". Merge a reworded decision P cites on M's trunk (no release): `jig sync`
in P names it under "Changed on M's trunk since the last sync"; a second sync is quiet. `jig release` in M:
CHANGELOG.md's new section opens with `Works with: P …`, and P gets no staging file. With `--contract
'schemas/**'` and a schemas/ file in M, init pins M's latest release, and a release changing that file
stages pin-bump-M.md listing it.

## Left
<!-- what remains on this job -->
Nothing on this spec. Deferred: O5, O6 and the designer antecedent (.jig/process/deferred/lighter-pinning.md). The gate waits for families and meta-para-shape to merge. A possible follow-up, not this job's: the change report pairs a deleted idea with a new one as a rename.
