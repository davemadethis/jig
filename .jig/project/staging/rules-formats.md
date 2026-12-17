---
id: 01MA29QP5A5BKBV4JNH0DF2Y2H
target: jig
kind: doc
change: new
destination: plugin/templates/jig/process/rules/rules-formats.md
source: a chat session, asked for by the owner / 2026-12-09
---

# Format rules

Source: a chat session, asked for by the owner on 2026-12-09. The rules are that session's own wording of its from-scratch table, made after reading jig 0.20.0's plugin files and this staging folder. The owner has ruled on the header grammar, 2026-12-09 (FM4 and FM5 write it as rules).

The owner, 2026-12-08: "Now show me the greenfield opportunities as if you were starting jig over from scratch: what would be yaml, markdown, or json (or other)."

The owner, 2026-12-09: "the second table, as a built-in standard for future repos made with jig"

The owner, 2026-12-09, on the parser question, which FM4 and FM5 rest on: "yesss one reader sounds like the way to do this, an excellent example of the simplification I want to bring to jig. ... I approve of these changes."

Only the header grammar (FM4, FM5) is decided, and even its wording, tier and holder are the author's proposals. The rest is the from-scratch table (`formats-from-scratch.md`, staged beside this file) written as a ruleset, for the drafter to take or reshape.

Confirmed by the owner, 2026-12-09 ("you did it correctly, I wanted the right now and the if you started over tables as 1 and 2 respectively"): "the second table" is the from-scratch table in that file.
Interpreted: "future repos made with jig" means repos created after the release that ships this. No existing repo is migrated.
Interpreted: it lands like the other rulesets: in `plugin/templates/jig/process/rules/`, beside `rules-code.md` and `rules-tests.md`, and reaches a repo on `jig update`. How it reaches a new repo through `jig init`, and which scope holds it, are the drafter's and the owner's.
The parser question is decided (`formats-1.0.0-greenfield.md`, "Decided: one header reader"). FM4, FM5 and FM9 write it as rules. The reader they describe is that file's row 8, and it does not exist yet.

## Formats

Which format each kind of file takes in a repo made with jig. Each rule is one line of five parts, as `rules-code.md` (staged) writes them: id, tier, the rule with its reason (`Why:`), what holds it, and when that runs. Tier 1 is never; tier 2 blocks unless the line carries a marker naming the rule and a reason; tier 3 is "should", and a rule held only by prose is tier 3. "When" is one of commit, stop, review, gate, release.

- **FM1** [2] State a tool writes is JSON, and an append-only log is JSON Lines, one object per line. Why: the standard library reads and writes both, so no regex stands between a model's edit and the checker. Held by the format check; at stop.
- **FM2** [2] A declarative map (settings, systems map, docmap, roadmap, budgets, any rule manifest) is JSON, and a reason is a field, never a comment. Why: one parser serves every map, and a field survives a rewrite where a comment does not. Held by the format check; at stop.
- **FM3** [3] Settings the owner writes and state jig writes are separate files. Why: a file with two writers loses one writer's edits (`config.json` holds jig's `findings` beside the owner's `roles`). Held by the reviewer; at review.
- **FM4** [2] A record (decision, idea, workaround, spec, staged file, inbox message, retro) is Markdown opening with a flat header: `---` lines around `key: value` lines, one field per line, nothing nested, and its number is also in its file name. Why: code reads only the header, a literal reader needs no YAML parser, and the number should not depend on how a header value is read. Held by the format check; at stop.
- **FM5** [2] A header value is a literal string and a list is one comma-separated line: write ids and dates bare, and never a list as a block of `- ` lines. Why: the reader keeps quotes as part of a value and converts nothing, and a block list read line by line is dropped without a word. Held by the format check, which refuses a block list; at stop.
- **FM6** [2] A field a gate verifies is written by a command, never hand-edited in Markdown, and the Markdown note is a view of it. Why: it ends refusals of reshaped lines and regexes on English words. Held by the command's own validation; at gate.
- **FM7** [3] Prose is Markdown whose structure is its headings, and a field a checker needs goes in front matter, never in a bold bullet or a table. Why: a field in prose is read by regex, which breaks when the prose is reworded. Held by the reviewer; at review.
- **FM8** [2] A vendor file (a datasheet) is stored as it came, and its path, source URL, date and sha256 are JSON fields. Why: a hash in a Markdown cell can't be checked by code. Held by the format check; at stop.
- **FM9** [3] A fourth format or a YAML reader (nested front matter, TOML) needs a decision record. Why: each format needs a reader and a writer in `jig.py`, jig has no YAML parser, and the standard library has no TOML writer. Held by the reviewer; at review.

Interpreted: the table has no tier, `Held by` or timing. Every one here is the author's proposal, using `rules-code.md`'s definitions above. The tiers follow from the holders: tier 3 where only the reviewer holds the rule.
Interpreted: "the format check" does not exist. It is a new check, or an extension of `jig survey` or the quick check.
Interpreted: the `Why:` clauses are the author's wording of the table's reasons, with some added detail (FM1 "between a model's edit and the checker", FM2 "a field survives a rewrite", FM3 "loses one writer's edits", FM8 "can't be checked by code").
Interpreted: FM3 comes from the table's Declarative maps row, FM6 from its Items row, FM9 from its notes on TOML, and FM7 restates its Prose row. FM4 and FM5 come from its Records row as decided on 2026-12-09.
Interpreted: FM6 needs commands that do not exist today. The table's notes call that its real cost: each structured thing needs a command, which grows `jig.py`, and it has not been prototyped.
Interpreted: the prefix is `FM` so as not to collide with `C` and `T` (staged) and `D` (the designer's draft data rules).
Interpreted: a skill's SKILL.md keeps the YAML its host requires, so it is outside FM4.
Interpreted: the owner's approval covers the grammar in `formats-1.0.0-greenfield.md`'s "Decided" section. FM5's refusal of a block list is the chat's recommendation, taken as approved with "I approve of these changes"; the drafter may confirm.

## Not checked

- `rules-code.md` and `rules-tests.md` (staged) were searched for yaml, jsonl, front matter and manifest, and rule on none of them. `rules-code.md` does say a fact jig needs from a repo goes in "the repo's config or its map", which FM2 matches. The roadmap, specs and decisions were not read.
- FM4 and FM5 describe a reader that does not exist yet. 0.20.0's readers were run on 2026-12-09, from a copy of the plugin and not the repo: they differ from each other and from FM4 and FM5 (`read_staged` and `read_inbox` keep quotes and drop a block list; `parse_record` strips them).
- Where this standard sits in the jig-map's rule budgets. It is not counted in them.
- The second reader read an earlier version of this file, with tiers `[?]` and a different destination. It has not read the 2026-12-09 changes.
