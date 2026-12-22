# Roadmap rules

## Roadmap

Every stand-alone repo and metarepo keeps one, `.jig/project/roadmap.json`, its structure there even
when it holds nothing: `{"products": [], "phases": [], "no_phase": []}`. Nobody reads it by
hand: `jig roadmap` prints its states and `jig roadmap show` draws it. `jig init` writes it, `jig update --apply` adds it where it's missing, and `jig roadmap`, rig,
reading-list, survey, staging, the gate and the merge write it when trunk has none: in the
trunk checkout on trunk with nothing staged they commit it alone, `roadmap: the empty structure
jig init writes` (`ROADMAP:` leading in a metarepo, M6); anywhere else they write nothing and say where it is written. A root
`ROADMAP.md` that is the repo's own holds it back until its content is moved into
`.jig/project/roadmap.json` (`jig update` lists it). On trunk the hook refuses a commit removing it. jig
writes none in a pararepo, which plans from its metarepo's (Products, below): `jig init --para`
removes the empty structure a plain init wrote, and the sweep there writes none.
A repo is for one software product, and the hardware that runs it may be defined there, its
pages segmented within `docs/` as the hardware skill's board pages are; so a stand-alone repo
keeps one roadmap with no product level in it. A pararepo with no roadmap of its own plans from
its metarepo's (Products, below), so no scope exists in two copies to drift; a lone pararepo may
keep its own (Moving in, below).

