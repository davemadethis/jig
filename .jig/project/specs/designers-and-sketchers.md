# More than one designer per repo, and sketchers

Source: a product repo's design session / 2026-12-04 / the owner (staged as feedback-2026-12-04-designers-per-product.md): we need a way to add additional designers to repos for one or more hardware products in those repos
Source: a product repo's design session / 2026-12-04 / the owner (staged as feedback-2026-12-04-sketchers.md): Sessions that aren't the designer (with the responsibility to track the record and all that) but which can also come up with features and store files in their own sub-folders of each designer's folder
Kept separate from stubnode: the owner, 2026-12-05: "keep the three specs as three jobs"

A design session for a hardware product inside a firmware repo ran `/jig:designer` with the
product's name and was refused: the repo already had a designer, and jig allows one. The owner
then asked for a second kind of design session, which the owner named the sketcher. Answering
this spec's open questions, the owner also opened designers and sketchers to a metarepo's
products, with a metarepo designer's word secondary to a pararepo designer's.

## What the owner said

The reports quote the owner exactly. Here the reporting repo's name and its product's are
replaced by `[repo]` and `[product]`.

- The owner, 2026-12-04: "What I meant is the [product] product, which is a hardware product
  in the [repo] repo. But I dont think I have a way to do that in jig yet, there's already
  another designer for the [repo] repo, you'd be a designer for that repo's hardware products,
  particularly the [product]. File a /jig:feedback noting that we need a way to add additional
  designers to repos for one or more hardware products in those repos."
- The owner, 2026-12-04: "How might we add other sessions in, too. Sessions that aren't the
  designer (with the responsibility to track the record and all that) but which can also come
  up with features and store files in their own sub-folders of each designer's folder. I'd like
  to be able to then talk with a designer, like this session, about the contents and
  incorporate them into the record or not. We'd need a name other than designer."
- The owner, 2026-12-04, on the name: "I like sketcher."
- The owner, 2026-12-04, on starting one: "I'm okay w/ that command as long as I dont have to
  remember and type it. I just want to open a session and say "hey you're the sketcher for the
  [product] in [repo]""
- The owner, 2026-12-04, on whose it is: "Agreed, registered to a designer."
- The owner, 2026-12-04, on its note: "The note is basically it's record for only that session,
  ya?" The staging session answered yes.
- The owner, 2026-12-04, on quoting: "Require that the sketcher ask to confirm if I want to be
  quoted before it just does it. I dont want it to quote something I say in passing and miss
  something more important, verifying firs solves that. Quoting does help though, as it helps
  inform the designer."
- The owner agreed with the staging session's description of how a designer reads a sketcher's
  work: the designer reads it as evidence, the owner and the designer talk it through, and each
  sketch ends up marked taken, declined or parked, so nothing is silently dropped. This is the
  owner's agreement, not the owner's words.
- The owner, 2026-12-05, through the hubnode, on staging: "a sketcher never stages or messages;
  the designer stages a ready sketch".
- The owner, 2026-12-05, through the hubnode, on a sketcher's folder: "the folder stays, and jig
  designer lists only folders with an unmarked sketch".
- The owner, 2026-12-05, through the hubnode, on metarepos: "allow designers and sketchers for a
  metarepo's products". And: "I'd allow designers for metas but make their word secondary to any
  para designer's word on any product or repo ruling."
- The owner, 2026-12-05, as the hubnode reported it: a metarepo's design session is very active,
  doesn't use the designer skill yet, and should, to keep a record.

## Why

Designers:
1. Q: Why was a designer for a repo's hardware product refused? A: `jig designer` resolves its argument only against repo names, and a product isn't a repo.
2. Q: Why not register it under the repo's name? A: The entry holds one `designer` folder. A second run reuses it; with `--folder` it replaces it, and the first is named nowhere.
3. Q: Why one? A: jig gives a designer the repo entry as its unit, and a repo can hold more than one thing the owner designs apart, such as a board beside its firmware. Root.

Sketchers:
1. Q: Why can't another session add design material for a product? A: The designer is jig's only design session, and a designer keeps the record, stages and answers the hubnode.
2. Q: Why not a second designer? A: Two sessions would each keep a record of one product, for the owner to reconcile.
3. Q: Why does that matter? A: jig has no session that makes design material without owning the record, and no place for its files. Root.

