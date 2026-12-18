---
id: 01MA2XE1G8PG5T75GA4RMQDX52
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-items-by-name.md
source: a repo on jig, 2026-12-17: "Items are shown to the owner by id, not by name"
joined-from: jig-?feedback-2026-12-17-items-shown-by-id-not-name
---
# bug-items-by-name: an item has one id and one name, and every output a person reads uses the name

Source: a repo on jig, 2026-12-17 (staged as feedback-2026-12-17-items-shown-by-id-not-name.md): "Items are shown to the owner by id, not by name". The owner, there: "I want specs referred to by name not id, I need names to recognize what they contain, the id's are for the computer".
Source: a repo on jig, 2026-12-17 (the same report): `jig update` "offered a *different* id for each of a spec's 17 notes, 10 of them partial".
Source: the owner, 2026-12-17, on this feedback run: "think about the solutions in first principles, not patches".

## Why
1. Why does a done spec show as a ULID? `entry_cell`, `show_cell`, the roadmap's text and `item show` take a name only from the live file's stem, and print the id when the file is gone.
2. Why is there no other name to use? No reader maps an id back to a name. The names are on trunk (a note's `Spec:` line, the file in a `resolve`/`drop` subject), but only the ids are read from them.
3. Why did update offer several ids for one item? It mints an id per carrier (each note), not per item: an item's identity is tied to where it is written, not to the item. Root: jig has no item record of its own. Id, name and state are each read from whichever file is at hand.

## Givens
- [seen] Throwaway repo, this trunk (9ee79a1b): two specs held in `No Familiar/store` and `/links`, handed off solo, closed by `jig rig --close`. `jig roadmap` prints `1. 01MA2X62ASVW5V3E25ATD6Z0C8 done` with no name. `jig roadmap show` prints `1. 01MA2X62ASVW5… done`. `jig item show 01MA2X62ASJR0DNN3DFXXMEEBT` prints `01MA2X62ASJR0DNN3DFXXMEEBT: this repo, done` / `held by alpha/links`. The symptom is the report's.
- [seen] The same repo before the close: `jig roadmap` prints `1. 01MA2X62ASVW5V3E25ATD6Z0C8 specced     store-and-buy-pages.md`. Even a live item leads with its id, and its name trails as a file name.
- [seen] Each closed spec's note carries `Spec: .jig/project/specs/<name>.md` and `Id: <ulid>` (`_notes_in` reads both into `Note.spec` and `Note.items`).
- [seen] The subjects jig writes for an item's end name its file: `resolve <file>: …`, `drop <file>: …`, `resolve <file>: carried by …`, `forward <file> to …` (`END_SUBJECT`, `CARRIED_SUBJECT`, `FORWARD_SUBJECT`). A split's or join's body line, `split|join into <ids> (<id>)` (`item_split`), names no file.
- [seen] `_roadmap_full` sets each hold's `path` from `item_index(snap)`, this repo's alone, while its state comes from `family_states`, which reads every family repo. In a metarepo, a pararepo's item has a state but no name, even while its file is live.
- [seen] Other human-facing lines print the bare id: `entry_need` (`open <id> as a job`, `resolve <id> into its spec`), `placements`' `what`, `take_lines` (`next: <id> — …`, `skipped: <id> is paused`), the done-elsewhere hint, and `jig roadmap`'s `after …` (a wait on a held entry is `<phase>/<scope>/<id>`).
- [seen] `items_by_hand` calls `new_item_id()` inside its per-note loop. A fixture with `spec:store-and-buy-pages` held, two partial notes and one full note, none with `Id:`, lists three different ids. Every one says "completes spec", partial notes included. The roadmap line says "its id is the one its note's `Id:` line carries", which none does yet.
- [seen] The hubnode and subnode skills already say "an item is named by its name … its id goes only in commands". For an ended item jig gives the agent no name, so the agent can't follow that rule.
- [assumed] `jig status` and `jig next` name no item by id today. Seen only in the throwaway repo with no open job; a job's scope is named by its ref, which is a person's word.

## One layer up
- Sibling: states. `family_states` already resolves every id, in any repo of the family and at any stage, to one state. Names have no such reader, so each output takes the stem of whatever path it has. The correction is the same shape: one reader for id → name, built from the same sources as the states.
- Sibling: the update. It is the same fault at birth. An id written per note instead of per spec makes one item into several. The id belongs to the item, and every record that carries it carries the same one.
- Sibling: split and join. Their end line is the only end jig writes that names no file, so an item that ended that way has no name on trunk.
- Existing pattern: `ended_items` reads every end from notes and trunk messages in a fixed number of git calls, cached per commit (`read_once`). The name reader reads the same records in the same pass.

## Correction
Give each item one record: its id, its name and its state. Every output reads all three from it.

- **The name.** One reader, `item_names(snap)`, maps id to name. The name is the live file's stem; else the stem of the `Spec:` path on the newest note carrying the id; else the stem of the file the item's end, carry or forward subject names. A family reads each repo's names from that repo's trunk, as `family_states` reads its states. An id that no record names is its own name. That happens only for an item gone with no record of its end, which reads *cancelled* anyway.
- **Every record of an end names the item.** A split's and a join's body line gains the old file: `split <file> into <ids> (<id>)`. Then every end jig writes names what ended. The end readers take the line with or without the file, so a line already on trunk still ends its item.
- **Every output a person reads names items through it.** That covers `jig roadmap` (text, `show`, waits), `jig item show` (name first, then the id it was asked for), rig's items, placements and next step, and `jig take` / `jig next`'s lines. A command written for the owner to run keeps the id or file it needs. Machine outputs keep the id and add the name: `--json` records gain `name`. The roadmap file, commit messages and headers stay ids-only.
- **One id per item, at birth too.** `items_by_hand` offers one id per spec. If any note naming the spec already carries an `Id:`, that one; else one new id. It goes on every note naming the spec, partial or not, and the roadmap line names the same id. A partial note's line says it "names" the spec, not that it "completes" it.

This is a correction: it replaces "each output takes a stem from the path it happens to hold" with "an item is read once, by id". The chart cell is not patched on its own.

## Intent
A person reads every item, open or ended, in this repo or another of its family, by its name. The id stays the machine's key, and one item has one id however many records carry it.

## Done when
- [ ] In a throwaway repo whose two specs are held in a scope, handed off and closed by `jig rig --close`, `jig roadmap` prints `1. store-and-buy-pages  done` and `jig roadmap show` prints `1. store-and-buy… done`. No ULID appears in either output (smoke, `roadmap`). This is the report's symptom, gone.
- [ ] In the same repo, `jig item show <id>` prints `store-and-buy-pages (<id>): this repo, done` and its `held by` line (smoke, `holds` or `items`).
- [ ] A live spec's line in `jig roadmap` leads with its name, not its id (smoke, `roadmap`: the `1. $S1 specced s1.md` case is rewritten to the name).
- [ ] A staged doc resolved into a page, one dropped, and one forwarded each still read by the staged file's stem in `jig roadmap` after their file is gone (smoke, `holds`).
- [ ] `jig item split` and `join` write `split <file> into <ids> (<id>)`. The old item then reads by its old file's stem in `jig roadmap`, and a body line without a file still ends its item as cancelled (smoke, `items`).
- [ ] In a metarepo holding a pararepo's live spec, `jig roadmap` and `roadmap show` name it by the pararepo's spec stem. Once the pararepo's note ends it and the end is recorded, they still do (smoke, `family_items`).
- [ ] A scope waiting on a held entry that isn't done prints `after <phase>/<scope>/<name>` in `jig roadmap` (smoke, `roadmap`).
- [ ] `jig rig`'s next step and its No phase placements name the spec or staged doc by name. Each command line it offers still carries the id or file it needs (smoke, `rig`). `jig take`'s `next:` and `skipped:` lines name the entry by name (smoke, `stubnode` or wherever `take` is cased).
- [ ] `jig roadmap --json` gives each hold and No phase entry `"name"` beside `"entry"` (smoke, `roadmap`).
- [ ] `jig update`'s dry run, on a fixture holding `spec:<n>` with two partial notes and one full note and no `Id:`, offers one id on all three notes and the same id on the roadmap line. With one note already carrying an `Id:`, it offers that id for the other two (smoke, `update`).
- [ ] Where one output names two items by the same name, each is followed by its id, so the two can be told apart (smoke, `roadmap`).
- [ ] `rules-roadmap.md` (Items) says an item is read once, by id, for its name and state. Every output a person reads names it, with the id only in commands, files and machine output. `entry_cell`'s docstring no longer says "the id only where the file isn't here".
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `roadmap`, `holds`, `items`, `family_items`, `rig` and `update` smoke sections pass while building.

## Out of scope
- How `.jig/project/roadmap.json` is written: it stays ids-only. Every reader names the item, so the file never has to.
- Commit messages, note headers and item headers: they are read by jig and stay ids.
- A name stored beside the id anywhere: see Alternatives.
- Waits an item's own `after:` names: that is `roadmap-waits`. Once it lands, the waits it prints go through the same name reader. The two specs touch the same printing lines, so whichever builds second takes the other's lines as they are.
- §3 of the 2026-12-04 roadmap-edit-phase-rename report (`roadmap --edit` refusing a phase rename that finished specs take): already gone. In a throwaway repo on this trunk, `--draft` then `--edit` renamed `No Familiar` to `alpha` over two closed, held specs, and `Launch` to `Release` over a live held spec. Both commits passed the hook. No spec carries a `Scope:` line for `--edit` to read since item ids.

## Touches
- `plugin/templates/jig/jig.py`: a new `item_names` beside `item_index` and `ended_items`, and its family form beside `family_states`. `_roadmap_full` gives each hold a `name`. `entry_cell`, `show_cell`, `cmd_roadmap`'s text lines and waits, `roadmap_query`, `item_show`, `entry_need`, `placements`, `take_lines` and the done-elsewhere hint print through it. `item_split` writes the file on its body lines, and `END_SUBJECT` reads both forms. `items_by_hand` offers one id per spec.
- `plugin/templates/jig/process/rules/rules-roadmap.md` (Holds, Items): how an item is named. The rule's three readers: the roadmap, rig, take.
- `tests/smoke.sh`: the `roadmap`, `holds`, `items`, `family_items`, `rig` and `update` sections. Cases that grep an id from `jig roadmap`'s text read `--json` or the name instead.
- `marketing/FEATURES.md`: the row for item ids gains that every output names the item.

## Alternatives considered
- Store the name beside the id in `roadmap.json` (`{"id", "name"}`): rejected. A rename would rewrite the roadmap, and ids exist to stop that. This reason is [seen]: rules-roadmap.md, Holds, "the roadmap never names a file, so no entry is rewritten as work moves".
- Keep closed specs' files so the stem stays: rejected. `rig --close` removing finished specs is the design. This reason is [seen]: rules-roadmap.md and `finished_specs`.
- Patch `entry_cell` and `item_show` alone to read the note's `Spec:` line: rejected. It leaves the text roadmap, rig, take, waits and the family's items naming by id. It leaves split and join with no name on record. It leaves the update minting one id per note. The same fault would come back in the next output written. This reason is [seen]: the givens list seven printers.
- Read an ended item's name from git history (the file its ending commit deleted): rejected. It is more git calls per item. A `rig --close` deletes a spec in another commit than the one ending it. The end records already carry the name in every case but split and join. This reason is [seen]: `END_SUBJECT`, `rig --close`'s commit in the throwaway repo.

## Decisions
- Interpreted: "with the id only where it's needed to tell two items apart" (the report) means only within one output. Where two items there share a name, each is followed by its id. Ids are never added for any other reason.
- Answered: `jig roadmap`'s text form is read by people, so it names items and drops the id. An agent that needs ids reads `jig roadmap --json` or `jig item show`, which keep them. Smoke cases that read ids from the text move to `--json`. The owner, 2026-12-18: "yes".
- Interpreted: a split or join line already on trunk without a file still ends its item. Its item reads by its id: no conversion, no history read. The 2026-12-10 ruling has migrations done by hand, and this one has nothing to migrate.
- The update fix lives in migration code that 1.0.0 trims (`update-1-0`, `trim`). It is made anyway: repos still converting to item ids meet it now, and it is a few lines.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