- **The source**, `.jig/project/roadmap.json`, three lists. `phases`, in order (no dates: order is the
  list's): each `{"product", "name", "note", "exit", "after", "needed_by", "scopes"}`, where
  `exit` is the checklist the owner checks, `[{"text", "done"}]`, and `product` is written only
  in a roadmap holding more than one product. `scopes`: each `{"id", "text", "labels",
  "touches", "after", "needed_by", "holds"}`, the id with no space or `/`; a scope's ref is
  `<phase>/<id>`, the phase named `<product> <name>` where it has a product. Its `text` says
  what the scope is for; its `holds` (Holds, below) is the work it plans. `no_phase`: entries,
  each `{"entry", "product"}`, `product` only where a metarepo needs one. `products`:
  the glossary's product terms the roadmap includes. A phase carries `exit`, `scopes` or both,
  either of them maybe empty. A field left empty is left out; nothing
  else is written, since states and blocked are derived and a phase's type is read from its
  name. The fields and their types come from one example record of each kind in `jig.py`; `jig
  update` writes those as the repo's templates. The hook refuses a field or a type they don't
  have (each exit check's too), a key written twice in one object, a phase with neither `exit`
  nor `scopes`, a product `products` doesn't include or the glossary doesn't hold, a duplicate
  phase or scope id, an entry that isn't an id, and every problem below, and `jig roadmap`
  reports them. jig reads and
  writes the records themselves: a text or a note is prose wherever it ends, kept as written,
  lists and line breaks included (`build it (after lunch)` is a text, not a wait). "Every scope
  is done" is implied, never written as a box. A scope's `touches` are the pages it will change.
- **Holds.** A scope, and each No phase list, holds an ordered list of entries, each an item's id
  (`rules-staging.md`, Staging): a staged doc in `.jig/project/staging/` (nascent work, mostly undefined
  still) or a spec in `.jig/project/specs/`. The roadmap never names a file, so no entry is rewritten as
  work moves: resolve, rename and forward leave it as it is. An entry's ref is
  `<phase>/<scope>/<id>`, or `No phase/<id>` (`<Product> No phase/<id>`). The list's order is the order
  the work starts in. A scope may hold none, and then reads as open (States, below). `jig roadmap
  hold <phase>/<scope> <entry>…` (or `No phase`, `<Product> No phase`) takes ids or files: holding a
  staged doc gives it an id if it has none and tracks it with `git add -f` at its own path; a report waiting in the
  `feedback/` folder beside the repos list is copied into `.jig/project/staging/` first. `jig roadmap
  unhold` takes an entry off, untracks a staged doc (`git rm --cached`) and leaves the file in
  place. Holding in a scope an entry No phase holds moves it (placing it, rig's question): its No
  phase record goes, and each wait on the entry follows it as `<phase>/<scope>/<id>`. Either is a
  roadmap change: in the trunk checkout, committed on trunk on the owner's yes. A staged doc has one
  place in the plan; a spec may be held by several scopes, once in each list. `jig staging drop <held
  file> --reason "<the owner's words>"` removes the file, its entry and each wait on it in one commit
  carrying the reason.
- **Items.** An item is *staged* in `.jig/project/staging/`, *specced* in `.jig/project/specs/` with no
  open job, *under way* while an open job's spec is it, *done* once a landed handoff note that isn't
  partial names its id (`Id:` in its header, which `jig handoff` writes from the spec and the merge
  keeps when the spec closes) or a trunk commit resolved it into a page, records or the roadmap
  (`resolve … (<id>)`), and *cancelled* once dropped, split or joined, or gone with no record of its
  end. A request carried into a spec reads as that spec does, done once its note lands, an end its
  repo sends the metarepo like any other; one forwarded
  to another repo is read there, *unknown* from here when that repo can't be. Only the subjects jig
  writes end an item, read with either id form, so an item ended under an old id still ends. `jig item
  show <id>…` prints the repo whose trunk knows the item (this one's index, ends, carried and forwarded
  items, or another family repo's), or that none reachable does, and its file, state and every scope or No phase list that
  holds it; `jig status` finds each open job's scope by its spec's id. An item is read once, by id,
  for its state and its name: its file's stem while the file is here; once it has gone, the stem of
  the `Spec:` path on the newest note carrying its id, else of the file its end, carry or forward
  line names; another family repo's item from that repo's trunk. Every output a person reads (the
  roadmap, rig, take) names an item by that name, followed by its id only where two items in one
  output share a name; the id goes only in commands, files and machine output (`--json` gives
  both). `jig item split <id> --into
  <file>…` and `jig item join <id>… --into <file>` write the new items, each given a ULID unless it carries one, with `split-from:
  <id>` or `joined-from: <id>, <id>`, remove the old ones and, where the roadmap holds them, put the
  new ids in each list that held any old one, once (a staged one held in two places is refused: it has
  one), and turn each wait on an old id into a wait on each new one: one trunk
  commit, on the owner's yes, whose body ends each old item by its file, `split|join <file> into
  <ids> (<id>)`.
- **Dependencies**: a scope's `after` names what it waits on; a phase's `after` applies to each
  of its scopes. A ref is `<phase>/<scope>`, `<phase>`, a No phase entry, `<list>/<id>`
  (`No phase/<id>`), or an entry a scope holds, `<phase>/<scope>/<id>`, in the same
  roadmap; an entry waits on nothing itself. A wait on an entry is done when the entry is, and
  goes when it is dropped.
  A wait written as prose is no wait: jig reads only `after`. On trunk, when the roadmap
  changes, the hook refuses a ref naming nothing the roadmap has, a ref to itself (a scope
  naming its own phase too), and a ring, named once with all its members; `jig roadmap` reports
  the same.
- **Labels**: a scope's `labels` are the features it touches. Labels sit on
  scopes, never on a phase or an entry: a phase has no `labels` field. Each label is a term of
  the glossary: in a family the metarepo's `docs/glossary.md`, read where the
  roadmap is (on its trunk, live from there in a pararepo); in a stand-alone repo its own. It
  matches in any case and spacing: both, case folded with each run of spaces, `-` and `_` read
  as one `-`, are equal, so `wallet-compatibility` names `## Wallet compatibility`. On trunk, when
  the roadmap changes, the hook refuses a label naming no term; with no glossary, any label is
  refused, naming it. On the metarepo's or a
  stand-alone repo's trunk, a commit removing or renaming a term a label names is refused,
  naming each scope: re-point the label in the same commit. A label is never a ref: it orders
  nothing, changes no state and blocks nothing, so a ref naming one is a ref to nothing.
  `jig roadmap` prints each scope's labels after its state, and `jig roadmap --label <term>`, one of its filters (below), keeps only the scopes
  carrying it, across every product, headed by the repo controlling the term (its product's `Repo:`): what touches a feature,
  and which other repo's work leans on one this repo owns. A new term is the
  metarepo hubnode's; a repo labels its own scopes freely.
- **Types**: each phase is a *Prototype*, a *Pilot* or a *Production* phase, read from its
  name after any product term, case folded: a Greek letter (`alpha`, `beta`, `gamma`, …) is
  Prototype, `Pilot <letter>` is Pilot, and any other name (`Launch`) is Production. A
  stand-alone repo's product terms, and those of a pararepo keeping its own roadmap, come from
  its own glossary: `Widget Alpha` is Prototype. Its phases are still one list in one order,
  whatever product they name. There is no marker and no config. Within one product, and among
  the repo's own phases, types run Prototype, then Pilot, then Production, in file order: on
  trunk, when the roadmap changes, the hook refuses a phase whose type comes before the type
  of a phase above it in the same product, and `jig roadmap` reports it; `jig update`'s dry
  run lists each one, to fix in the same update. `jig roadmap` prints each phase's type beside
  its state, and `show` in each phase's box (`alpha (Prototype, current)`).
- **Filters**: `jig roadmap` takes `--product`, `--phase`, `--type`, `--state`, `--owner` and `--label`,
  each repeatable and case folded; values of one flag are or'd, different flags and'ed.
  Product, phase, type and owner choose phases: `--phase alpha` is every product's alpha,
  `--phase "Widget alpha"` that one heading. `--owner` is the repo a product's `Repo:` names; a
  metarepo's own phases and the products it controls (`Repo:` naming it, or `none`) are the metarepo's, and in a stand-alone
  repo everything is the repo's; any name jig knows this repo by (`this`, its name, an alias in
  `jig repos`) means this repo, so in a pararepo it is the products whose `Repo:` names it.
  `--state` (`open`, `taken`, `done`, `blocked`, `unknown`) and `--label` (a glossary term, as
  labels match) choose scopes within them, and a phase left with no scope isn't printed. A No phase entry
  matches product and owner, and `--state` by its own state read as a scope's (staged and
  specced as open, under way as taken, done as done); `--phase "No phase"` chooses the lists, and `--type`
  leaves them out. A filter hides rows, never a problem: the problems print in full and the
  exit code is unchanged. A product, phase, owner or type naming nothing jig knows is refused,
  naming the known values, and filters that match nothing say so. `jig roadmap show [filters]`
  draws what they choose (The chart, below). `jig roadmap --json [filters]` prints the records
  they choose, each with its key and derived state, and `--id <id>` only the phases, scopes or No
  phase lists named: an agent asks jig for the records it needs rather than reading the file.
- **No phase**, `no_phase`, the one list for work with no phase, on the owner's word: work
  parked mid-build and work not started, one place for both, each product's its own list
  (`<Product> No phase`). It holds entries as a scope does. An entry's state is its own (Items, above). The list is
  never current, so work with no stage never reads as a stage. A done entry stays, shown done,
  until the owner's roadmap change removes it.
- **The old form.** `jig update --apply` converts a `.jig/roadmap.md` to `roadmap.json` on trunk
  on the owner's yes: every phase, scope, item, suffix, note and exit check with its text
  unchanged, a note whole (its lists and the prose after them), lines nested under an item as
  its text, each phase under the product its heading's leading words named, a product of the metarepo's glossary, an old
  `## Up next` folded into No phase, and a parked item's text split into `text`, `stopped_at`
  and `parked` where it has that form. It is judged by its output: the converted records drawn
  in the old form again, each old line that doesn't come back under its heading and the line it
  hung from is listed (prose above the first heading but the title and jig's own seed comment,
  prose or a fence among the boxes, after `Scopes:` or in No phase, an indented line before a
  list's first item), with each problem the old file's own checks name and each the hook would
  refuse in the file it would write, and the conversion waits until the owner moves, fixes or
  deletes it. Nothing is dropped unnamed. Products are placed as every reader places them: by
  the glossary in a metarepo, nowhere else. It removes `roadmap.md`, and a `ROADMAP.md` jig
  generated (a repo's own is left). It runs in two runs: the hook runs trunk's committed
  checker, and an older one refuses a commit removing `roadmap.md`, so the first run installs
  the checker and names the conversion as waiting on it, and the run after that commit
  converts.
- **Products**, in a metarepo's roadmap: a phase or an entry with a `product` belongs to that
  product, a product of the metarepo's glossary (a `#` heading with its `Repo:` and `Kind:`
  lines), which `products` includes; its `Repo:` names the pararepo that builds it, as `jig
  repos` knows it, or the metarepo itself, or `none`, and the metarepo controls the last two. Every
  other phase is one of the metarepo's own. A product in the glossary that `products` doesn't
  include gets no phase, scope or entry, and nothing asks about it. Each
  product's phases are ordered among themselves in file order and have their own current
  phase, and so do the metarepo's own; nothing orders one product after another but an
  `after`, and a ref may name another product's phase or scope. A product's entries are its list,
  `<Product> No phase`. A `touches` page of a product's
  scope is a page of the product's owning repo, checked on that repo's trunk when it can be
  reached. `jig roadmap` reports a product whose `Repo:` names no repo jig knows.
- **One reader.** A pararepo with no roadmap of its own reads the metarepo's live, from its
  checkout's trunk, never at a release: a roadmap change is never released (`rules-pararepo.md`,
  Pararepo). Every reader goes through it: `jig roadmap`, rig, reading-list, fold-in and the
  hooks. An entry's state is read from the repo whose item it is: this repo's from its own trunk,
  another's from that repo's trunk where `jig repos` reaches it; one it can't reach is named, and
  its products' scopes read *unknown*. Another repo's item ends in the plan only once the
  metarepo records its end (Ends, below): till then it reads *under way*, and nothing waiting on
  it is freed. A pararepo that keeps a roadmap of its own is its own family
  of one: its own roadmap holds its items. A pararepo whose
  trunk removes a page its product section touches commits, warning that the metarepo's scope
  needs re-pointing.
  A pararepo's merge writes nothing to the metarepo. In a pararepo the next step comes from the current phases and lists of the
  products it owns; in the metarepo, from its own and the products it owns as `this repo`.
- **A phase's note** is its `note`, prose. `jig roadmap` prints it under the phase.
- **A touched page exists**, in either form. `jig roadmap` reports one that doesn't; on trunk
  the hook refuses a commit that leaves a scope touching no page, so a page renamed
  or deleted there is re-pointed in the same commit; and `jig merge` re-points each page the job
  moved. A page moved to another repo of the family moves no scope, entry or held doc: each
  scope keeps its phase and its product. Its `touches` is re-pointed, bare where the scope's
  pages are the receiver's, else as the move's pointer `<repo>/<path>`, looked up on that repo's
  trunk; the refusal names the pointer. A section moved leaves its page, so it changes no touch.
- **No `Scope:` line.** The scope's `holds` is the one link from the roadmap to its work, so a spec
  carries no `Scope:` line: the hook refuses one, naming `jig roadmap hold`.
- **Held files on trunk.** The hook refuses, on trunk: a tracked file under `.jig/project/staging/` no
  entry holds; an entry naming an id no item on trunk carries and nothing ended (in a metarepo, such an
  id is another repo's item, read on its own trunk); an
  entry twice in one list, or a staged doc held twice; and a
  committed doc citing a `.jig/project/staging/` path, since a staged doc leaves when its entry follows
  its work (`rules-staging.md`, Staging).
- **Ends.** An item lives in the repo that builds it: the pararepo its product's `Repo:` names,
  else the metarepo. A pararepo holds its own item with `jig roadmap hold` in its trunk checkout:
  the item is given its id and staged on its trunk, and the hold goes onto its open roadmap proposal
  in the metarepo, as an edit does (Edits, below). When a pararepo's trunk commit ends an item the
  metarepo's roadmap holds (done, cancelled, split or joined), its hook commits a message for the
  metarepo's hubnode on `jig/messages/<repo>` in the metarepo's checkout, naming the id, its end
  and the new ids, and pushes it where it has a remote; an end the metarepo can't be told of then
  goes with the next trunk commit. `jig inbox` in the metarepo lists it, and `jig roadmap record`
  in its trunk checkout writes each unrecorded end into the roadmap's `ended` records
  (`{"item", "end", "into"}`), staged for the hubnode to commit on trunk: no owner question, since
  the end was the owner's word in that repo. A split or join puts the new ids in the old one's
  place and its waits follow them; a cancel takes the waits on it away. The metarepo's own items,
  and every item of a stand-alone repo, take their end from their own trunk: nothing is recorded
  for them. On the metarepo's trunk the hook refuses a change that takes another repo's held id
  out of the plan before its end is recorded, judged on the roadmap file alone, but an old-form id
  whose place the same commit gives a new ULID: a pararepo writes its items' ULIDs, the
  metarepo's hubnode puts them in place of the old ids in one trunk commit, and then the pararepo
  commits them, since its hook refuses a tracked staged doc the metarepo's roadmap doesn't hold.
- **A stubnode's spec.** A spec a stubnode drafts rides its scope's branch, held by its id like any
  spec, which it has from birth. A staged doc held
  in the scope after its branch was cut reaches the branch by `jig sync`, and `git mv` into the
  specs folder keeps its id, so its entry stands.
- **A spec takes only what it builds.** A spec builds what it builds; its scope's other entries,
  and its text, stay where they are, so the work the spec leaves is still held, in order, and the
  scope is done only once every entry is. Nothing in a commit shows whether a job built all of
  what its spec says, so this is the drafter's rule and the reviewer's, not the hook's.
- **Out of scope never defers.** An `## Out of scope` line is work nothing will do, or work
  another named spec, job or repo does; it closes with the spec. Work worth building later goes
  onto the roadmap as a scope or a held staged doc on the owner's word, and review blocks a deferral
  written as prose. The hook refuses a spec carrying a `Later:` line in its header, the retired form of a
  deferral, and `jig update --apply` deletes one from each spec on trunk, naming it: each id it
  named is already on the roadmap. A handoff note's is history, left as it is.
- **A spec is complete** when a handoff note naming it (`Spec:`) is on trunk and the commit it
  names is in trunk's history, merged or handed off solo on trunk. `jig handoff --partial` is a
  chunk that doesn't finish its spec: its note records `Partial: yes` and completes nothing.
- **States are derived**, never edited. An entry's state is its item's (Items, above). A scope
  with entries is *done* when every one of them is done or cancelled, *open* while it holds only
  staged docs, and *taken* otherwise: a scope is a container, and a spec it holds is its work
  taken. A scope with none is *open*. A
  phase is *done* when every scope in it is done and every `exit` check is done; one with
  no scopes and no checks is *empty*, and never done. The first phase not done whose own
  `after` refs are all done is *current*, the rest *next*. A scope is **blocked** while any
  ref, its own or its phase's, isn't done: derived like the states, a qualifier on them, never
  a fourth. `jig roadmap` adds `after <ref>` beside an open blocked scope, and `show` says
  `blocked`. `jig roadmap` and `show` list each scope's entries in order under it with their
  states, and `jig roadmap --json` carries them.
- **The chart**, `jig roadmap show [filters] [--width N]`, printed and never written: a box per
  phase, each scope a box of one width with its id and state, in the column one past the
  furthest column of anything it waits on (a phase standing for all its scopes). A phase's box
  is as wide as its scopes, and where the chart holds more than one product, a box per product
  is as wide as its phases. Within a column, scopes sharing a first label sit together. Each
  product's No phase entries come last. Wider than 100 columns (or `--width`), each phase is a
  band of its own, its first column at the left. No dates: order is the waits'. The AGENTS.md
  template's Commands carry `roadmap:`, the line any agent asked to show the roadmap runs.
- **R5** covers the roadmap: it changes on trunk only. Phases and scopes are the owner's plan,
  not work, so they change on trunk only. A roadmap change asks for no decision record and no
  change line: git keeps its history. One other branch may carry `.jig/project/roadmap.json`: a metarepo's
  `propose/` branch `jig propose` opened, a pararepo's buffered edit (Edits, below), whose merge
  is a trunk commit on the owner's word or a live grant's, where the hook checks it as any trunk change.
  A job opened on that branch is gated in a detached scratch checkout of its note's commit with
  trunk merged in; that merge is judged as the job's branch, the job P2 reads the scratch as (the
  one whose branch tip it is, else the one whose branch line holds it), so it passes where `jig sync` of the same merge passes. Any other
  branch's roadmap change, a hand-made `propose/` branch's included, is refused there too.
- **Edits.** No hubnode edits another repo's content. A pararepo's changes to its products'
  sections are buffered and reach the metarepo by the regular sync process, when the owner
  decides: a buffer claim and `jig propose`, the change written on its
  `propose/<repo>-<slug>` branch in the metarepo, never on its trunk, and merged there at the
  next sync the owner calls. A pararepo's merge writes nothing to the metarepo's roadmap.
  Labels, names and new products (the glossary product and its `Repo:` and `Kind:` lines) are the metarepo's
  hubnode's: a product a pararepo proposes with its phases (`jig move-in`) is decided with them,
  name and definition and all, at that proposal's merge, where its hubnode may change any of
  them first.
  **The edit command.** `jig roadmap --draft` writes the roadmap this repo plans from (the
  metarepo's trunk, live, in a pararepo, with its sections as its open roadmap proposal has
  them; trunk's own otherwise) to `<git common dir>/jig/roadmap-draft.json`, outside the tree, and
  prints its path and the headings this repo may change: a pararepo its products' phases and
  lists; the metarepo its own and the products it owns as `this repo`; a stand-alone repo all.
  It refuses while a draft that differs from that is there. `jig roadmap --edit [<file>]` reads
  the roadmap again and refuses, writing nothing: a phase, scope or entry added, removed or changed
  under a product another repo owns; in a pararepo, a new phase naming no product it owns; and
  anything the hook would refuse on the result (fields, types, refs, rings, touched pages on
  the owning repo's trunk, a dropped scope a reachable spec or note takes, labels). In a
  pararepo a label the metarepo's glossary lacks is left off the line and staged in the
  metarepo as `label-<term>.md` (`target: <meta>`, `kind: doc`, `destination:
  docs/glossary.md`), naming the scopes it labels and the repo; in the metarepo or a
  stand-alone repo it is refused, the term going in first. In the metarepo or a stand-alone
  repo the edit writes `.jig/project/roadmap.json` in the trunk checkout (refused elsewhere, R5, and while
  that file differs from trunk's), to commit on the owner's yes. In a pararepo it adds an open
  buffer claim (`<meta>/.jig/project/roadmap.json § <phase>, …`; the scopes and entries added, changed
  or removed; `hubnode, <date>`) and commits the change on this repo's open roadmap proposal,
  an unmerged `propose/<repo>-roadmap-<date>` branch its spec `roadmap-<date>.md` cites, or a
  new one: by plumbing in the metarepo's checkout, so no checkout moves, replacing only this
  repo's sections, whole. The spec lists roadmap claims only, so `jig propose --buffer` and
  `jig release` never sweep them; commit it and the claim here. A pararepo's edit, too, runs only in its trunk checkout on trunk, refused elsewhere (R5). Either way the draft is
  deleted. On a metarepo's `propose/<repo>-…` branch the hook refuses, as `--edit` does, a
  change to a section another repo owns, the proposing repo found by its folder's name,
  else its `jig repos` name, the longest the branch starts with, and a roadmap change on a branch
  naming no pararepo, or one that two pararepos' folders fit equally long, both making the same
  name there (rename one's folder, run `jig repos add <name> <its new path>`, then propose again); a section that is
  trunk's as it stands, merged in, is trunk's change, never the branch's. A section the fork has is
  whose the fork's glossary says; a new one is whose the commit's own glossary says, so a product
  it proposes is its own, and a rename moves a product's headings in the commit that renames
  its term. A move's proposal re-points only the proposing repo's own sections: no scope
  follows a moved page.
- **Moving in**, on the owner's yes, by `jig move-in --product <Name>` in the pararepo's trunk
  checkout. A metarepo with one pararepo may leave the roadmap to it. When a second pararepo
  joins, each pararepo keeping its own moves it in with `jig move-in`, so one roadmap orders the
  work of them all. It runs one step per `--apply`; without it, it prints each step's
  state (done, next, or whose yes it waits on) and what the next would write.
  1. *Product and phases proposed.* Each phase becomes `<Product> <phase>`, its `product` set,
     unless its name's leading words are already a term the metarepo's glossary says this repo
     owns, and each No phase entry takes the product too; each ref in `after` and `needed_by` is
     mapped the same way, and every other field is kept as written. With no `<Product>` term on
     the metarepo's trunk, the same proposal carries it: `# <Product>` in its sorted place, with
     `Repo: <repo>`, `Kind: software` and the sentence `--definition` gives, and its line under `## Unreleased`
     `### Added`, so one yes decides the product and its phases. A term another repo owns, a
     mapped phase the metarepo's roadmap already has is refused before anything is written. `--apply` adds one buffer claim, opens `propose/<repo>-move-in`
     carrying that claim alone, listed in `.jig/project/specs/move-in.md` (the next free name, `move-in-2`
     and its branch, once a withdrawn proposal holds it), and commits the sections there in a
     temporary worktree of the metarepo, whose hook judges the commit. That spec is step 1's
     record, found by scanning specs as `jig sync` finds a proposal. A rerun of step 1, under
     another `--product` too, takes the one Open move-in row there is and edits its claim, never
     adding a second. That spec: it lists that row alone, its
     copy of the row names the product, and its `meta:` line the branch. The row is `jig
     move-in`'s: a release or `jig propose --buffer` never carries it. The metarepo's hubnode merges the branch in a job
     opened on it (`jig open <job> --branch propose/<repo>-move-in`), or on its trunk, on the
     owner's word or a live grant's; a job merging it from another branch is refused (R5). On the metarepo's trunk
     the hook reads a heading's product by the commit's own glossary, as by its own roadmap, so
     the term and the phases it owns land in one merge; it refuses a commit or a merge that
     leaves a product's phases without the glossary product either side had. A refused
     or failed step undoes what it wrote on both sides; a run interrupted part way may leave an
     empty `propose/` branch or its row, and a rerun recovers from either and starts the step
     again. A withdrawn proposal's spec stays as it is.
  2. *Its roadmap leaves*, once the metarepo's trunk has the proposal. `--apply` stages
     `git rm` of `.jig/project/roadmap.json`, under the product its row names, or the name
     `--product` gives when the metarepo's hubnode renamed it at the merge (the owner's word:
     nothing is guessed from the metarepo). Its staged files and specs stay where they are: the
     proposal carried its scopes' holds and its No phase entries, so the metarepo's roadmap holds
     their ids. It is refused, naming what it read, while the metarepo's glossary doesn't give
     the product to this repo, or its roadmap holds none of the mapped phases. A scope the
     metarepo's trunk lacks (its owner changed it before merging) is named.
     The hubnode commits it on trunk on the owner's yes.

  After it, the pararepo's hook refuses a `.jig/project/roadmap.json` while the metarepo's roadmap holds
  a product it owns, and `jig update --sweep` writes none there: it refuses, naming the
  proposal (each `## Undefined` entry under the product's No phase list in the metarepo's
  roadmap, a staged doc it holds), and once the metarepo holds them it removes the sections.
- **Unconfirmed waits.** A scope or phase may say what waits on it, `needed_by`, as it says
  what it waits on. A cross-product `after` the waited-on scope or phase doesn't
  confirm so is listed by `jig roadmap` in the metarepo and under rig's Waiting on you, for the
  owner to rule on. It blocks no commit and no step: the wait itself still blocks as any does.
- **The next step** is one step ahead, as if staging and the waiting specs were cleared: a scope
  from one walk out from the **front**, each phase not done up to and including the current
  one, nearest first and in file order within a round. A phase reaches its waits, then its
  scopes not done. A scope holding entries that isn't blocked offers its first specced entry,
  to open as a job: what's ready gets going. Its staged docs are rig's staged files, lined up
  after. A scope with no entries is the step when it is open and unblocked. A blocked or taken scope reaches what it waits on, so the
  work that unblocks it is offered as soon as it isn't blocked. So the current phase's own first
  free scope comes first, and one reached past the front's own scopes says who waits on it. A
  walk that ends at work done or under way offers no step. No phase's entries are no step of
  the walk: rig lists each after the phases' work, asking where it goes (a scope or phase it
  plainly fits, when one does), and never offers one ahead of a phase's scopes. Rig's order is
  the step, the specs held in scopes in walk order, the staged docs held in scopes in their
  order, the loose staged docs, then No phase. Under rig's Waiting on (work,
  not an answer) is each open blocked scope of a front phase that nothing takes, waiting on its
  refs. A waiting spec or staged file a blocked scope holds waits on that scope's refs, as a
  `Build after` waits, and never starts. `jig rig` (`rules-workflow.md`,
  Workflow) proposes the step to the owner and never writes the roadmap.
