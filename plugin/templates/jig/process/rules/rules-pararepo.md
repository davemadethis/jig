# Pararepo rules

These are a pararepo's rules. What its metarepo is and holds is in the metarepo's `.jig/process/rules/rules-metarepo.md`.

## Pararepo

A **pararepo** (code, firmware, hardware) reads its metarepo's docs and decisions on the metarepo's trunk, through a gitignored cache (`.jig/process/meta-cache/`) that `jig sync` on its own trunk refreshes. One of the metarepo's three rules binds it:

1. A pararepo writes the metarepo only by branch, via `jig propose`. That `propose/` branch is
   on no job by design, so R2 lets it commit while the metarepo has jobs open; R1 still keeps
   the trunk checkout off it.

What belongs to this product alone is this repo's, not the metarepo's (`rules-metarepo.md`, What
the metarepo holds): its decisions, its terms (a term lives where its code is), its pages, its
queued work, and each contract with an artifact whose files and tests are here, which this repo
leads and the others cite.

One thing is read live instead of from the cache: the roadmap (`rules-roadmap.md`, Roadmap, Products and One reader).
It is the plan, not a claim, so a pararepo planning from it reads the metarepo's trunk as it is. The pararepo's own items stay here, held there by their ids: it holds one
with `jig roadmap hold` in its trunk checkout, the hold going onto its open roadmap proposal, and
its hook tells the metarepo's hubnode of each end (`rules-roadmap.md`, Ends). In a family planned
before ids, the migration is by hand, by the release notes' steps: each pararepo takes the staged
files the metarepo holds under its products into its own staging, each header's `moved-from:`
naming where it was, and writes each a ULID (`jig item id`); the metarepo's trunk holds their ids,
each in its old id's place, before the pararepo commits them. `jig update`'s dry run in each repo
lists what is left.

A pointer is checked from the pararepo's side, in what it caches: `jig sync` and its release report
each one whose file or heading (`§`) the pararepo doesn't have, and P2 asks a commit that leaves one
dangling for what a contract change needs. A pointer is `<repo>/<path>` or `<repo>:<path>`, best
written in backticks (`` `app/docs/ui.md § Build (release)` ``): there the section is the span's
text, matched whole; in prose it is any heading the text after `§` begins with. A section that
starts with a number, `2` or `2.1`, names the heading whose leading number is exactly that: `§ 2` is
`## 2. Motes`, not `### 2.1` or `## 20`, and words after the number aren't compared. Headings are
compared as read, code and emphasis marks dropped. The name folds case (`App/…` is `app/…`); the
path and heading don't. A pointer to a superseded decision record is named with its successor: a record the metarepo deleted is found by the later record whose Replaces names it.

### Moving a claim

A claim found to have one owner moves to it, released or not, in any direction: down from the
metarepo to a pararepo, up from a pararepo to its metarepo, or sideways between two pararepos
of one metarepo. The receiving repo lands the text first, with its moved-from line: down or
sideways through staging (`target: <repo>`, `moved-from: <pointer>`) and a job there, up by a
`propose/` branch in the metarepo. A record lands unnumbered, its date kept, its Touches
`none — moved from <repo>` and its Replaces `nothing`, since its chain stays in the sending repo.
The sending repo then deletes the record or idea, or removes the page or section, with its move
line (`rules-decisions.md`, Moves), in one commit, which the hook refuses until the receiver's
trunk has the moved-from line. Frozen citations of the old path keep
resolving through the line, so nothing released is rewritten. A metarepo pointer to a page or
section a pararepo moved away reads `(moved: <pointer>)` in `jig sync`, the release and P2,
never as missing. The answer is a removal's: the metarepo's rewrite as a pointers proposal
(`jig propose --pointers`), or a buffer claim. `jig sync` names a citation of what moved with its
new home.

`jig move <what> --to <repo> [--as <path>]` does both ends, one step per `--apply`; without it,
it prints each step's state and what the next would write, read from the repos each run. `<what>`
is a record (`D-0012`, its number or its path), an idea (`idea-03`), a page, or `<page> § <heading>`; `--as` is the page's path there (the same path by
default). Step 1 writes `.jig/project/specs/move-<slug>.md` here, the job that removes the claim, its
Touches the moved thing alone (the move line is a changelog append any job may make), and
sends the text with its `moved-from:` pointer by the route for its direction: a file staged with
`target: <repo>` and forwarded down or sideways (a record or idea as `new-<slug>.md`, as it lands);
up, a `propose/<repo>-move-<slug>` branch in
the metarepo whose one commit, the record, idea or page with its moved-from line, the metarepo's hook
judges, recorded as `meta: <meta> proposal <branch>` with the metarepo's own citations of it
listed. Step 2 waits for the receiver's trunk to hold the moved-from line, its record numbered; it
then deletes the record or idea, or removes the page or section, here and writes the move line, staged in the job opened
from the move's spec, in any repo: in a trunk checkout it is refused, naming that job (in a
metarepo, M4). `jig merge` closes the spec as it closes any job's, keeping it in a pararepo while
it names a metarepo branch. The spec's `- move:` and `meta:` lines are the move's record, found
by scanning specs: a withdrawn up proposal is proposed again under the next free name, and down
or sideways, step 1 is done once its spec records the move. What the receiver does with the file
is its owner's: the plan says whether it is still in the receiver's staging, and a drop is the
owner's word, given by deleting the move's spec, after which step 1 sends it again. Sideways from a
pararepo, step 2 also writes, from the metarepo's trunk once the receiver holds the thing, the
metarepo's rewrites of its pointers to the moved thing (by the landed path, a section's with its
heading; every other pointer into that page stays) and its roadmap's
touches naming the page, on `propose/<repo>-move-<slug>-pointers`, recorded as `meta: <meta> pointers <branch>`,
which P2 accepts; with nothing to propose, the spec answers P2 with `meta: none — <meta> names
nothing of <pointer>; it moved to <pointer>`.