## Givens

- [seen] Trunk's `cmd_designer`, `load_repos`, `save_repos` and `repo_matches` match the reports'
  copy exactly (0.19.0's checker, blob `16ba757`), and are unchanged at cb74e69. Only line
  numbers moved.
- [seen] Reproduced with a scratch repos list (`JIG_CONFIG`, `XDG_CONFIG_HOME` and
  `XDG_STATE_HOME` in a folder outside the repo) and two throwaway stand-alone repos, `fw` and
  `other`:
  - `jig designer fw-widget` is refused, rc 2: "'fw-widget' isn't in …/repos.json (`jig repos`
    lists them)". Nothing names a way to add a designer for a product.
  - After `jig designer fw --folder <d>/fw`, a second `jig designer fw` prints `<d>/fw` and
    "created: nothing": a second session lands in the first designer's folder.
  - `jig designer fw --folder <d>/fw-widget` re-points `fw`'s `designer`. `<d>/fw` stays on
    disk and is named nowhere in the list, and the next `jig designer fw` prints `<d>/fw-widget`.
  - `jig repos` prints one `designer:` line per entry.
  - After `jig repos alias fw fw-widget`, `jig designer fw-widget` prints `fw`'s folder.
  - `jig repos add fw-widget2 <fw's checkout>` replaces the `fw` entry, carrying its designer
    and alias: one entry per checkout. This settles the report's [assumed] line on it.
  - `jig designer other --folder <d>/fw-widget` succeeds: two repos' pointers name one folder,
    and nothing refuses it.
- [seen] `load_repos` keeps every key an entry holds, and `save_repos` drops only `kind`, so a
  new key survives `repos add`, `rename`, `alias` and `word`. Nothing else in `jig.py` reads
  `designer` but `load_repos` (the old `rigger` key), `cmd_repos`' list and `cmd_designer`.
- [seen] `rules-roadmap.md` (Roadmap): "A repo is for one software product, and the hardware
  that runs it may be defined there". A board designed in its firmware repo is the shape jig
  promises, with its board pages under `docs/`.
- [seen] `rules-roadmap.md` (Filters): in a pararepo, `--owner` is "the products whose `Repo:`
  names it". A pararepo can own several products of its metarepo's glossary, and gets one
  designer.
- [seen] Six places say a metarepo has no designer: `cmd_designer`'s refusal ("is a metarepo,
  which has no designer: its pararepos' designers stage to it"), `rules-inbox.md` (Designers),
  the designer skill's opening, `docs/metarepos.md` (Design sessions), smoke `designer` ("a
  metarepo is refused") and the designers row of `marketing/FEATURES.md` ("a rigger for a
  metarepo", under Is not). The designer skill's description, `docs/glossary.md` (Designer)
  and `rules-inbox.md` say a designer is for "one product repo".
- [seen] For a pararepo's designer, `cmd_designer` marks its metarepo and the metarepo's other
  pararepos `reads:`, from the pararepo's config `meta`. For a metarepo it would mark every other
  repo `on request`: nothing reads the metarepo's `paras`.
- [seen] The designer skill already expects several sessions staging to one repo: "When several
  sessions stage to one repo, no designer is senior: hubnodes notice a conflict, and the owner
  resolves it." Nothing lets jig say who they are.
- [seen] `rules-staging.md` (Staging): nothing in a staged file is decided "but for the owner's
  own words, quoted as `The owner, <date>: "<words>"`", which are the owner's ruling, "and the
  rest is context from the stager". `rules-inbox.md` (Inbox) says the same of a message.
- [seen] The stage skill (Resolving) asks the owner of every file whether this repo owns the
  subject "and is it as settled as it says? … The owner says; don't judge alone." A file that
  isn't settled goes back to `Proposed` or `Open` with the owner; one not wanted is dropped.
- [seen] A staged file's `source:` and an inbox message's `from:` are free text, and name no
  unrelated repo (`rules-staging.md`). A designer's file says nothing today of which designer
  staged it.
