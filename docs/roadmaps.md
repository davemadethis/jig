# Roadmap

Pages and decisions describe the product. The [roadmap](glossary.md#roadmap) holds the project: what
comes next, and in what order. A whole [family](family.md) can share one.

## What a roadmap holds

A stand-alone repo keeps a roadmap, with its empty structure if nothing else.
`jig init` writes it. Where trunk has none, `jig roadmap`, `jig rig` and several other commands commit it, when run in the trunk checkout with nothing staged; with `--json` they only read. A family has one roadmap, its metarepo's, or none there and one in each
pararepo ([below](#editing-the-roadmap)).

The roadmap lists phases in order, and each phase lists its
[scopes](glossary.md#scope). A scope's text says what it is for, and its `entries` list the work it
plans, in the order it starts, by [item](glossary.md#item) id (`01KCZ3Q8M2V7H4N6PXRB5TAD9E`): staged docs in
`.jig/project/staging/` and [specs](glossary.md#spec). A scope holding entries is done when every one
has ended, so nobody ticks a box to show progress: an item is staged, specced once its spec is
written, under way while a job builds it, done once that job's note lands on trunk, and cancelled
once dropped, split or joined.

Each phase has a type, read from its name: a Greek letter (`alpha`, `beta`) is Prototype,
`Pilot A` is Pilot, and any other name, such as `Launch`, is Production. A product's name
from the glossary in front doesn't change that: `Widget Alpha` is Prototype. A stand-alone
repo's phases are one order, whatever product they name. Within a product the types run
Prototype, then Pilot, then Production, and the hook refuses a roadmap on trunk that puts
them out of order.

Work you've named but haven't placed in a phase yet is held by the roadmap's `no_phase` list, as
entries as a scope holds them.
`python3 .jig/jig.py roadmap` prints the roadmap's states.

A spec builds what it builds. Its scope holds it among the scope's other entries, and the work
it doesn't build stays there, in those entries and the scope's text, until a later entry takes
it. `## Out of scope` never defers: it closes with the spec, so work
worth building later goes onto the roadmap as a scope or a held staged doc. The gate shows what
closes with the spec.

## Holding an item

`python3 .jig/jig.py roadmap hold alpha/screen <staged doc>` puts an entry
at the end of a scope's list, by its id, and `roadmap unhold` takes it off. Holding a staged doc
gives it an id if it has none and tracks it: it's committed where it is, in `.jig/project/staging/`, with the roadmap
change, on your yes. Staged docs nobody holds stay untracked. When a held doc becomes its spec
(`jig staging resolve`), the same file moves into the specs folder and keeps its id, so the
roadmap doesn't change; a held doc you drop (`jig staging drop <file> --reason "…"`) takes its
entry with it. No spec names its scope: `jig item show <id>` and `jig status` say what holds it.

## Editing the roadmap

The file is JSON in jig's folder, records nobody reads by hand, and `roadmap_dumps` makes its text for every command that writes it. `jig roadmap draft` writes a draft of it to edit (`roadmap_draft`), and `roadmap edit` checks the draft and writes it back. Holding an item, or dropping, splitting or joining one it holds, changes the file too. The metarepo's hubnode writes its [roadmap](glossary.md#roadmap) on your yes, with
`python3 .jig/jig.py roadmap draft` and `roadmap edit`. A pararepo asks for a change to its products'
sections by staging a `kind: roadmap` file in the metarepo; in the pararepo those commands refuse
and say so.

Work lives in the repo that builds it. A pararepo's staged files and specs stay in the pararepo,
and the metarepo's roadmap holds their ids. The pararepo asks for a
hold in that same way, naming the item by its id (`jig item id`). `jig roadmap`, in the metarepo or
any pararepo, reads each item's state on its own repo's trunk as it runs, so work that lands in one
repo shows done in all of them. A repo on another flavor of jig isn't read: `ask` runs its
[launcher](interoperability.md#launcher) and takes the state it prints. An item whose repo isn't on this
machine, or gives no answer, reads `not reached`, and whatever waits on it keeps waiting.

A family has one roadmap when its metarepo has one. Where the metarepo has none, each pararepo keeps
its own, as a stand-alone repo does. To bring them together, each pararepo stages its
product and [phases](glossary.md#phase) in the metarepo, and once the metarepo's trunk holds them,
removes its own roadmap file. Its items stay where they are.

## Reading it

`python3 .jig/jig.py roadmap` prints the roadmap's states, and `roadmap show` draws it as a chart, each
scope in the column one past what it waits on. `--product Widget --phase alpha` is what's in Widget
alpha, and `--type`, `--state` and `--owner` narrow it the same way, with or without `show`.

## Commands

- `python3 .jig/jig.py roadmap` prints the [roadmap](glossary.md#roadmap)'s states, each phase with its type (Prototype, Pilot or Production). `--product`, `--phase`, `--type`, `--state` and `--owner` narrow what it prints, each repeatable. `jig roadmap show` prints what they choose as a chart with no dates, each scope one column past what it waits on, one band per phase past 100 columns (`--width`). `--json` prints the records they choose as JSON, each with its key and state, and `--id <id>` only the phase, scope or No phase list named. In a [pararepo](glossary.md#pararepo) whose metarepo has a roadmap it prints that one, and says so when the metarepo isn't on this machine. Each scope lists its entries in order with their states, read on the trunk of the repo whose [item](glossary.md#item) each is, or `not reached` where that repo isn't on this machine, each by its item's name; `--json` gives each its id and `name`. `--draft` and `--edit` change it: a JSON draft, checked and written. Run in the trunk checkout on a trunk with no roadmap, it commits the roadmap's empty structure first, as the other commands that read the roadmap do.
- `python3 .jig/jig.py roadmap hold <phase>/<scope> <entry>…` (or `"No phase"`) adds entries to the end of what a scope or No phase holds, each an item's id, given as the id or the item's file: a staged doc it gives an id if it has none and tracks with `git add -f`, with the folder of attachments beside it when it has one. Holding in a scope an entry No phase holds moves it there (placing it): the No phase record goes, and a wait on the entry follows it as `<phase>/<scope>/<id>`. `roadmap unhold` takes them off and untracks a staged doc, leaving the file. Both stage the change, in the trunk checkout, for you to commit on trunk. In a [pararepo](glossary.md#pararepo) planning from its metarepo, `hold`, `unhold`, `draft` and `edit` refuse: you stage a `kind: roadmap` file in the metarepo.
- `python3 .jig/jig.py roadmap draft` writes this repo's roadmap to a draft outside the tree. `roadmap edit` checks the draft
  and writes it in the trunk checkout, for you to commit on trunk, naming each entry it added to a scope or list or removed from one.