A moved page leaves the roadmap as it is: every scope keeps its phase and its product, and every
entry and held doc stays where it is. Only a `touches` naming the page changes, to its new path:
bare where the scope's pages are the receiver's, else as the move's pointer, `<repo>/<path>`,
looked up on that repo's trunk. The metarepo's roadmap changes only by its own merge or a
`propose/` branch: in a pararepo planning from it, step 1's proposal (up) or step 2's pointers
proposal (sideways) re-points this repo's sections; otherwise `jig merge` re-points the roadmap in
the job's merge commit, read from the move lines the merge adds, as it re-points a renamed page.

### Its own and the metarepo's decisions

A superseded entry, and a released section's change lines, are history: their paths aren't pointers,
and this repo's own released lines aren't checked as citations. With a pin, `jig sync` and the release say when
the pinned release has been yanked, with its line.
A citation of an id reads it in either file in the cache, so an idea folded or decided keeps every
citation; `jig sync` reads one decided `<id> (accepted)`.
A pararepo's own record that touches a contract cites its buffer claim or proposal; once the metarepo
accepts it, a new record here supersedes it and points to the metarepo's id without restating it.

### Gates

A pararepo's gates are on only when trunk's `.jig/process/config.json` says `kind: para`, with its `head`, `contract_paths` and, when it consumes an artifact, `pin` (`rules-metarepo.md`, Metarepo; `rules-repos.md`); `jig init --para <metarepo>` writes them and the pararepo's header in `AGENTS.md`, whose lines are jig's (P1).

