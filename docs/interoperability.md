# Interoperability

jig comes in flavors: `jig` itself, `cjig` and `fjig`. Each is its own tool in its own repo, and one
owner's repos may run different ones. This page is the contract all of them meet, so that a session
in any repo can find another repo by name, read its state, stage a file there and run its commands,
whichever flavor it runs. What a flavor does inside its own `process/` folder is its own business.
In this page `<dir>` is a repo's dotfolder and `<flavor>` its flavor's name. Where jig's own behavior
falls short of the contract or goes past it, Differences in jig says so.

## Registry

The machine's list of repos is one file, `~/.config/jig/repos.json`, shared by every flavor.
`$JIG_CONFIG` names another file in its place; otherwise `$XDG_CONFIG_HOME`, where set, stands for
`~/.config`.

It maps each repo's name to an entry:

| Key | Value |
|---|---|
| `path` | the repo's checkout, written with `/` on every OS |
| `aliases` | optional: other names the repo answers to |

Every write keeps the keys it doesn't know. An entry holds no flavor, dotfolder, intake or command:
those are read from the repo itself.

A name is looked up as an exact name, then as an exact alias. When neither matches, the lookup fails
and lists the registered names. It never takes a near match for the one meant.

## Dotfolder

A repo's flavor is found by looking at its path, read-only, for `.jig`, `.cjig` and `.fjig`. The one
that holds `process/config.json` is the repo's dotfolder. Two or more are refused, naming them, but the
repo stays in the family their configs name when they agree on it. With
none, the path is no flavor's repo: it is skipped, and that is not a failure. This look is the only
way a dotfolder is found.

## Three folders

A dotfolder holds three folders, and what another repo may read in each is fixed:

| Folder | Holds | Another repo may read |
|---|---|---|
| `<dir>/product/` | what is true of the product | `decisions/`, `ideas/` and, where the repo keeps them, `systems.json`, `exports.json`, `cites.json` and `promises.md` |
| `<dir>/project/` | the work and what comes in | `staging/`, `notes/<slug>.md`, and `documents/<slug>.md` with `documents/documents.json` |
| `<dir>/process/` | the settings and the flavor's own files | `config.json` alone |

Everything else in the three is private to the flavor: no command of another flavor reads it or depends
on where it is. In `project/` that covers its specs, jobs and roadmap. In `process/` it covers every
file but `config.json`: rules, roles, scripts, templates, state and handoffs. A session investigating a
fault in a flavor's tool may read that tool's files.