- [seen] The designer skill: "Other designers are evidence too. A note from another designer
  shows what that session knew." A sketcher's note is read the same way. Its rule 7: until the
  owner rules, a designer doesn't record its pick as settled and doesn't stage it.
- [seen] A designer's folder holds `record/`, `drafts/`, `staged/` and `handoff.md`, outside every
  repo: `cmd_designer` refuses a folder inside any listed checkout. A sub-folder of it is outside
  every repo too.
- [seen] Smoke `staging` pins the skills with `disable-model-invocation: true` to those that
  "change the repo, tag, write user config, speak for the owner or report on jig". `designer`
  is one: its command writes the repos list. A skill whose command writes no user config can
  load from a plain sentence.
- [seen] Smoke `staging` refuses a skill description holding `<` or `>`.
- [seen] `/jig:relay` and `/jig:send` route by repo. Several designers of one repo need nothing
  new there.
- [seen] The help skill names `/jig:designer <repo>` twice, `docs/commands.md` lists
  `/jig:designer` and `jig designer`, and the repos skill's list names no designer line.
- [seen] No decision record or idea rules on designers (`jig reading-list` on the files below, and
  a search of `.jig/product/`).
- [assumed] A session told "you're the sketcher for the widget in fw" loads a skill whose
  description names that sentence. jig's skills already start from a phrase (the subnode skill,
  "on a kickoff message"), but whether a host loads one is the host's. Done when checks it by
  hand.
- [assumed] (the report) The reporting repo already has a second design session that was never
  registered. Other repos and sessions aren't visible from here; the correction covers it either
  way.

## One layer up

- Sibling: a metarepo family lets several designers stage to one metarepo by giving each product
  a pararepo of its own. A product with no repo of its own (a board in its firmware repo, a
  second product a pararepo owns, a product a metarepo controls) has no such path.
- Siblings that look like fixes: an alias, and a second entry for the checkout. Both resolve to
  one entry, so both reuse or replace the one folder (seen above).
- Structural difference: jig's unit for a designer is the repo entry. The owner's unit is what is
  designed, and one repo can hold more than one.
- Existing patterns: an entry already keeps optional keys beside its path (`aliases`, `words`,
  `designer`), each printed by `jig repos`; a map of named designers is one more. A name a person
  types is matched case-folded and refused as a near miss (`name_key`, `near_miss`); a product
  name typed to `jig designer` fits the same rule. A pararepo designer's read marks come from the
  family's configs; a metarepo designer's come from the same configs, read the other way.
- For the sketcher: a subnode is one session with its own worktree, reporting to one node. A
  sketcher is its design-side counterpart: one session with its own sub-folder of a designer's
  folder, reporting to that designer through its note.

## General?

Picture a stand-alone firmware repo with a board page under `docs/`, the shape `rules-roadmap.md`
promises, or a pararepo that owns two products of its metarepo's glossary, run by an owner who
designs the board and the firmware in separate sessions. Today the ordinary step, a second
session running `jig designer <repo>`, lands in the first designer's folder, or with `--folder`
leaves the first designer named nowhere. Nobody has to work against jig to hit it, and nothing
in the fix is about one repo or about hardware. The sketcher is no repo's own policy either: any
designer's owner who wants other sessions thinking about a product meets the same gap. Kept, for
every repo.

## Correction

A correction in `cmd_designer`, the repo entry's keys and `jig repos`, plus a new role. A
designer is registered per thing designed, not per repo, in any kind of repo.

**Designers per product.**
- `jig designer <repo> --product <name> [--folder <path>]` registers or finds the designer of
  `<name>` in that repo. The name is what it designs: one product, or one name the owner gives
  several ("hardware"). Without `--product` it is the repo's designer, as today.
- The entry keeps `designer` as today and adds `product_designers`, `{name: folder}`. An entry
  today's jig wrote loads and works unchanged, with no conversion.
- A product name is matched as a repo name is: case ignored, and one that matches only without
  its punctuation refused, naming the near one.
- A new designer's folder with no `--folder` sits beside every other designer's folder, any
  repo's or product's, named `<repo>-<product>`. A folder any other pointer names is refused,
  and no pointer is written. `--folder` re-points only the designer it names.
- The printout names the repo's other designers and their folders, and the sketch folders that
  hold an unmarked sketch (Marks, below).