| Gate | Refuses |
|---|---|
| P1 | an `AGENTS.md` header that differs from what the config generates |
| P2 | a contract-path change (an edit, a delete, or a rename from one) with none of: a claim added in `.jig/project/buffer/` in the same commit, or a spec saying `meta: buffered <row id>`, `meta: <name> proposal <branch>`, `meta: <name> pointers <branch>` or `meta: none — <reason>` (a spec the change touches, or the job's own: the board's `spec`, read as trunk has it, a one-line spec being its own text; in a merge, the one job whose branch tip is what is merged in, or whose own first-parent line holds it, and none for an octopus); the same for a change that deletes or renames a file a cached metarepo pointer names, or the heading its `§` names; a lost file counts even when its heading was already missing. Also, in `.jig/project/buffer/`: a claim missing its template's fields or sections, a status other than `open` or `proposed in <branch>`, a repeated number, a claim edited anywhere but its status line, or one deleted in a commit that changes a contract path or by anything but `jig sync` or a change of mind: a deletion needs the metarepo's trunk to hold a proposal that carried it as it stands (checked against the metarepo's checkout), or an `Answered <id> in <release>: <reason>` line in the commit message naming a release of the metarepo, or a new claim whose `## Replaces` names it |
| P4 | a contract-path change while a file targeting the metarepo is staged |
| P3 | the metarepo's cache (`.jig/process/meta-cache/`) or its checkout committed into the pararepo |

**Reading and pinning.** A pararepo reads its metarepo's decisions and docs on the metarepo's
trunk: `jig sync` on its trunk refills the cache from there and reports a change only when
something this repo cites changed, each decision id, glossary term and entry file it uses that
changed since the last sync, with every file here that uses it; a change it doesn't cite asks
nothing of it. A metarepo release asks nothing of it either: the release's `Works with:` line says
which pararepo versions work with it (`rules-metarepo.md`, Works with).

A pararepo pins a metarepo release only for an artifact it consumes: a file its `contract_paths`
name that the metarepo holds. The metarepo holds no contract with an artifact (`rules-metarepo.md`,
What the metarepo holds), so such a file is one to move to the pararepo that will lead its contract, pinned until it moves. `jig init --para` writes the
latest release as `pin` when one exists, and no pin otherwise; no rule asks for one. A pin names a
release, never `main`, and moves in a commit of its own, `meta: <name> v0.3.0 → v0.4.0`, with the
report `jig sync` prints on its trunk as the body: the files it consumes that changed and the
`**Breaking:**` lines between. `jig sync` and the release print that report only when a newer
release changed a file it consumes. A two-part pin (`v0.3`), from before releases had three parts,
keeps working: it sorts below `v0.3.0`. The pin is the one config key a pararepo's branch may
change, with the header `jig init --para` generates from it (R5).

A metarepo release that changes what a pinned pararepo consumes stages a pin-bump request here (the metarepo's `rules-metarepo.md`, A pin-bump request). A noted request (its job merged without moving the pin) is never dropped: the hubnode specs a job
that moves the pin.

`jig gate` refuses a job whose spec cites a proposal the metarepo's trunk hasn't merged, and one whose
`pointers` branch isn't on the metarepo it names (one merged into its trunk counts), or names
another metarepo; a metarepo it can't reach refuses too.

**Pointers ahead of the metarepo.** `meta: <name> pointers <branch>` (`jig propose --pointers`)
means the metarepo's pointers into this change are being rewritten on that metarepo branch, and
no metarepo claim changes. A job answered that way merges without waiting for the release:
cached pointers dangle against the pending branch until the metarepo's trunk merges it, and
`jig sync` and the release report them meanwhile. A claim change is a buffer claim; a dependency
on a metarepo change is `proposal <branch>`, which the gate waits for. P2 can't tell a pointer move from a claim
change, so review holds a `pointers` spec to this sentence.

**The sync buffer.** A pararepo may work ahead of its metarepo: change what a metarepo claim
describes, as often as testing needs, and commit and push each change. Every such difference
is a claim, one file in `.jig/project/buffer/`, `B-NN-<slug>.md` from jig's claim template
(`.jig/process/templates/buffer.md`): the claim on the metarepo's trunk, what this repo does now, who decided,
and a status, `open` or `proposed in <branch>`. A claim is never edited but on its status line. A
change of mind deletes it and writes a new claim whose `## Replaces` names it. `jig release` in
the pararepo, before its build, puts every claim no proposal carries yet, as it stands, but a
move-in claim (`jig move-in`'s alone), into one metarepo proposal (`jig propose --buffer`, also
run by hand): one branch, a spec here that lists and copies the claims under `## Buffer rows`,
and each claim's status set to `proposed in <branch>`. A claim written after it was proposed goes
again in the next one. When the metarepo's trunk merges a proposal, `jig sync` on the pararepo's
trunk deletes the claims the proposal carried that are unchanged since, in one commit `meta:
<name>: take B1`. Claims written after the proposal stay for the next one. A claim the metarepo
answered by some other change, its proposal never merged, is deleted on the owner's word: `jig
sync --answered B1,B2 --in <release> --reason <text>`, on trunk, naming a release of the
metarepo, deletes each claim and commits it alone,
the message's `Answered <id> in <release>: <reason>` line recording why, refusing while a merge,
cherry-pick, revert or rebase is in progress there. jig checks the release, not the claim: the
reason is the owner's, as `meta: none — <reason>` is. A proposal the metarepo will never release
is withdrawn: `jig propose --withdraw <branch> --reason <text>` rewrites its spec's line to
`meta: <name> withdrawn <branch> — <reason>`. Sync and gate stop waiting on it, it answers no
change, and the claims it carried that are still here go again in the next proposal, a move-in
claim by `jig move-in`. Its branch in the metarepo is the metarepo's to delete. A proposal the
metarepo's trunk already holds can't be withdrawn: sync deletes its claims. One withdrawn and
merged on the metarepo's trunk anyway, sync names, with the `--answered` that deletes its claims
once a release holds it. Sync
names a buffer proposal that carries no open claim as one to withdraw. `jig propose` opens its
branch with a commit of its own, so the metarepo's list of unmerged branches shows it from the
start; sync names a proposal with nothing written past that as empty, with the date it was
proposed.
`jig sync` also names each file here that a metarepo decision cites and `contract_paths`
doesn't cover. A path under a folder counts bare or after this repo's name; a root file every
repo has (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `README.md`, `CHANGELOG.md`) counts only after
this repo's name, since named bare it is about every repo. A decision may cite this repo by name in any case (`App/docs/ui.md`); the path
after it is exact. The line asks: the hubnode puts it to the owner with what the decision says,
and adds the path only if the decision describes something this repo can change there.

**A staged label.** A pararepo's roadmap edit naming a label the metarepo's glossary lacks
stages `label-<term>.md` in the metarepo's `.jig/project/staging/` (`rules-roadmap.md`, Roadmap, Edits): a `kind: doc`
update to `docs/glossary.md`, the metarepo hubnode's, since a new term is. The label is added
by the pararepo's next edit once the term lands. A repo puts an existing term on its own
scopes freely.

**Citing the metarepo.** A pararepo cites the metarepo the way the metarepo points to it:
`<meta>/<path>` (or `<meta>:<path>`), with `§ <section>` for a heading, matched as above. On
every run, `jig sync` and the release name each citation in this repo's tracked files, specs and
ledgers included, whose file or heading the metarepo's trunk doesn't have, and each bare path that
names an entry file there and no file here, as `write it as <meta>/<path>`. A cite of the
metarepo's roadmap (`<meta>/.jig/project/roadmap.json`) is read live, not from the cache.
Handoffs and a buffer proposal's copies of the claims it lists are left out: they cite the
metarepo as it was when they were written. Reported; nothing refuses.
