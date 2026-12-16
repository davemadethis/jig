# random-ids: an item's id is a ULID given at birth, naming no repo

Source: the owner, 2026-12-15, in a jig review session, on item ids: "id's should not name a repo. Source already says where they came from and their .jig folder already says where they landed. the id doesn't need a repo name at all, so hashing them there is ALSO pointless." On what replaces them: "I like numbering for things like decisions, but an ID ought to have been random from the start, and does not require coordination so it can be named right away. A hash of it's contents or a ULID". Asked "Have the hubnode stage the random-id spec, using ULIDs?": "Yes, ULIDs".
Source: the owner, jig review session, 2026-12-15 (staged as random-ids.md)
Scope: 1.0.0/release-0-21-1

## Intent
A staged file or spec gets its id when it is written: a ULID, made by jig with no coordination and no repo in it. Trunk numbering of items, the `<name>-?<slug>` placeholder and the rewriting that followed it are deleted. Decision records, ideas and workarounds keep their numbers.

## Done when
- [ ] `new_item_id()` in `jig.py` returns a ULID: 26 characters of Crockford base32, the first 10 the time in milliseconds (48 bits), the last 16 random (80 bits, `secrets`). `ITEM_ID` is one pattern, a ULID or (read only, until `trim` drops old forms) the old `<name>-<five or more digits>`; every reader below uses it. No code writes the old form (smoke `items`: two ids made in a row differ, both match, and neither holds the repo's name).
- [ ] Every jig writer of an item writes `id: <new_item_id()>` where it wrote `placeholder_id(...)`: `stage_pin_bumps` (pin bump), `stage_label` (label term), `undefined_sweep` (`jig update --sweep`), `held_doc`, `move_step1` (`jig move`), and the specs `buffer_proposal` (`jig propose --buffer`) and `record_roadmap_row` (`jig roadmap --edit`) write (smoke `pin_bump`, `labels`, `sweep`, `move`, `roadmap_edit`, `sync_buffer`: each written item carries a ULID before any commit).
- [ ] `jig item id <file>…` gives each named item that has no id a ULID, in any checkout, on any branch, and prints `<file>: <id>`; an item that has one is left as it is and printed. It never renumbers (smoke `items`).
- [ ] The hook, on any branch, refuses a tracked item with no id or an id `ITEM_ID` doesn't match (naming `jig item id`), a new item whose id is the old form, two items with one id, and an id that changes, except from the old form to a ULID (the hand step below) (smoke `items`: each refusal, and an old → ULID change passing).
- [ ] `jig merge` numbers no item and rewrites no item citation; its message lists only the records, ideas and workarounds it numbered (smoke `items`, `close`).
- [ ] "This repo's item" is one known here (its index, its ends, its carried and forwarded items), never a prefix: the hook's `holds_rules`, `family_states`, `hold_word`'s refusal of an unknown id, and `jig item show`, which names the family repo whose trunk has the item, or says it is found nowhere reachable. In a repo with no family, a held id not known here is refused as before (smoke `holds`, `holders`, `family`, `family_items`).
- [ ] A stubnode's spec is held by its ULID like any spec: the placeholder hold and its rules are gone (smoke `stubnode`).
- [ ] `jig item split` and `jig item join` give a ULID to each new item that has none, and keep one a new item already carries (smoke `items`).
- [ ] The commit subjects that end or forward an item (`resolve`, `drop`, `split`, `join`, `forward`, `done elsewhere`) and a note's `Id:` line are read with `ITEM_ID`, so an old-form id ended before the change still ends (smoke `close`, `inbox`, `family_items`: an old-form item's end read from history).
- [ ] Existing ids, by hand: `jig update`'s dry run (`items_by_hand`, under Repo files to review) lists each item on trunk whose id is the old form or a placeholder, with every tracked file naming the id, and the hand step: delete the item's `id:` line, run `jig item id <file>`, put the new id in place of the old in each file listed (roadmap holds, waits and No phase entries, `after:`, `split-from:`, `joined-from:`, a spec's `Source:` line naming a staged item), all in one trunk commit. An id whose item has ended (a closed note's `Id:`, a commit subject, an `ended` record) keeps its old form: history names it. `jig update --apply` converts nothing (smoke `update`: an old-form repo is listed, the hand step run, and the list comes back empty).
- [ ] In a metarepo, until `trim` drops the old form, the hook lets another repo's old-form id leave the roadmap without a recorded end when the same commit holds that repo's new ULID in its place, so the metarepo's commit of a pararepo's conversion passes (smoke `family_items`).
- [ ] Deleted, with their smoke helpers (`pid`): `item_prefix` and `_ITEM_PREFIX`, `item_number_re`, `ITEM_WIDTH`, `placeholder_id`, `is_numbered` (replaced by a match on `ITEM_ID`), `highest_item_number`, `give_item_ids`, `numbered_here` and its calls, `rewrite_item_citations`, `number_items_in_merge` and its call in `number_placeholders`, `HELD_PLACEHOLDER` and every branch on it, and `item_id_of`'s placeholder fallback (an item with no id has none). `send_ends` takes the repo's name from `own_name`. `grep -nE "placeholder_id|item_prefix|HELD_PLACEHOLDER|give_item_ids|is_numbered" plugin/templates/jig/jig.py` prints nothing.
- [ ] The text says what the code does: `rules-staging.md` (Staging, items), `rules-roadmap.md` (Holds, Items, Ends; the stubnode placeholder bullet deleted, its `jig sync` and `git mv` sentence kept), the spec template's header and comment (no `id` line: `jig item id` writes it first), the drafter, stage and hubnode skills, `docs/glossary.md` (Item), `docs/commands.md` (`jig item id`), `docs/records.md`, a `CHANGELOG.md` Unreleased line (breaking, with the hand step). The hubnode updates the `marketing/FEATURES.md` Items row on trunk. `grep -rnE "<(repo|name)>-<number>|<(repo|name)>-\?" plugin docs` prints nothing.
- [ ] In anything said to the owner (a message, a card, a report), an item is named by its name; its id goes only in commands and files. The hubnode skill says it, and the subnode skill says it of every report to the hubnode, which the hubnode relays (`grep -n "by its name" plugin/skills/hubnode/SKILL.md plugin/skills/subnode/SKILL.md` prints a line in each).
- [ ] `jig roadmap show` draws an entry by its item's file name, the id only where the file isn't here (smoke `holds`, `roadmap`: the `roadmap-show` fixture's No phase cells read `pay` and `case`).
- [ ] `jig roadmap hold` and `jig staging resolve` each give a staged file with no id its ULID as it is first tracked (smoke `items`: hold; `feedback`: a report with no id resolves into a spec carrying one).
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes, and the smoke sections named above pass.

## Out of scope
- Decision records, ideas and workarounds: `NUMBERED`, `highest_in_history`, `give_numbers`, `cite_numbers`, `decided_new_ideas`, `number_placeholders` (less its item call), `new-<slug>.md` and `D-?<slug>` stay as they are. The owner keeps numbering for decisions.
- Removing the old-form reader from `ITEM_ID` and the metarepo's hook allowance: `trim` does it, under its "readers that accept old forms", once every repo passes the check.
- The privacy check on ids: once an id names no repo, there's nothing in it to tokenize. `privacy-tokens`, open beside this job, writes ids as they are and adds no token form; until this merges, its check treats an id's prefix as a name like any other.
- Ordering two ids made in the same millisecond: nothing sorts items by id.

## Touches
Systems: records (staging, items, roadmap), jobs (holds, merge), metarepos (family holds, ends, moves, pin bumps), commands (update's check), workflows (rig, close). No decision record or glossary term besides Item changes. The process text goes in the rules and skills it already lives in.
- `plugin/templates/jig/jig.py`: the functions named in Done when, plus `item_rules`, `item_header`'s readers, `cmd_item`, `item_show`, `item_split`, `close_specs` (`Id:` on a note), `holds_rules`, `roadmap_phases`, `roadmap_list_items`, `roadmap_shape` entry checks, `held_scope`, `held_in_roadmap`, `family_states`, `hold_word`, `roadmap_hold`, `read_staged`'s id check, `END_SUBJECT`/`CARRIED_SUBJECT`/`FORWARD_SUBJECT`, `message_ends`, `send_ends`, `items_by_hand`, `unconverted_item`.
- Commands that read or write an id, each covered by a Done when line above: `jig item id`, `jig item show`, `jig item split`, `jig item join`, `jig roadmap hold`/`unhold`, `jig roadmap --edit`, `jig roadmap record`, `jig staging` (list, resolve, drop, forward), `jig merge`, `jig handoff` and close (`Id:`), `jig status`, `jig next`, `jig rig`, `jig inbox` (end messages), `jig propose --buffer`, `jig move`, `jig release` (pin bumps), `jig update` (dry run, `--sweep`, `--apply`), and the commit hook.
- `tests/smoke.sh`: sections `items`, `family_items`, `stubnode`, `holds`, `holders`, `family`, `close`, `inbox`, `move`, `pin_bump`, `labels`, `sweep`, `roadmap_edit`, `sync_buffer`, `update`; helpers `pid` (deleted), `inum`, and cases that grep `-0000N` ids.
- `plugin/templates/jig/process/rules/rules-staging.md`, `rules-roadmap.md`; `plugin/templates/jig/process/templates/spec.md`.
- `plugin/skills/drafter/SKILL.md`, `plugin/skills/stage/SKILL.md`, `plugin/skills/hubnode/SKILL.md`, `plugin/skills/subnode/SKILL.md`.
- `docs/glossary.md`, `docs/commands.md`, `docs/records.md`; `CHANGELOG.md`.

- Kept separate from bug-foldin-unticked: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-mark-gated-board: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-owner-docs: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-share-owned-path: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-wrapped-invariants: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cards-every-turn: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from check-records: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from coordinator-subnode: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cross-system-guides: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cross-variant-staging: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from empty-check: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from handoff-review-flow: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from hubnode-guardrails: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from jig-modules: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from lighter-pinning: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from meta-para-shape: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from one-header-reader: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from per-repo-mcp: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from promises: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from record-and-handoff: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from requirement-sources: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from roadmap-waits: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from setup-config-access: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from skills-point-only: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from standards-rulesets: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from survey-page-paths: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from tests-by-module: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from trim: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from update-1-0: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from worker-chain: the owner wants this built now, for 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer

## Alternatives considered
- A hash of the item's contents: rejected because an item is edited and keeps its id, so the hash would be frozen at birth anyway, and two items born with the same text would collide [seen: the staged file, the reviewer's reading the owner took].
- The repo's name, or its token, kept as a prefix in front of a ULID: rejected; the owner: "the id doesn't need a repo name at all" [seen].
- Converting old ids in `jig update --apply`: rejected; migrations are a check plus hand steps [seen: the owner's rule, `update-1-0.md`].
- Stop reading the old form now: rejected because ended items' ids live in commit subjects and closed notes, which no hand step can rewrite, and a repo converts on its own schedule before 1.0.0 [seen: `ended_items` reads trunk history].

## Decisions
- The owner, 2026-12-15: "when referencing specs in conversation like 'The first-run spec ([its id])' after random id's is built: can you reference them by name, not id? I know names, not numbers or random ids lol." Asked whether to add the line to this spec: "Yes, add it".
- Interpreted, accepted by the hubnode (2026-12-15): `jig item id` stays, with a new meaning: it gives a ULID to an item that has none, anywhere. It is the one way an item written by hand or by a model gets its id, which the drafter and the hand step need. The staged file listed it as gone, in the stager's words, not the owner's.
- Interpreted: a file staged from a chat that can't run jig has no `id:` line; `jig roadmap hold` and `jig staging resolve` give it one when it is first tracked, as hold numbers one today. Its untracked stretch has no id, and nothing holds or cites it until then.
- Interpreted, accepted by the hubnode (2026-12-15): `jig roadmap show` draws an item by its file name, the id only when the file isn't here, since a ULID doesn't fit the 24-column cell and the owner names items by name (2026-12-15: "I know names, not numbers or random ids lol").
- Interpreted, accepted by the hubnode (2026-12-16): in a family, a pararepo writes the ULIDs of the items its metarepo holds (`jig item id`), the metarepo's hubnode puts the new ids in place of the old in its roadmap in one trunk commit, which the allowance in Done when lets pass, and then the pararepo commits its files. The pararepo can't commit first: its hook refuses a tracked staged doc its metarepo's roadmap doesn't hold. Between the two commits the metarepo reads that item as `unknown`.
- Uppercase Crockford base32, the ULID spec's own form, so an id is one case and reads the same in every file.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