- `jig repos` prints a line per designer: `designer: <folder>`, and `designer for <name>:
  <folder>`.
- A name that is no repo is refused as today, and the refusal names `jig designer <repo>
  --product <name>`.
- A product designer reads, stages, sends and touches what a repo's designer does: its repo,
  that repo's staging folder and inbox, its own pointer only.
- A designer names itself in each file's `source:` and each message's `from:`, as `<repo>'s
  designer` or `<repo>'s designer for <product>`, so a hubnode can tell who staged what.

**Metarepos.**
- `jig designer <meta>` and `jig designer <meta> --product <name>` make a metarepo's designers,
  and `jig sketcher` works under them as under any designer. The refusal goes, and so does every
  text that says a metarepo has no designer.
- A metarepo designer's printout marks each of its pararepos `reads: a pararepo of <meta>`,
  from the metarepo's `paras` and each pararepo's `meta`. It stages as any designer does, and
  sends only to the metarepo's inbox.
- **Secondary.** On a product or repo ruling, a pararepo designer's word stands over a metarepo
  designer's. Between two pararepo designers, or two designers of one repo, no designer is
  senior, as today. It shows up in three places:
  - In the metarepo designer's session (the designer skill): a pararepo designer's record and
    staged files are the standing position on a product or repo ruling, not only evidence. The
    metarepo designer brings a disagreement with them to the owner, and stages nothing that
    contradicts them but the owner's own words.
  - At resolve (`rules-inbox.md`, Designers; the stage skill, Resolving): when a file a
    metarepo's designer staged and one a pararepo's designer staged clash in one repo on a
    product or repo ruling, the hubnode names both files and the point when it asks whether the
    file is as settled as it says. It lands the pararepo designer's side. The metarepo
    designer's clashing part is taken out before `resolve`, or the whole file dropped, its
    reason quoting the owner's rule.
  - In the inbox (the hubnode skill): the same for two designers' messages.
  - Where each side quotes the owner and the quotes clash, the owner's words stay the owner's
    ruling wherever they're carried (`rules-staging.md`), so the question is open and the hubnode
    asks the owner, naming both. This one is open for the owner (Decisions).

**Sketchers.**
- `jig sketcher <repo> [--product <name>] --name <slug>` finds the designer by the same lookup,
  without writing to the repos list. With none, it refuses: "start the designer first:
  `/jig:designer <repo> [--product <name>]`", naming the repo's product designers when it has
  them. It makes `sketches/<slug>/` in that designer's folder, with `note.md`, and overwrites
  nothing; the same `--name` again resumes that folder. It prints the sketch folder, the
  designer's folder (whose record it reads), which repos it may read (marked as for the
  designer) and the other sketch folders that hold an unmarked sketch. A slug that isn't one
  folder name is refused.
- A new skill, `sketcher`, without `disable-model-invocation`: its description names the
  sentence "you're the sketcher for a product in a repo". The session works out the repo and the
  product from the sentence, asks one question if either is unclear, requests access to the
  repos list and the designer's folder, and runs the command itself. The owner types no command.
- It reads what its designer may read, and the designer's record. It writes only in its own
  sub-folder: never the record, never another sketcher's folder. It never stages to a repo and
  never sends to an inbox: the designer stages a ready sketch.
- Its note, `note.md`, is its record of that session alone: what it made, with a path to each
  file; the owner's words it was allowed to quote, dated; what it couldn't settle or couldn't
  see.
- Before it quotes the owner, it shows the sentences it would quote, and the owner confirms,
  changes or adds to them. Unconfirmed words aren't quoted.
- The designer skill gains a section: read a sketcher's note as evidence; bring it to the owner;
  mark each sketch (Marks, below); a taken sketch enters the record with a pointer to its file,
  and the designer stages it when the owner asks. A designer never writes in `sketches/`.

**Marks.** A sketch is a file under `sketches/<slug>/`, at any depth, other than `note.md` and
any name starting with `.`. The designer marks one with a line of `record/sketches.md` in its
folder: `- sketches/<slug>/<file>: taken 2026-12-05`, the path relative to the designer's folder
(backticks allowed), then `:` and `taken`, `declined` or `parked`, then the date and anything
else (a pointer, a reason). jig reads a sketch as marked when any line of that file names its
path that way; a later line for the same path adds to the record and doesn't unmark it. A folder
holding a sketch no line names is listed, with how many such sketches it holds. Folders stay on
disk; jig moves and deletes none.

