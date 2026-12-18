---
id: 01MA3EGVFD6JAS25JKSR469N1A
target: jig
kind: doc
change: new
destination: formats-from-scratch.md
source: a chat session, asked for by the owner / 2026-12-09
---

# Formats if jig were started over

Source: a chat session, asked for by the owner on 2026-12-09. The table is that session's own proposal, made after reading jig 0.20.0's plugin files. The owner has ruled on the header grammar only (the Records row), 2026-12-09.

The owner, 2026-12-08: "Now show me the greenfield opportunities as if you were starting jig over from scratch: what would be yaml, markdown, or json (or other)."

The owner, 2026-12-09: "the second table, consideration for 1.0.0 or beyond"

The owner, 2026-12-09, on which tables were meant: "you did it correctly, I wanted the right now and the if you started over tables as 1 and 2 respectively"

Confirmed: "the second table" is the from-scratch table below (the chat's fourth reply), the answer to the first quote. The chat's third reply is the other greenfield table; it is `formats-1.0.0-greenfield.md`, staged beside this file.

Only the header grammar is decided (`formats-1.0.0-greenfield.md`, "Decided: one header reader": a flat header, no YAML parser). The rest is a consideration for 1.0.0 or later. The owner, 2026-12-09, on where it lands: "right I'll decide that in the hubnode, ty". Interpreted: that was said of holding this doc and its sibling under a scope. Two forms fit: a held doc under No phase or a later scope (a roadmap change, on trunk), or parts of it taken into specs.

## The proposal

Two formats and one principle: code writes structured data (JSON, and JSON Lines for logs), and people and models write prose (Markdown). The one place they meet is a flat header at the top of a Markdown record. A field a gate verifies is written by a command, not hand-edited.

## The table

Cells marked [revised] differ from what the chat showed; "Changed since the chat" lists each. Some of them were made on 2026-12-09, after the owner's reply.

| Kind | Examples | Format | Why |
|---|---|---|---|
| State code writes | Job board, findings answers, queue, repos, privacy, identity | JSON | `jig.py` already writes these with `json.dumps`, so no regex is involved. [revised: only the `config.json` writer was seen; the others were seen read as JSON] |
| Append-only logs | Check runs including failures, gate refusals | JSONL | One line per event, greppable, never rewritten. |
| Declarative maps | Settings (roles with a required `reason`), systems map, docmap, roadmap, rule manifest, budgets | JSON, with reasons as fields rather than comments | One parser. 0.20.0 already requires `reason` as a field, so comments add little. Proposed: split owner-authored settings from code-written state, because `config.json` holds both today (`findings`). |
| Records (a header the code reads, prose a model reads) | Decisions, ideas, workarounds, specs, staged files, inbox messages, retros | [revised, decided 2026-12-09] Markdown with a flat header: `---` lines around `key: value` lines, read literally | Code parses only the header: one field per line, split at the first colon, a list on one comma-separated line, nothing nested. The body stays prose. The id stays in the filename. Ids and dates are written bare: the reader keeps quotes and converts nothing. |
| Items a model answers and a gate verifies | Handoff fold-in answers, deferred findings, redocument remap, board Components and Wiring | JSON, written by a command (`jig answer <id> built "why"`). The Markdown is a rendered view. [revised: the command does not exist today; the name is illustrative] | A model never hand-edits the field. That removes the "reshaped line" refusals and the regex on words like `keep`, `kept`, `stage`. |
| Prose | Pages, glossary, AGENTS.md, process.md, CHANGELOG, rule text, skill bodies | Markdown | Structure comes from headings only. Any field a checker needs goes in front matter, never a bold bullet or a table. |
| Vendor files | Datasheets | Other: stored as-is, with path, source URL, date and sha256 as JSON fields | 0.20.0 keeps the hash in a Markdown table cell. |

## Notes

- **Existing formats.** The chat's advice, not ruled: leave 0.20.0's formats alone and apply this only to greenfield pieces. The one reader is the exception: it changes how existing headers are read, not the files (`formats-1.0.0-greenfield.md`, row 8 and "Open for the owner").
- **No YAML.** [revised, decided 2026-12-09] The header is flat `key: value`, read literally, so jig has no YAML parser and nothing in `jig.py` needs one (it was searched). Anything nested is JSON. YAML stays only where a host demands it: a skill's SKILL.md.
- **Four header readers today.** [revised, decided 2026-12-09] `read_staged`, `read_inbox`, the front-matter branch of `parse_record` and the message pickup read a `---` header by hand, and `after_names` reads one key's list. One header reads three ways (table in `formats-1.0.0-greenfield.md`). One reader replaces them for what jig writes or templates; `parse_record` keeps its lenient reading for foreign ADRs, with its `strip` fixed.
- **Lists.** [decided 2026-12-09] One comma-separated line. One list helper (`after_names`, generalized) strips the brackets and quotes models write. A block list in a jig-written header is refused by the check, not read. The cost: no commas inside a list item, and no multi-line values.
- **Rejected: TOML.** It supports comments and `tomllib` reads it (Python 3.11 and later). But the standard library has no TOML writer, `jig.py` writes `config.json` in three places, and no Python version check was found in `jig.py`. It would be a fourth format for little gain.
- **The cost of "commands write the field":** each structured thing needs a command, which grows `jig.py`. Against the aim of a smaller jig (the chat's second reply and the jig-map's size budgets), that is the real tradeoff. It has not been prototyped.
- **YAML traps do not apply.** [revised] The chat's first reply listed them: a YAML 1.1 reader such as PyYAML turns `0042` into octal 34, a date into a date and `on` into a boolean. jig's readers are not YAML readers: run on 2026-12-09, `on` stayed `on` and a date stayed a string. A tool outside jig that reads these headers as YAML would meet them; none is known.
- **Check log.** The staged `check-records.md` already places it at `.git/jig/checks.log`, failed runs included, and sets no line format. This table's JSONL row is that format.
- **Board Components and Wiring:** `formats-1.0.0-greenfield.md` row 6 gives the format (JSON beside the page). This table adds that a command writes it.

## Changed since the chat

- **State row, Why.** The chat said "already writes these with `json.dumps`". Only the `config.json` writer was seen; the others were seen read with `json.loads` (config, docmap, systems, jobs, `queue.json`, `repos.json`, `privacy.json`, `identity.json`).
- **Items row.** Added that the command does not exist and its name is illustrative.
- **Declarative maps row.** The chat said "I'd split"; it now says "Proposed: split".
- **Pointers.** "Your size budget" became "the jig-map's size budgets".
- **Records row and Notes** (2026-12-09, after the owner's reply). Rewritten after the readers were run: a flat header and no YAML; "quote ids and dates" removed, because `read_staged` and `read_inbox` keep the quotes; "three header readers" became four; the YAML-traps note now says they do not apply. SKILL.md left the Records row's examples, since the host reads its YAML.
- **Proposal.** "Three formats" became "Two formats", with the header as the place they meet.

## Not checked

- The jig repo itself was not read; the chat read the plugin's templates, rules and skills, and the repo's staging folder (2026-12-09).
- The second reader read an earlier version of this file, before the check-log note. It has not read the 2026-12-09 changes.
- The readers were run from a copy of the plugin (0.20.0), not from the jig repo's own source. The message pickup was read, not run.
- Writers were seen only for `config.json`.