Beside the three, the dotfolder holds the [launcher](#launcher), and may hold a `.gitignore` and a
`worktrees/` folder that git ignores. A file is read in its folder here and nowhere else.

## Declaration

A repo says what it is in `<dir>/process/config.json`. Four keys are required:

| Key | Value |
|---|---|
| `name` | the repo's name |
| `flavor` | `jig`, `cjig` or `fjig` |
| `version` | the version of the dotfolder's layout |
| `trunk` | the trunk branch's name |

The rest are optional:

| Key | Value |
|---|---|
| `docs_only` | `true` in a repo that holds docs and no code |
| `head` | the registry name of the repo that heads this one's [family](glossary.md#family) |
| `family` | the family's name, in its head only |
| `held` | `true` in a docs-only repo whose text other repos hold at a tag |
| `visibility` | `public` or `private`: who may read the repo |
| `tuneup_snooze_until` | the date until which the repo's tune-up advice stays quiet, as `YYYY-MM-DD`, at most 60 days ahead |
| `firmware` | `true` in a repo that builds firmware |
| `data` | the repo's database settings |

Every writer keeps the keys it doesn't know. `kind`, `type` and `members` are refused.

Of `data`, only `data.schema` is shared between flavors: the name of the database schema. A repo with
a database sets it. A family shares one name, which its head's config gives even when the head has no
database of its own. Any other repo leaves the key out. When a member's head is on the machine, the
commit hook refuses a member that sets a `data.schema` other than its head's, naming both.

What a repo is called follows from these keys. A docs-only repo is a meta, a repo whose head is
docs-only is a para, and any other repo is an ortho. Tools print those names and store them nowhere.

A public repo that another repo ships may carry no config.

## Launcher

A flavor's launcher is `<dir>/<flavor>.py`, as the repo's trunk holds it. One repo runs another's
commands by running that repo's launcher with that repo as the working directory.

A command that asks another repo's launcher for its state sets `JIG_ASKED=1` for it. A launcher started
with that set asks no other launcher: what it would have asked for reads `not reached`. So two repos
that wait on each other never ask in a ring. The rule rests on each launcher handing its environment on
to whatever it runs.

## Staging folder

A file meant for another repo is [staged](glossary.md#staging) there, as
`<dir>/project/staging/<slug>.md`. Its attachments, if it has any, sit beside it in a folder of the
same name, `<slug>/`.

- `hold`, `unhold`, `drop` and `forward` take the file and its folder together.
- `resolve` moves `<slug>/` beside where the file lands, rewrites the file's Markdown links into it,
  and refuses to overwrite anything already there.
- The commit hook refuses a `<slug>/` with no `<slug>.md` beside it.

`stage --to <reponame>` stages across flavors, through the target's launcher. It writes into the
target's staging folder directly only when no launcher can be reached. Every staged item passes a
privacy scan, which says where it found something and never repeats what it found, and then the
target's own check.

## Feedback

A bug in a flavor's own tool, meaning its launcher, rules, hooks or skills, is reported to the repo that
owns the tool, and fixed there. Two slash skills do it:

- `/<flavor>:feedback` runs only when the owner asks. A session that finds such a bug says what broke
  and never starts the skill itself. The skill investigates the tool, stages one report, and leaves the
  repo it ran in as it was, `git status` included.
- `/<flavor>:fix` runs on trunk in the repo that owns the tool, and nowhere else. It checks each claim
  against the tool there, and asks whether the fix would help another repo that uses the feature as the
  flavor's rules describe it. Each report ends as a spec or a drop with its reason shown, or stays
  staged with a note of what is missing to reproduce it. The reporting repo is never edited: it gets
  the fix by its own `update`.

A report is a staged file named `feedback-<date>-<slug>.md`. Its name holds no repo, person or session,
since a spec's `Source:` line quotes it. Where a flavor's own privacy rule allows a repo's name there,
no reader depends on it. Its header holds:

| Key | Value |
|---|---|
| `kind` | `feedback` |
| `change` | `new` |
| `target` | the repo that owns the tool |
| `destination` | a fix in that repo |
| `source` | the date, and that a repo on the flavor sent it |
| `from` | the reporting repo: its name inside the target's family, its privacy token outside it |
| `<flavor>_version` | the first 12 hex digits of `git hash-object` on the tool's launcher, such as `jig_version` |

A reporting repo is in the target's family when both name the same `head`, or when its `head` is the
target. `staging check` refuses a report that lacks `from`, `target` or a `<flavor>_version`, naming
the key, and judges the rest as it does any staged file.

The target is the repo registered under the name or alias of the flavor the reporting repo runs: `jig`,
`cjig` or `fjig`. `--target <reponame>` names another in its place. The report goes into the target's
staging folder, or to the target's own staging command where it has one.

When the target isn't registered, or has no staging folder, the report waits in `feedback/` beside
`repos.json`, never in a temp folder. A missing staging folder is reported and not created. `staging`
in any repo lists what waits there, and `/<flavor>:fix` takes from it the reports whose `target` is its
repo.

`/<flavor>:feedback` also works in a repo of another flavor. It finds the repo's dotfolder and reports on
that flavor's tool, unless `--target` says otherwise.

A flavor may also ship `feedback` as a command. It takes the report on standard input, with
`--slug <slug>`, `--target <reponame>` and `--body-file -`, and does what the skill does.

## Product folder

A repo's `<dir>/product/` may hold two more files another repo can read: the map of its systems and the
list of its exports. A flavor need not keep either.

**The systems map** is `<dir>/product/systems.json`. Its `systems` maps each system's name to an entry
with at least `page`, `code` and `tests`, and maybe `depends`, the systems whose change can break this
one. Any key but these and the four below is the flavor's own. A reader of another repo's map ignores the keys it doesn't
know, never fails on one, and never writes the map.

Four keys mean the same in every flavor that has them. A flavor may leave out any of them:

| Key | Shape | Meaning |
|---|---|---|
| `layers` | in the map, an object from each layer's name to its `allow_depends`, a list of layer names, and optionally `pure` (`true`) and `default_check` (as `check`) | the layers the repo sorts its systems into, and which others each may import from: only those it lists, and always itself. The systems of a `pure` layer import nothing that does I/O, uses the network or reads the clock |
| `layer` | on a system, the name of one layer in `layers` | the system's `depends` names systems of its own layer or of one that layer allows |
| `check` | on a system, a command, or `{"cmd": <command>, "timeout": <seconds>}` | the command that verifies the system, run from the repo's root; without one, its layer's `default_check` is |
| `frozen` | on a system, `true` | a change to the system's code is refused unless the owner's waiver is recorded for the job |

**The export list** is `<dir>/product/exports.json`, the one list of what the repo exports. A repo
without the file exports nothing. Its `exports` maps each export's name to an entry:

| Key | Value |
|---|---|
| `target` | the registry name of the repo that receives the export |
| `visibility` | `public` or `private`, the same as the target's |
| `root` | optional: the one folder the export is taken from |
| `systems`, `paths` | what is exported, as names from the systems map, as globs, or both |
| `private` | optional: globs of what is kept out |
| `allow` | optional: globs, each with the kinds of finding its files may hold |
| `standalone_check` | optional: the command that builds and tests the export on its own |
| `forbid_patterns` | optional: regular expressions no exported file's text may match |

A flavor that exports offers `export --check --json`. It exits 0 only when every export is `ok`, and
prints:

```json
{"exports": [{"name": "…", "visibility": "…", "target": "…", "ok": false,
              "findings": [{"file": "…", "line": 1, "rule": "…"}]}]}
```

`line` is 0 for a finding about a whole file. `file` is empty for a finding about no file.
A check that can't run at all exits non-zero and may print no JSON. `rule` names the kind of finding and never repeats the
text found. A tool that judges a repo's exports
reads this result, and no file of the flavor's export code.

What a repo relies on in another repo's text is in neither file: it is a row in [Cites](#cites), and
`links` reports on it ([Links](#links)).

A flavor's names for its layers, its kinds of project, its words for hardware and what a frozen system
is in a given project are outside this contract, and no reader depends on them.

## Cites

A repo that relies on text in another repo says so in `<dir>/product/cites.json`, a list with one row
for each cited file or section:

| Key | Value |
|---|---|
| `cite` | `<repo>/<path>`, with `#<heading>` after it for one section of a Markdown file |
| `hash` | the SHA-256 of the cited text as last read |
| `at` | the cited repo's commit it was read at |
| `guards` | optional: globs of the citing repo's files that implement the text |
| `hold` | optional: a tag of the cited repo |

`<repo>` is the cited repo's registry name. A section runs from its heading to the next heading of its
level or higher. A row with `hold` is read at that tag, and any other at the cited repo's trunk. Each
row is in one state:

| State | When |
|---|---|
| `ok` | the text is as it was last read |
| `changed` | the text's hash isn't the row's |
| `missing` | the file, the heading or the tag isn't there |
| `behind` | the row is held, and the text differs at a newer tag |
| `not reached` | the cited repo isn't on this machine |

`cites` lists the rows that aren't `ok`. `cites path <cite>` prints the path of a copy of a held row's
file, as it is at the tag.

A repo pins this contract the same way: a row whose `cite` is `jig/docs/interoperability.md` and whose
`hold` is one of jig's release tags.

## Waits

An item, a staged file or a spec, waits on another repo's item by naming it in its `after:` header as
`<repo>:<item id>`, with a colon. The wait ends when that item is done on its own repo's trunk. Until
then `open` refuses the waiting spec. When the other repo isn't on this machine the wait can't be read,
so `open` refuses, naming that repo as not reached.

## Moves

A move from one repo to another is two specs:

- The receiver's says what lands there. It is staged there with an `id` and the header
  `moved-from: <sender>`.
- The sender's says what is deleted. It waits on the receiver's, with `after: <receiver>:<item id>`.

`staging check` refuses the receiver's half while the sender holds no item waiting on its `id`. When the
sender isn't on this machine, it warns and passes.

## Links

`links` prints what ties the repo to others and isn't settled: cited text to read again, waits with the
state of both ends, the waits and cites other repos have on this one, and moves left half done. It
refuses nothing.

It reaches every repo on the machine that names the same `head` as a repo it reached, so a run in a
family's head finds members nothing else names. A named repo that isn't on the machine is listed once,
as not reached.

## Docs boundary

`docs/` holds product documentation only: a system's page, a guide the systems map registers,
`docs/glossary.md`, the files in a `datasheets/` folder, and pages in a layer or genre folder.

What a session writes for the owner goes elsewhere:

- a note, in `<dir>/project/notes/<slug>.md`;
- a report, in `<dir>/project/documents/<slug>.md`, or in `<slug>/` there with its data. The
  `documents.json` beside them records where each report's parts went.

The commit hook refuses a new `.md` under `docs/` that nothing in the systems map accounts for. A
layer or genre folder is a namespace, so a page in one isn't a stray. The hook also refuses a new
`.md` at the repo's root that is neither mapped nor on the root allowlist.

## Read-only JSON

`rig --json`, `status --json`, `roadmap --json` and `next --json` each carry the `interop-v1`
envelope beside the command's own fields:

| Field | Holds |
|---|---|
| `interop_version` | `1` |
| `flavor` | the repo's flavor |
| `repo` | the repo's name |
| `open_jobs` | its open jobs, a list of `{"job", "state", "spec"}` |
| `waves` | its waves |
| `notes` | its notes for the owner |
| `documents` | its reports |

`roadmap --json` also carries:

- each scope's items, in order, under `entries`, each with its state;
- `items`: the repo's own items and no other's, ended ones too, as `{"<id>": {"name", "state"}}`. The
  state is one of `staged`, `specced`, `under way`, `done`, `cancelled` and `unknown`;
- `waits`: each wait on another repo's item, a list of `{"from", "target", "target_state"}`, where `from`
  is the waiting item's id and `target` is `<repo>:<item id>`;
- `cites`: each row of `cites.json`, a list of `{"cite", "state"}`.

A family's roadmap is its docs-only head's. Each entry's state is asked, when the roadmap is shown, of
the member that holds the item, on this machine, and is the state on that member's trunk. A member of
another flavor is asked through its launcher, with `roadmap --json`, and its files are never read for
it. Asking is the only way an item's end reaches the head. An entry whose member isn't on the machine reads `not reached`.

A repo of another flavor is asked once in a command, and for 30 seconds at most. When it gives no
answer, or one without `items`, its items read `not reached` and the command says why. There is no
second way to its state.

These four only read. With `--json` they print JSON whatever the repo lacks. A change to another repo goes through `delegate <reponame> -- <args…>`, which
runs that repo's launcher, so its own hooks judge the change.

## Command surface

Each command and flag has one name and no alias. The commands are:

| Command | Flags and action words |
|---|---|
| `rig`, `status`, `roadmap`, `next` | `--json` |
| `repos` | |
| `staging` | `list`, `check`, `resolve`, `forward`, `drop` |
| `stage` | `--to <reponame>` |
| `cites` | `path <cite>` |
| `links` | |
| `delegate` | `<reponame> -- <args…>` |
| `open`, `reviewed`, `handoff`, `gate`, `merge` | |
| `check` | `--full`, the complete level |
| `decision` | |
| `survey` | `--json` |
| `update` | |

The slash skills are `/<flavor>:rig`, `decide`, `walkthrough`, `usher`, `hubnode`, `stage`, `worker`,
`reviewer`, `investigator`, `init`, `feedback` and `fix`. Every flavor ships them all. A flavor that
calls one of these commands or skills something else renames it.

`sync` is outside the surface. Bringing trunk into a job's branch is a step of that job, inside one
repo.

`/<flavor>:rig`, `/<flavor>:decide` and `/<flavor>:stage` also work in a repo of another flavor. They
find its dotfolder and dispatch to its launcher.

`/<flavor>:decide` and `decision` are two things. The skill draws one card of the owner's open and
held decisions. A decision card is drawn only when the owner calls a command that draws it, never by a session
on its own. The command only reads: it prints a decision record or an idea, and its history.

`/<flavor>:walkthrough` runs only when the owner types it, and a session never starts it. It takes
the last list of steps the session gave the owner and shows one step a turn, with two answers:

- `Done, next step` brings the next step. It is never the owner's word for a merge, push, release,
  publish, drop or config change.
- `It didn't work` asks what happened, in plain text with no buttons or panel, unless the owner has
  already said. The steps left are then revised.

The skill itself changes nothing in the repo.

`/<flavor>:usher` guides the owner through bringing a repo in line with a template repo they keep, all
of it or only the parts they choose. It reads `usher.json`, beside `repos.json`, with the keys
`template` and `secrets_cli`. Writing that file keeps the keys the writer doesn't know, and leaves
`repos.json` and every repo's config as they are.

## Differences in jig

jig meets the contract except for these points.

- **Registry.** A lookup also finds a repo by its privacy [token](glossary.md#token). jig also writes a [designer](glossary.md#designer)'s folder
  into an entry, as `designer` and `product_designers`.
- **Dotfolder.** jig looks for all three to read a repo's config: its name, its trunk, its `head`,
  its family's name and its `data.schema`. Of a repo on another flavor it also reads `cites.json` and the
  staging folder, and asks the launcher for the rest. It refuses to
  forward a staged file to a repo without one. So a member whose head runs another flavor plans from its
  own roadmap. `jig repos` lists a repo with no dotfolder as an ortho.
- **Declaration.** `jig repos add` refuses a repo whose config lacks one of the four required keys, or can't be read. The
  list marks such a repo, and no other command stops for it: the commit hook doesn't ask for the
  four. jig never writes `tuneup_snooze_until`. The hook
  refuses a snooze that is no date or more than 60 days ahead. jig requires `visibility`, refuses a
  key under `data` that isn't one of its own, and has further keys of its own.
  A repo whose head isn't on the machine is called a para, whatever its head is.
- **Launcher.** The hooks run trunk's copy of `jig.py`. A command typed in a checkout runs the copy
  that checkout holds.
- **Staging folder.** jig has no `stage` command. `jig staging resolve` forwards a file whose target
  is another repo, by moving it there: it runs neither a privacy scan nor the target's check. Its
  privacy scan runs at commit and at push. It refuses text only where anyone can read the repo's
  remote, and it prints the text it found. The hook refuses an orphan folder on trunk, for the files
  git tracks. `hold` and `unhold` are action words of `jig roadmap`.
- **Feedback.** jig has no `feedback` command. `/jig:feedback` writes into the target's staging folder
  itself, never through the target's staging command, so neither a privacy scan nor the target's
  check runs. `jig staging check` refuses a report whose target isn't
  registered, as it does any staged file, so a report waiting in `feedback/` for that reason is listed
  but doesn't pass it.
- **Product folder.** Of the four keys, jig has only `frozen`, which covers a system's subsystems too. The
  commit hook refuses a key it doesn't know in the repo's own map, `layers`, `layer` and `check`
  included. No jig command reads another repo's map.
- **Cites.** `jig cites stamp <cite>` writes a row's `hash` and `at`. It also writes `guarded`, the blob
  id of each file under the row's `guards`, and jig refuses a row with any other key. `behind` counts
  release tags only. A heading that is in the file more than once is `missing`.
- **Waits, moves and links.** A wait on an item the other repo never had reads `not found`. A move left
  half done isn't listed when the repo it lands in runs another flavor, since no answer says where an item
  was moved from. `jig rig` and `jig status` open with the count of what `jig links` prints, but they ask a
  repo of another flavor only when something read here ties it to this one, and with the count say how
  many they didn't ask.
  `jig links` prints this repo's own ties. `jig links --all` prints those of every repo it reaches.
- **Docs boundary.** The commit hook refuses neither kind of stray. `jig survey` lists them.
- **Read-only JSON.** `waves` lists the roadmap scopes whose specs could start on one yes. `jig roadmap
  --json --id <id>` prints the records named and nothing else. A member that
  jig itself runs is read on its trunk, not asked.
- **Command surface.** jig has no `delegate` or `check`. The complete check is the
  repo's own check script, run with `--full`. `jig staging` with no action word is the list, and
  `forward` is part of `resolve`. The three skills don't dispatch to another flavor's launcher. One
  decision card is drawn without a command: a grant's run card, when the owner asks for a grant in plain words
  or jig refuses the line they typed for one. jig also has commands and skills the surface doesn't list.

## Invariants

- A registry write keeps the keys it doesn't know — another flavor may have written them; held by the `repos` smoke section.
- A member that sets `data.schema` gives its head's — a family's repos share one database schema; held by the `data` smoke section.
- A trunk config that holds `kind`, `type` or `members` stops every commit but its own fix, and every push, release and export — jig can't tell from it what the repo may hold or send out; held by the `export` smoke section.
- A staged file and its attachments leave together — a folder left behind has no owner; held by the `staging` smoke section.