## Intent

A repo of any kind can have a designer for each thing the owner designs in it, none displacing
another, with a pararepo designer's word standing over a metarepo designer's. A session that
isn't a designer can sketch for one in its own sub-folder, started from a sentence, for the
designer and the owner to take in or not.

## Done when

Designers (smoke, in `designer`):
- [ ] (fires; the symptom gone) With `fw`'s designer set, `jig designer fw --product widget`
      with no `--folder` makes `<parent>/fw-widget/` with `record/`, `drafts/`, `staged/` and
      `handoff.md`, and writes `product_designers.widget` on `fw`'s entry. `fw`'s `designer`
      is unchanged.
- [ ] `jig designer fw` again prints `fw`'s own folder, not widget's.
- [ ] `jig designer fw --product WIDGET` prints widget's folder; `--product wid_get` is refused,
      naming widget.
- [ ] `jig designer fw --product widget --folder <other>` re-points widget only: `fw`'s pointer
      and every other product pointer are unchanged.
- [ ] A `--folder` any other pointer names, another repo's or another product's, is refused, and
      no pointer is written.
- [ ] With only a product designer set anywhere, `jig designer other` with no `--folder` makes
      its folder beside it. With none set, `--product` with no `--folder` is refused asking for
      `--folder`, as today.
- [ ] The printout for widget names `fw`'s designer and its folder, and the one for `fw` names
      widget's.
- [ ] `jig repos` prints `designer: …` and `designer for widget: …` under `fw`.
- [ ] `jig designer fw-widget` is refused, rc 2, and the refusal names `--product`.
- [ ] Every existing `designer` smoke line passes unchanged, the old `rigger` key's included, but
      "a metarepo is refused", which the next two replace.

Metarepos (smoke, in `designer`):
- [ ] `jig designer m` and `jig designer m --product gadget` succeed for the metarepo `m`, each
      with its own folder and pointer. The printout marks `m` `yours`, `p1` and `p2` `reads: a
      pararepo of m`, and `x` `on request`.
- [ ] `jig sketcher m --product gadget --name ideas` makes `sketches/ideas/note.md` in gadget's
      folder.

Sketchers and marks (smoke, in `designer`):
- [ ] (fires) `jig sketcher fw --product widget --name ideas` makes `sketches/ideas/note.md` in
      widget's folder, prints that folder, widget's folder and the read marks, and leaves the
      repos list byte for byte as it was.
