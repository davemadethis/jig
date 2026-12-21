# Handoff: lighter-pinning

Commit: 112dc151795c7017f19585821479039e70c196bc
Date: 2026-12-21
Spec: .jig/project/specs/lighter-pinning.md
Id: 01MA26XHVVWMNJVXM4Q0JR44M1
Replaces: .jig/process/handoffs/lighter-pinning-2026-12-18.md
Deferred: .jig/process/deferred/lighter-pinning.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at high

## Built
<!-- what this delivers, in a few lines -->
A pararepo reads its metarepo on the metarepo's trunk: the gitignored cache holds that trunk's
entry files, with `AT` naming the commit and a `reported` mark (what `jig sync` last reported up
to). Citations, the sync buffer (settled by `meta: <name>: take B…` once the trunk merges the
proposal), proposal and pointer states, the gate and the schema-name check all resolve there.
`jig init --para` pins a release only when `contract_paths` name a file the metarepo holds that is
not an entry file, root doc or `.jig/` (a consumed artifact). A metarepo's `jig release` writes
`Works with: <para> <release>, …` under its CHANGELOG heading, read from the family's members, and
stages a pin-bump request only in a pinned pararepo whose consumed files changed in the gap from its
pin (the files and the Breaking lines). `jig sync` reports what changed on the metarepo's trunk since
it last reported, only in what this repo cites; a release or init refill keeps that mark for it.
After main brought families, homes and meta-para-shape, the code reads the family through
`links_of`/`family_record` (a pararepo's metarepo is `head`), and the rules, skills, docs and
messages say everywhere that a pararepo cites its metarepo's trunk and a claim settles on the merge.

## Done-when evidence
<!-- one line per spec item: the command run and what it printed. One more line names the
     test sections run, or says the change's touched set can't be named (a move or rename
     across the tree). -->
- Citations resolve on the metarepo's trunk, not at a pin: pin_bump "a decision merged on M's trunk after its release, cited in B, passes sync"; sync_buffer and buffer_answered settle on the trunk merge. PASS at 0b37d83b (pin_bump, sync_buffer, buffer_answered), and sync_buffer and buffer_answered again at 112dc151.
- A pin exists only when contract_paths name a metarepo artifact: pin_bump "init pins A (schemas/**), not B (api/**)", and pararepo "init --para writes kind para and its keys … (no pin: the metarepo holds no api/ file it consumes)", whose assert reads the family keys (`type: mono`, `head`, `members: null`, `pin: null`). PASS at 0b37d83b and 044cff35.
- A metarepo's `jig release` writes `Works with:`: pin_bump "M's release writes Works with: A v0.2.0, B (no release yet).", with `works_with` now reading `family_record`'s members. PASS at 0b37d83b and 044cff35.
- `jig sync` reports a change only where this repo cites it: pin_bump (no change is silent, an uncited change is silent, a cited supersede is reported), sync_buffer "a cited decision reworded on the metarepo's trunk is still reported after a release here read that trunk first", "reported once, the next sync is quiet", "a sync whose take commit is refused keeps the report's mark". PASS at 0b37d83b, and sync_buffer again at 112dc151.
- The rules say all this, and every pin rule that went is removed with its tests: rules-metarepo.md (§ What the metarepo holds read with § A pin-bump request and § Works with), rules-pararepo.md, rules-repos.md:12; the removed rules and tests are listed under Shared files changed.
- FEATURES rows say what changed: the new row and the rewritten pin rows are in the trunk checkout's marketing/FEATURES.md (the hubnode kept them). The wording after the sync is in this round's report to the hubnode.
- check.sh and the touched sections passed while building, each through `python3 .jig/jig.py queue`:
  - 0b37d83b (the sync): check rc=0. metarepo pararepo pararepo_commands sync_buffer buffer_answered pointers pin_bump family families meta_shape release glossary supersede folders data ideas_meta touches designer: 656 PASS, 1 FAIL. The failure, "folders: a fresh init's .jig/ holds exactly …", came from an ignored `plugin/templates/jig/__pycache__` left in this worktree before the run. With it deleted, folders: 22 PASS, 0 FAIL.
  - 044cff35: check rc=0, then metarepo pararepo pin_bump families: 241 PASS, 0 FAIL.
  - e1b0d49d (skill and rules text): check rc=0; no smoke, since nothing a test reads changed.
  - 112dc151: check rc=0, then sync_buffer buffer_answered release: 88 PASS, 0 FAIL.
  - Not rerun at 112dc151: metarepo, pararepo, pararepo_commands, pointers, pin_bump, family, families, meta_shape, glossary, supersede, folders, data, ideas_meta, touches, designer. What changed after their last run is message text, docstrings and help no test reads.
  - Before the sync: 57be4369 (sync_buffer buffer_answered pararepo pararepo_commands designer, 231 PASS), 7e7a82e0 (503 PASS), f34f878d (447 PASS), and the build's wider runs. The full suite is the gate's.

## Review
<!-- findings from the adversarial review, and what you did about each. One line per round:
     `Round N, <review> <range>: B blocking … taken: N should-fix, M optional; deferred: K`.
     Every finding not taken is a row of the Deferred file above, with its round, rank, where
     and reason [seen/assumed]; with none, delete that file and write `Deferred: none`. -->
Round 1, review-work main..e32fffad: 2 blocking (B1 family report paragraph restored; B2 sync's report survives release/init refills through AT's reported mark) taken: 2 should-fix (S3 stale pin wording swept, plus the schema check and five newly shared files; S4 the withdrawn-but-merged notice), 0 optional; deferred: 2 (O5, O6)
Round 2, review-change e32fffad..7e7a82e0: 0 blocking taken: 1 should-fix (S1 the designer re-pin line), 1 optional (O2 the report mark moves only after printing); deferred: 0
Round 3, review-change 7e7a82e0..57be4369: 0 blocking taken: 0 should-fix, 0 optional; deferred: 1 (the designer "the proposal" antecedent)
Round 4, review-change 57be4369..0b37d83b (the hand-resolved sync): 1 blocking (B1 rules-repos.md:12 said a pararepo cites "its metarepo at a released tag"; fixed, and the sweep also fixed jig.py's P3 "pararepos cite it at a tag") taken: 1 should-fix (S1 the pin-bump opening names an artifact, not entry files, and parses), 1 optional (O1 "the pararepo that will lead its contract", in the three places); deferred: 0
Round 5, review-change 0b37d83b..044cff35: 0 blocking taken: 0 should-fix, 1 optional (the pin-bump bracket names all three exclusions: entry files, root docs, `.jig/`), plus the hubnode's find: release/SKILL.md said claims settle "once the metarepo releases it"; deferred: 0
Round 6, e1b0d49d: not reviewed on its own. The sweep after it found the same stale idea in jig.py:11511; on the hubnode's word it was fixed with every message and docstring this job made stale (jig.py 11511, 15297, 12895, 15319, 29437, 14264; rules-pararepo.md:161 and docs/metarepos.md:66: a withdrawn proposal is one the metarepo will never merge), and round 7 reviewed both commits.
Round 7, review-change 044cff35..112dc151: 0 blocking taken: 0 should-fix, 0 optional; deferred: 2 (sync_answered's "won't release it", the hubnode skill's "unreleased buffer proposals"), on the owner's word, 2026-12-21: "Defer, hand off"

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
- [x] docs/commands.md — no change because its init, propose, sync and staging lines name no pin, cache, release reading or settle   (7 files)
- [x] docs/data.md — updated: the schema name is checked against the metarepo's on its trunk   (1 file)
- [x] docs/hooks.md — no change because its hook lines name no pin, cache or release reading   (1 file)
- [x] docs/jobs.md — no change because R5's exception (a pararepo's branch may move its pin) still holds for a pinned pararepo   (1 file)
- [x] docs/metarepos.md — updated: trunk reading, the consumed-artifact pin to move to the pararepo that will lead its contract, Works with, the gate and buffer on the metarepo's trunk, a withdrawn proposal is one never merged   (4 files)
- [x] docs/records.md — no change because its roadmap, labels and records lines describe no pin, cache or settle   (8 files)
- [x] docs/workflows.md — no change because its family line points at `jig family`, unchanged   (2 files)

## Shared files changed
<!-- each shared/common file, and why this job had to touch it -->
- plugin/templates/jig/jig.py: the trunk read, refill_cache/fill_cache/cache_reported/mark_reported, consumed, init's pin, sync_meta, artifact_changes/newer_release/stage_pin_bumps, works_with, the gate, buffer settling, withdraw, the schema check, and wording.
- tests/smoke.sh: tests follow the trunk reading; pin rules that went are removed with their tests (list below).
- plugin/templates/jig/process/rules/rules-metarepo.md, rules-pararepo.md: the rule text.
- Added to shares by the hubnode for the pin and settle sentences: docs/metarepos.md; rules-release.md, rules-decisions.md, rules-staging.md; plugin/skills/hubnode/SKILL.md, plugin/skills/update/SKILL.md; rules-roadmap.md, plugin/skills/redocument/SKILL.md, plugin/skills/stage/SKILL.md, docs/data.md, docs/glossary.md; plugin/skills/designer/SKILL.md; rules-repos.md; plugin/skills/release/SKILL.md.
- marketing/FEATURES.md (trunk checkout, gitignored): rows as in Done-when evidence.

The sync with main at c6a24133 (families, homes, meta-para-shape), merge 0b37d83b, resolved by hand:
- jig.py (18 hunks):
  - FAMILY_KEYS: took trunk's block (pin and contract_paths only, with LINK_KEYS, TYPE_KINDS and OLD_FAMILY_KEYS). The pin's comment and shape text say "the release whose artifact it consumes".
  - para_of's docstring: trunk's reader, with this job's wording.
  - Kept this job's trunk-read text, under para['metarepo'], in: the buffer claims' P2 lines, meta_cache, peer_logs' log line, para_header, init --para's reach and no-release dies and its warning, sync's names, and the data.schema line.
  - peer_logs: took trunk's family_record member loop.
  - init --para: saves trunk's mono keys (type, head, members: null), with `pin: para["pin"] or None`.
  - meta_citations: kept this job's signature and docstring.
  - stage_pin_bumps: dropped trunk's `broken()` helper, which this job removed, and took trunk's `family_record(root)` / `rec.members` loop head.
- docs/metarepos.md: trunk's new lead sentence, with "cites it as its trunk has it"; trunk's `init --visibility` line, with the artifact pin.
- hubnode SKILL: trunk's `members`, with "brings this repo up to the files it lists". redocument SKILL: trunk's `.jig/product/systems.json`, with "the metarepo's trunk merges it".
- rules-metarepo.md:
  - Opening: trunk's "rules … with no artifact", with the trunk-read sentence.
  - Key table: trunk's one pin row, with this job's text.
  - Works with and pin-bump paragraphs: this job's, with `members` and `head`.
- rules-pararepo.md: trunk's paragraph on what belongs to this product alone, then this job's roadmap sentence. The gates line names `head`, `contract_paths` and, when it consumes an artifact, `pin`.
- tests/smoke.sh (22 hunks): this job's tests, with trunk's `--visibility private`, `members` and type/head keys. Trunk's deletion of the 0.17.1 folders-pointers block was kept.

Beyond the conflicts:
- `works_with(meta)` read the old `paras` key. It is now `works_with(root)`, reading `family_record`'s members and their checkouts.
- 17 clean-merged reads of para['meta'] were renamed to para['metarepo']. The old para.json conversion line is left as it is.
- Two new pin_bump `init --para M` lines got `--visibility private`.
- The pin sentences were made to agree with meta-para-shape's § What the metarepo holds: a metarepo file a pararepo consumes is one to move to the pararepo that will lead its contract, pinned until it moves (rules-pararepo.md, rules-metarepo.md, docs/metarepos.md).

Stale wording swept after the sync (rounds 4 to 6):
- A pararepo cites its metarepo's trunk: rules-repos.md:12, and jig.py's P3 "pararepos cite it, never copy it".
- A claim settles on the merge:
  - release/SKILL.md:85-86; jig.py:11511 (the release print) and jig.py:15297 (the propose print): "once {metarepo}'s trunk merges it".
  - A withdrawn proposal is "one the metarepo will never merge": the WITHDRAWN comment, withdraw_proposal's docstring, the `--withdraw` help, rules-pararepo.md:161 and docs/metarepos.md:66.
  - proposal_in's docstring: "in TAG, a release or the metarepo's trunk".
- Left as they are, since each is about a release: jig.py:8739 and the withdrawn "released by vX" lines (the `--answered --in <release>` path, O6), jig.py:12881 (this repo's own release proposes the claims), and the changelog's "frozen once released" comments.

Rule lines removed (rules-metarepo.md, A pin-bump request): the request selected by a broken citation or a removed or superseded id; the citations to rewrite with each new home; moved items listed as moved with `n moved` counts; "a job there rewrites the uses the request lists". (rules-pararepo.md): reading the metarepo at the pin; the stale-pin and pin-bump-to-settle-the-buffer sentences; the gate waiting for the pinned release to hold a proposal; `--answered` limited to a release at or below the pin.

Tests removed with those rules (smoke.sh), the rest rewritten to the trunk reading:
- pin_bump: the request for a broken citation and its rewrite lines; the token-named request outside the family; B's superseded-id rewrite; no pararepo moved its pin, and C got nothing; rig lists the request; resolve refuses while trunk pins v0.1.0; a waiting spec takes it; merging the job builds it; `rig --close` resolves it; a request the pin holds resolves; an answered or below-pin request overwritten by a breaking release; a release breaking a citation opens a request; an open request with nothing broken is left as is; the D- superseded-path selection; the three "renumbered" request rewrites.
- moves: the release staging L's pin bump with every move; the "on the new pin" citation of superseded 0001.
- folders: "a citation that already dangled at the 0.17 tag isn't in the request" (trunk's sync deleted that block anyway).
- gate: "released after the pin, it is refused, saying to bump the pin"; init "a metarepo clone without the pinned tag".
- buffer/answered: the pin-bumped-by-hand settle; "a release after a newer metarepo release, pin not bumped, warns"; every "above the pin" refusal; "a proposal a release above the pin holds is refused, saying to bump the pin".
- touches: "a cache at another pin is a line to answer, naming both pins" (now: no cache, here or in the main checkout).
- Hand pin bumps made only to see a change: supersede, glossary, move, pararepo_commands.

## Test by hand
<!-- what a person should click or watch -->
In a metarepo M (`jig init --visibility private --meta --name M`) with a pararepo P (`jig init
--visibility private --para M --contract 'api/**'`): config.json has `type: mono`, `head: M`,
`pin: null`, and AGENTS.md says "read on its trunk". Merge a reworded decision P cites on M's trunk
(no release): `jig sync` in P names it under "Changed on M's trunk since the last sync"; a second
sync is quiet. `jig release` in M: CHANGELOG.md's new section opens with `Works with: P …` (P from
M's `members`), and P gets no staging file. With `--contract 'schemas/**'` and a schemas/ file in M,
init pins M's latest release, and a release changing that file stages pin-bump-M.md listing it.
In P, `jig propose --buffer` prints that `jig sync` deletes the claims once M's trunk merges it.

## Left
<!-- what remains on this job -->
Nothing on this spec. Deferred (.jig/process/deferred/lighter-pinning.md): O5, O6, the designer
antecedent, and round 7's two, on the owner's word: sync_answered's "won't release it" and the hubnode
skill's "unreleased buffer proposals". A possible follow-up, not this job's: the change report pairs
a deleted idea with a new one as a rename.
