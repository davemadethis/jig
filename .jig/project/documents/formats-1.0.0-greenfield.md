---
id: 01MA3EGSYRFXP6JQP2KT38KPJ7
target: jig
kind: doc
change: new
destination: formats-1.0.0-greenfield.md
source: a chat session, asked for by the owner / 2026-12-09
---

# Formats for 1.0.0: what to decide and build now

Source: a chat session, asked for by the owner on 2026-12-09. The table is that session's own proposal, made after reading jig 0.20.0's plugin files and this staging folder. The owner has ruled on row 1 only ("Decided: one header reader", below).

The owner, 2026-12-08: "Show me the greenfield opportunities plus whats worth doing now in a table please."

The owner, 2026-12-09: "the first table, for scope 1.0.0"

The owner, 2026-12-09, on which tables were meant: "you did it correctly, I wanted the right now and the if you started over tables as 1 and 2 respectively"

Confirmed: "the first table" is the table below (the chat's third reply), the answer to the first quote. The chat's first reply also held a table, sorting existing Markdown files by who parses them; it was set aside.

Only row 1 is decided. The rest is input for scope 1.0.0: the owner said it is "for scope 1.0.0". Interpreted: that means the 1.0.0 phase, whose scopes include `1.0.0/build` and `1.0.0/build-any-order`. The owner, 2026-12-09, on holding it: "right I'll decide that in the hubnode, ty". Interpreted: that was said of holding this doc and its sibling `formats-from-scratch.md` under a scope, a roadmap change on trunk.

## Decided: one header reader

The owner, 2026-12-09, on the chat's proposal below: "yesss one reader sounds like the way to do this, an excellent example of the simplification I want to bring to jig. ... I approve of these changes."

What the chat found in `jig.py` (0.20.0, in a copy of the plugin, read and run on 2026-12-09): jig has no YAML parser and nothing in it needs one. Four places read a `---` header by hand: `read_staged`, `read_inbox`, the front-matter branch of `parse_record`, and the message pickup near the end of the file (read, not run). `after_names` reads one key's list. One header gives different values:

| Header text | `read_staged`, `read_inbox` | `parse_record` |
|---|---|---|
| `id: "0042"` | `"0042"`, quotes kept | `0042` |
| `tags: [x, y]` | `[x, y]` | `x, y` |
| a block list under `touches:` | empty, no error | `one.md, two.md` |
| `title: He said "no"` | as written | `He said "no` (the last quote is lost) |

What was approved:

- **A flat header:** `---` lines around `key: value` lines, one field per line, split at the first colon, values literal strings, nothing coerced, nothing nested. It is not YAML, and these docs stop calling it YAML.
- **Lists:** one comma-separated line. One list helper, `after_names` generalized, strips the brackets and quotes models write.
- **One reader** for what jig writes or templates: staged files, inbox messages, the message pickup, and record templates that take a header. `parse_record` keeps its lenient reading only for foreign ADRs (it reads adr-tools' layout), with its `strip` fixed to remove a matched pair, not every edge character.
- **Nesting:** anything nested is JSON. jig owns no YAML; it stays only where a host demands it (SKILL.md).
- **Block lists** in a jig-written header: the check refuses them ("write `a, b` on one line"). The chat put this as the one fork and recommended it. Interpreted: the owner's "I approve of these changes" covers it; the drafter may confirm.
- **Cost:** no commas inside a list item (staged destinations already can't have them), and no multi-line values: prose goes in the body.

## Context

Interpreted: this inventory is the chat's reading of 0.20.0, not a count.

jig 0.20.0 keeps data three ways: JSON (config, docmap, systems map, jobs, roadmap), flat `key: value` front matter (staged files, inbox messages; skills carry YAML for the host), and Markdown that code reads by regex (decision, idea and workaround records, specs, handoff notes, retros, the redocument remap). The rows below are new work where no format is set yet, so a choice costs no migration.

The chat's advice, not ruled: leave the existing file formats as they are, and revisit only if the audits or hook refusals show format errors repeating. Row 8 is the exception: it changes how the readers read existing headers, not the files themselves. The offer to search the nine hubnode audits for that went unanswered.

Terms, from the designer's jig-map (2026-12-01, section 2; it lives outside the repo, so ask the owner for it): the rule manifest is one machine-read file per repo holding each rule's id, tier, enforcer command and when it runs; the check tiers are quick on every stop, a job tier chosen by touched paths, and complete on trunk on a schedule, with every run logged.

## Already staged in jig

Read on 2026-12-09, after the chat's table was written. These overlap rows 2 to 5, so the table's cells are marked [revised] where they change.

- `rules-code.md` and `rules-tests.md` (staged) already write every rule as one line of five parts (id, tier, the rule with its reason, what holds it, when) and define three tiers. They define no manifest file.
- `rules-code.md` § Budgets sets three budgets per repo (check time, loaded lines, largest file), "recorded in the repo that only the owner raises", and says a fact jig needs from a repo "goes in the repo's config or its map".
- `check-records.md` (staged spec) has `jig checked` record every run, failed ones included, in `.git/jig/checks.log`, and `rules-tests.md` T15 requires it. Neither sets the log's line format.
- `build-scope-standards.md` (staged) places `rules-code.md` and `rules-tests.md` at the end of `1.0.0/build`.

## The table

Cells marked [revised] differ from what the chat showed; [decided] and [new] mark changes made on 2026-12-09, after the owner's reply. "Changed since the chat" lists each.

| # | Item | Format | Why | When |
|---|---|---|---|---|
| 1 | Parser decision | [decided] No YAML parser: a flat header, read by one reader (row 8) | The owner approved it; see "Decided: one header reader". Anything nested is JSON. | Decided |
| 2 | Rule shape for `rules-data`, language layers and profiles (the chat also listed `rules-tests` and `rules-code`, about 160 rules at the jig-map's budgets) | Keep the `**D1** [2] text. Why: …` line. [revised: keep tier, holder and "at stop" on the line, and derive any machine-read form from it. The chat's version moved them off the line.] | The line already carries tier, holder and timing, and a second hand-written copy will drift. [revised] | [revised: shape settled for `rules-code` and `rules-tests` (staged); open for the rulesets still to be written] |
| 3 | Rule manifest (id, tier, enforcer command, when it runs) | [revised: none, or derived from the rule lines. The chat said JSON.] | Shell reads neither JSON nor YAML, so `check.sh` calls `python3` or `jig.py` either way; if a file is wanted, JSON is what `jig.py`'s standard library reads and writes. [revised] | When it is needed |
| 4 | Budgets and ratchet, per repo | [revised: JSON in the repo's config or map, where `rules-code.md` § Budgets puts it. The chat said a JSON file of its own, possibly shared with the manifest.] | The three budgets are already ruled (staged). Open: whether they get a file of their own. [revised] | With `rules-code.md` |
| 5 | Check-run log (every run, failures included) | JSONL, append-only | It needs no parser and is greppable. [revised: `check-records.md` and T15 already require the log at `.git/jig/checks.log`; the open point is its line format.] | With `check-records.md` |
| 6 | Board Components and Wiring | A JSON file beside the page. | Bus-address, pull-up and logic-level invariants become checkable by code. | Next board page |
| 7 | Platform skills (esp-idf, Pi Zero) | No change | SKILL.md already has YAML front matter, which the host reads. | n/a |
| 8 | One header reader | [new] One function reads the flat header for staged files, inbox messages, the message pickup and record templates, with one list helper. `parse_record` keeps its foreign-ADR reading, with `strip` fixed. | Four readers give three readings of one header (see "Decided"), and the record reader loses a value's last quote or bracket. `read_staged` and `read_inbox` also repeat the same loop. Not measured against the size budgets. | 1.0.0 build, before a record template takes a header |

## Open for the owner

- **Rows 3 to 5 may already be answered by staged files.** The resolver confirms with the owner before anything is built from them.
- **Rows 2 to 4 assume the second table's files** (`formats-from-scratch.md`, `rules-formats.md`, staged beside this one) are taken up. Those rest on the decided header.
- **Row 8 changes how existing files read.** A quoted value in a staged or inbox header loses its quotes, and a block list is refused where it was dropped. Whether any file in a repo relies on the old reading was not checked.
- **Which keys are lists** is each kind's header definition, for the drafter.

## Changed since the chat

Interpreted: rows 2 and 3 are new corrections and rows 4 and 5 were revised after reading staging; the drafter may take or leave them. The rest restates the chat.

- **Row 2.** The chat's cell said "Move tier, holder and 'at stop' out to the manifest so each fact lives once." The staged rulesets and the designer's draft `rules-data.md` write every rule as one line with all five parts, so moving fields off the line would change the shape. The cell now keeps the line. The chat also named `rules-tests` and `rules-code`, now staged; the item and When cells say so.
- **Row 3.** The chat's cell said JSON, with "`check.sh` can read it without a parser". It can't: shell reads neither format. The staged rulesets define no manifest, so the format is now "none, or derived".
- **Rows 4 and 5.** The chat gave a separate budgets file and a new log. Staged files already place both (config or map; `.git/jig/checks.log`).
- **Row 6** (the chat's own). The chat first said YAML, then corrected itself to JSON for the same reason as row 1.
- **Rows 1 and 8** (2026-12-09, after the chat's table). Row 1 was an open question and is decided. Row 8 is new, from running the readers. Row 6's "Use YAML if row 1 says yes" is gone.
- **Context and row 7.** "YAML-style" front matter now reads "`key: value`", and row 7 says the host reads SKILL.md's YAML.
- **Wording.** "You" and "your" were replaced by what they pointed to, and pointers to the jig-map's sections were added.

## Not checked

- Whether the roadmap, `.jig/project/specs/` or `.jig/product/decisions/` already cover these rows. Only the staging folder was read; the resolving session checks those first.
- `check.sh` was not read. `jig.py` was searched where it reads these files, not read in full.
- The jig-map and `rules-data.md` are in the designer's folder, outside this repo.
- "About 160 rules" is the jig-map's budgets added up (30 + 40 + 5 layers x 12 + 2 profiles x 15), not a count of anything written.
- The second reader read an earlier version of this file, before the "Already staged in jig" section and the revisions to rows 2 to 5. It has not read the 2026-12-09 changes (the "Decided" section and row 8).
- The readers were run from a copy of the plugin (0.20.0), not from the jig repo's own source, which may be ahead. The message pickup was read, not run.