- [ ] `--name more` makes a second folder and leaves `ideas/note.md`'s content as it was. `--name
      ideas` again creates nothing and prints the same folder.
- [ ] With no designer for the repo or the product, it is refused, rc 2, and the refusal says to
      start the designer first, naming the command. `jig sketcher fw` where `fw` has only
      product designers names them.
- [ ] (the folder rule) With `ideas/a.md` and `ideas/b.md`, `more/c.md`, `more/note.md` and
      `more/.DS_Store`: `jig designer fw --product widget` lists `ideas` (2) and `more` (1). After
      `record/sketches.md` gains `- sketches/ideas/a.md: taken 2026-12-05` and
      `` - `sketches/more/c.md`: parked 2026-12-05 ``, it lists `ideas` (1) and not `more`. After
      `- sketches/ideas/b.md: declined 2026-12-05`, it lists no sketch folder, and both folders
      are still on disk. `jig sketcher fw --product widget --name new` lists the other folders by
      the same rule.
- [ ] A line naming a path with no mark word, or `sketches/ideas/a.md` with a word other than the
      three, marks nothing.

Skills, rules and docs:
- [ ] `plugin/skills/sketcher/SKILL.md` has no `disable-model-invocation`, and its description
      names the sentence with no `<` or `>`. Smoke `staging`'s owner-only list is unchanged.
- [ ] The sketcher skill says: it writes only in its own sub-folder; it never stages or sends, and
      the designer stages a ready sketch; it keeps one note for its session, with the three
      parts above; it asks before quoting, showing the sentences.
- [ ] The designer skill says: a repo of any kind may have a designer per product, and what one
      reads and touches; how a designer names itself in `source:` and `from:`; a metarepo
      designer's word is secondary, as above; how a sketcher's note is read, each sketch marked
      in `record/sketches.md`, and a ready one staged by the designer.
- [ ] No text in `plugin/` or `docs/` says a metarepo has no designer, or that a designer is for
      one product repo: `grep -rniE "has no designer|designers stage to it|for one product repo" plugin docs`,
      which at cb74e69 finds eleven lines in `jig.py`, `rules-inbox.md`, the designer skill,
      `docs/glossary.md` and `docs/metarepos.md`, finds nothing.
- [ ] `rules-inbox.md` (Designers) states the precedence and what the hubnode does on a clash;
      the stage skill (Resolving) and the hubnode skill (its inbox paragraph) carry it.
- [ ] The help skill, the repos skill, `docs/commands.md`, `docs/metarepos.md` (Design sessions)
      and `docs/glossary.md` (Designer, and a Sketcher term under it) say the same.
- [ ] (by hand, the owner) In a fresh session, "you're the sketcher for the widget in fw" loads
      the sketcher skill, and the session runs `jig sketcher` itself. The owner types no command.
- [ ] `marketing/FEATURES.md` has a row for designers per product, metarepo designers and
      sketchers, and the designers row no longer lists "a rigger for a metarepo" under Is not.
      Both are the hubnode's, in the main checkout, before the job opens.
- [ ] `CHANGELOG.md` has Added lines under Unreleased: a designer per product, a metarepo's
      designers, and the sketcher.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and smoke `designer`,
      `staging` and `help` pass.

## Out of scope

- Moving a product into a repo of its own: the owner's call per product. This only stops jig
  forcing it.
- Messages between designers: the skills' rules stand, with the one precedence above. A clash
  between two pararepo designers, or two designers of one repo, goes to the owner as today.
- Registering the reporting repo's design session, and the metarepo design session the owner
  named: each runs `/jig:designer` itself after its repo's `/jig:update`. Other repos are
  read-only here.
- Checking a product name against a glossary or `boards`: a stand-alone repo has no product
  level, and the name only labels a designer.
- A designer started from a sentence: `jig designer` writes the repos list, so `/jig:designer`
  stays owner-typed.
- jig judging a clash itself: which rulings clash is read by the hubnode and the owner, from the
  files' `source:` lines and their text. No header, check or command decides it.

## Touches

- `plugin/templates/jig/jig.py`: `cmd_designer` (its metarepo refusal, read marks, sketch listing); a new `cmd_sketcher` beside it; `cmd_repos`' list; the `designer` and `sketcher` parsers and their dispatch
- `plugin/skills/designer/SKILL.md`
- `plugin/skills/sketcher/SKILL.md` (new)
- `plugin/skills/stage/SKILL.md` (Resolving)
- `plugin/skills/hubnode/SKILL.md` (its inbox paragraph)
- `plugin/skills/help/SKILL.md`
- `plugin/skills/repos/SKILL.md`
- `plugin/templates/jig/process/rules/rules-inbox.md` (Designers)
- `docs/commands.md`
- `docs/glossary.md`
- `docs/metarepos.md`
- `tests/smoke.sh`: the `designer` section
- `CHANGELOG.md`
- Records whose shape changes, with each command that reads or writes them: the repos list's entry (`product_designers`: `jig designer`, `jig sketcher`, `jig repos`, kept by `repos add`, `rename`, `alias` and `word`); a designer's folder (`sketches/<slug>/`, `record/sketches.md`: `jig designer`, `jig sketcher`). Each has a Done when line above.

## Alternatives considered

- An alias for the product — rejected because an alias resolves to the same entry, so the second
  designer reuses or replaces the first's folder — reason is [seen]
- A second repos entry for the same checkout — rejected because `jig repos add` keeps one entry
  per checkout and replaced `fw`'s, carrying its designer — reason is [seen]
- A second design session left unregistered — rejected because jig can't say who else designs
  for the repo, and a later `jig designer <repo>` hands a successor the wrong folder — reason is
  [seen]
- Moving the product into a pararepo of its own, as jig's answer — rejected because
  `rules-roadmap.md` promises a repo may define the hardware its software runs on — reason is
  [seen]
- One `designers` map with an unnamed `""` key, the old string converted when read — rejected
  because it needs conversion code in the loader, as `rigger` has, where a second key leaves
  every entry today's jig wrote valid as written — reason is [seen]
- `designer` as a list of unnamed folders — rejected because a run with no `--folder` couldn't
  tell which folder is whose, so a successor still lands in the wrong one — reason is [assumed]
- Checking `--product` against the glossary or `boards` — rejected because a stand-alone repo has
  no product level, and what the owner designs apart isn't always a board — reason is [seen]
- A second designer per product, in place of a sketcher — rejected because two sessions would
  each keep a record of one product — reason is [seen] in the designer skill's record
- Any session dropping files into the designer's `drafts/` — rejected because `drafts/` is the
  designer's own moving work, and the files would arrive with no note of who made them or what
  the owner said — reason is [assumed]
- Listing sketchers in the repos list — rejected because the sub-folder already says a sketcher
  exists, and a skill whose command writes user config is owner-only (smoke `staging`), which the
  owner's "as long as I dont have to remember and type it" rules out — reason is [seen]
- A sketcher skill with no command — rejected because finding a designer from a typed repo and
  product is the name rule, which lives in `jig.py` so every skill uses one lookup (the relay
  skill: "never match names yourself") — reason is [seen]
- Marks in the sketcher's note, the report's other option — rejected because a live sketcher may
  be writing its note, and two writers on one file lose lines — reason is [assumed]
- Marks read from anywhere in `record/` — rejected because the record is prose that points at
  sketch files, so a line quoting a path near the word "taken" would mark a sketch nobody
  marked — reason is [assumed]
- A header key naming which designer staged a file, checked by `staging check` — rejected
  because the hubnode reads `source:` already, the owner is asked of every file at resolve, and
  a check can't say what clashes — reason is [seen] in the stage skill's Resolving

## Decisions

- The owner, 2026-12-05, through the hubnode: "a sketcher never stages or messages; the designer
  stages a ready sketch". The sketcher skill says so, and the designer skill says the designer
  stages a ready sketch when the owner asks.
- The owner, 2026-12-05, through the hubnode: "the folder stays, and jig designer lists only
  folders with an unmarked sketch". jig reads a mark from one file the designer alone writes,
  `record/sketches.md`, one line per sketch file (Marks). `jig sketcher` lists the other folders
  by the same rule, so the two commands mean one thing by a sketch folder.
- The owner, 2026-12-05, through the hubnode: "allow designers and sketchers for a metarepo's
  products", and "I'd allow designers for metas but make their word secondary to any para
  designer's word on any product or repo ruling." `jig designer <meta>` is the metarepo's own
  designer, as the owner's "allow designers for metas" reads, and `--product` there is one of
  its products. Secondary is the precedence above, applied by the hubnode with the owner at
  resolve and by the metarepo designer in its own session.
- Open for the owner: where a metarepo designer's file and a pararepo designer's file each quote
  the owner and the quotes clash, does the pararepo designer's side stand? As written, no: the
  owner's words are the owner's ruling wherever carried, so the hubnode asks the owner, naming
  both. The answer replaces this line.
- `--product` names what a designer designs, one product or one name for several; jig doesn't
  check it against anything. The flag, `product_designers`, `sketches/`, `note.md`,
  `record/sketches.md` and `jig sketcher` are this spec's; the owner's are the need, the name
  sketcher and the three rulings above.
- `designer` stays as it is and `product_designers` sits beside it, so nothing converts.
- No two pointers name one folder. That was already possible across repos, and per-product
  defaults would make it likelier.
- A sketcher is found through its designer and is listed only on disk. Marks live in the
  designer's record, which only the designer writes.
- A designer names itself in `source:` and `from:` because the hubnode can apply the precedence
  only to files it can tell apart; a related repo's name is allowed there (`rules-staging.md`).
- One spec for both reports: the sketcher is found through the designer's per-product lookup,
  and the two share Touches.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
