# What each page takes

Per page: the sections it takes from today's nine pages, and what is new. `page § Section` is today's
name. "Lead" is the opening paragraph every page needs; for a new page it is always new text. A
section named under two pages is divided as said; nothing is copied. The bullets of
`commands § The checker` (2,737 words, one per command) go to the page of the system that owns the
command, and each page below says which. The inventory's rows stay in `commands`.

## Low

- **base** (new): all new, short. Text files and line endings; calling git; locks; where jig's own files live, including the machine's own folder.
- **board** (new): `jobs § The board` (the config, `jobs.json`, visibility); the shape of `systems.json`, from `records § Docs move with code`. Command: none of its own; `mark` is jobs'.
- **registry** (new): new text on this machine's list, aliases, tokens and `JIG_PATHS`, pointing at `interoperability § Registry` and not restating it. From `commands § The checker`: `JIG_PATHS`. The `repos` command stays on the commands page, with its function.
- **family** (new): `metarepos § Setup`, `§ What a metarepo holds`, `§ Settlements`; the lead of metarepos. New: how text names another repo.
- **items** (new): the item id, `after:` and attachments, from `records § Roadmap` (ids) and `§ Staging`; `metarepos § Waiting on another repo's work`. New: the header fields in one table.
- **workflows** (stays): `§ Nodes`, `§ Coordinators`, `§ Roles`, `§ Tiers and efforts`, `§ The workflow table`, `§ The drawing`; `§ Next step`, second paragraph (what starts without asking). Commands: `roles`, `flows`.
- **queue** (new): `commands § The checker`'s `queue` bullet, which is most of a page already. New: the settings.

## The product's documents

- **systems** (new): `records § Docs move with code`, less the file's shape; frozen systems, from `jobs § The board` (`allow_frozen`) and `§ Rules from trunk` (R9). Command: `systems`.
- **pages** (new): `records § The always-loaded file`, `§ Pages`, `§ Homes`. New: the levels of pages, in short. Command: `glossary`. It owns `docs/glossary.md` as a second file.
- **roadmap** (new, `docs/roadmaps.md`: the hook refuses a page named roadmap.md): `records § Roadmap`; `metarepos § Editing the roadmap`. Command: `roadmap` and its action words.
- **decisions** (new): `records § Records and ledgers`, `§ Decisions`; `jobs § Workarounds`. Commands: `decision` (with `--peers`), `ideas`, `reading-list`. The sentence on deferred findings goes to reviews, the retro's to release.
- **cites** (new): `metarepos § Citations`; how links are read. The file format stays in `interoperability § Cites`. Commands: `cites`, `links`.
- **messages** (new): `workflows § Messages`. Commands: `send`, `watch`, `inbox`.
- **staging** (new): `records § Staging`; `metarepos § Asking another repo for a change`, `§ Moving between repos`. Commands: `staging`, `item`.
- **privacy** (new): the push search and what it can't stop, from `hooks § Git hooks`. New: the owner's identity. Command: `privacy`.
- **data** (stays whole). Command: `schema`.
- **designers** (new): `metarepos § Design sessions`. New: the folders, the pointer and the marks. Commands: `designer`, `sketcher`.

## Work

- **reviews** (new): `jobs § Handoff`, `§ Gate`, `§ Sync`; deferred findings, from `records § Decisions`; `workflows § Next step`, first paragraph; the review and check checkouts from `jobs § Worktrees`. Commands: `next`, `reviewed`, `checked`, `handoff`, `gate`, `checkout`, `sync`.
- **export** (new): `workflows § Exports`. Command: `export`.
- **rig** (new): `workflows § The rig`. New: how a wave is planned. Commands: `rig`, `wave`.
- **grants** (new): `workflows § Grants`. Command: `grant`.
- **jobs** (stays): `§ Owns and shares`, `§ Worktrees` (jobs' own), `§ Rules from trunk`, `§ Reserved numbers`, `§ Merge`, `§ Bugs`. New: one line saying the hook decides R1 to R4. Commands: `open`, `share`, `reserve`, `mark`, `merge`.
- **release** (new): `records § Releases`; `data § Releases and restores` stays in data. New: the retro (from `records § Decisions`) and what a hazard blocks. Command: `release`.

## The edges

- **hooks** (stays): `§ Git hooks` less the push search, `§ Plugin hooks`, `§ Opting in`. Commands: `rules`, `install-hooks`, `hook`.
- **survey** (new): mostly new: what it lists and what it never does. Command: `survey`.
- **update** (new): mostly new: init, the dry run, what it writes and what it leaves to hand. Commands: `init`, `update`.
- **commands** (stays): every section but `§ The checker`, which leaves only the rule for reading a command line, plus `status` and `repos`.
- **firmware** (new): new text on the board page and the size check, from the `hardware` and `esp-idf` bullets.
- **interoperability** (stays whole). Its links to metarepos and records are pointed at the new pages.

## Pages that go

`metarepos.md` and `records.md`. Everything in them has a place above.

## What else names a page

Handoffs and retros name old pages too; they are records and stay as written. The build repoints
README (40 mentions), the skills, the templates, open specs, the decision records' Touches lines, the smoke
suite where it reads jig's own pages, and `systems.json` itself. The map file's own check accepts a
page that isn't written yet, so trunk can take the new map before the job writes the pages.
