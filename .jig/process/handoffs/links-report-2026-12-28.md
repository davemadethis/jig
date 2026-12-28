# Handoff: links-report

Commit: 6fc6ca79fb9e9a77fdf131b2f5bd3b699432bd4e
Date: 2026-12-28
Spec: .jig/project/specs/links-report.md
Id: 01MAK8E1Y5D029E81WESM3CTGW
Id: 01MAT29ZZ9SZG9JGQHMFNRHY0J
Deferred: .jig/process/deferred/links-report.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
`jig links` prints what ties a repo to others and isn't settled: cited text either side hasn't re-read,
waits on another repo's item with both states, rings of waits, waits on an item its repo doesn't have,
moves left half done, one item in two repos, and a roadmap entry in none. Then the scopes other repos wait
on, and the repos not on this machine. `--all` lists the same for every repo tied to this one, `--json`
prints it as JSON. `jig rig` and `jig status` open with its count, and print no line at zero. It refuses
nothing.

A wait's far state is the one `jig open` reads (`bug-links-item-place.md`, the spec for the third blocking
review). To ask that from another repo, `Family` reads the root it is given.

Interpreted: links are followed both ways, so `--all` always holds what no flag prints.
Interpreted: `--json` is on `jig links` and `jig rig`. In rig's JSON and text one `links` key and section
replaces `cites`; `jig status` has no `--json`.
Interpreted: a wait on a repo that isn't on this machine prints under Waits as `(not reached)` and is
counted, and so does a bare id no reached repo has. "Waits on nothing" is only for a `<repo>:<item id>`
whose repo is here without the item (accepted by the hubnode, which is telling the owner).
Interpreted: a `<repo>:<item id>` wait frees only when the item is done there; one dropped, or split with a
piece dropped, still holds (as `moves-by-hand` has it).
Interpreted: the `after` of a scope or phase in a shared roadmap isn't listed; `jig roadmap` prints it.
Interpreted: two checkouts of one repo aren't handled, as `jig repos add` refuses the second.

What it costs, for one `jig status` in git starts / file versions read from git:

| Repo | Before (1423753c) | 79e7fea3 | 42f70192 | 9c074825 |
|---|---|---|---|---|
| One with 27 listed repos | 132 / 0 | not counted | 249 / 911 | 241 / 331 |
| A clone whose roadmap has 110 entries | 56 / 0 | 719 / 618 | 70 / 618 | 69 / 618 |

About 110 of the added starts with 27 listed repos stay: each listed repo's items and cites are read to
learn whether it names this one, about four a repo. A state is read only for an item waiting on another
repo or in a ring that crosses repos. Finding ids by one `git grep` instead was left out.

`jig links` itself, in git starts, 98e77047 → 566be81a: with no wait between repos anywhere in the family,
35 → 36, 33 → 34 and 32 → 32. With one wait between members, 51 → 66 in the member that waits, 41 → 63 in
one that doesn't, 39 → 69 in the head; the same with 13 waiting specs as with one.

For the repo jig runs in, `Family` is unchanged: every attribute was the same, old against new, in 22 real
jig repos (none in a family) and 21 throwaway ones (heads, members and stand-alone).

## Done-when evidence
The first seven are cases of smoke `links`, 26 PASS on 6fc6ca79.
- A changed cited file lists in the citing repo and in the cited one; after a re-stamp both list nothing: PASS.
- A wait on another repo's item prints in both with both states: PASS.
- A ring of two waits is reported by `--all` in either repo: PASS; also when one item has a second copy: PASS.
- A `moved-from:` item done with the sender's waiting item not started is a move left half done, and an
  ordinary wait whose other end is done is not reported: PASS.
- An id in both repos, and a roadmap entry whose id is in neither, are reported: PASS.
- A repo a wait names that isn't here is listed as not reached once, and its wait has that state: PASS.
- rig and status open with the count and print no line at zero; `jig rig --json` carries the list: PASS.
- One function: a plain search finds one `def cites_report`, called by `jig cites` and by `links_report`.
- `docs/commands.md` has its line and rows. The row for `marketing/FEATURES.md`, which git ignores, went to
  the hubnode.

`bug-links-item-place.md`:
- The symptom, one and two forwards with the last receiver off the machine: PASS.
- `jig links --json` against `jig open --dry-run`, with every repo here and with one off: PASS, waits on
  phases included. The reviewer compared 91 waits a repo; the only differences were waits inside one repo.
- Git starts are the same with six specs waiting on one item as with one: PASS. With no wait on another
  repo in the family, at most one more than at 98e77047: the figures under Built. Where another member
  waits, it is more: a deferred row.
- No `forwarded_items` in `RepoLinks` or `links_report`; together they are 235 lines, as at 98e77047 by the
  same count.
- Links in `rules-roadmap.md` says whose reading the state is.

Sections run through `jig queue`:
- On 6fc6ca79, the synced commit: `links` (26), `slash_names` and `help` PASS, `check.sh` rc=0.
- On 9c074825: `repo_waits`, `cites`, `rig`, `rig_batch`, `rig_speed`, `family_items`, `next`, `waiting`,
  `roadmap`, `roadmap_edit`, `family`, `metarepo`, `pararepo`, `items`, `wave`, `close`, `kinds`, `help`,
  `staging`, `families`, `stored_paths` PASS. Since then `jig.py` changed in one condition of `RepoLinks.waits`.
- Not run: the full suite.

Changed tests:
- `cites`: the case on rig's report reads the `links` key and section instead of `cites`. Source: the
  spec's Decisions, "One command, this repo by default, one flag to widen, the count opening rig and status".
- `links`: three cases this job had added changed with the bug spec: a wait naming a repo off the machine,
  an item forwarded to one, and the family's head off it. Each asserted no open link and now asserts one
  wait, `(not reached)`. Source: the hubnode's yes to that spec's two printed changes, kept in its Decisions.

## Review
Round 1, review-work 1423753c..79e7fea3: 3 blocking (the log read again for each closed entry; a wait not
written `<repo>:<id>` missed; a staged item called missing), fixed. taken: 1 should-fix, 1 optional; deferred: 0.
Round 2, review-change 79e7fea3..42f70192: 1 blocking (the wrong repo named for a forwarded item), fixed.
taken: 2 should-fix, 1 optional; deferred: 1.
Round 3, review-change 42f70192..98e77047: 1 blocking (a wait on the forwarder dropped when the receiver
isn't here), fixed. taken: 2 should-fix, 0 optional; deferred: 0. The third blocking review: the investigator wrote
`bug-links-item-place.md`, and the fix is 9c074825.
Round 4, review-change 98e77047..566be81a: 1 blocking (a phase of ticked checks alone called not done).
taken: 0; deferred: 2. The job stopped there, and the owner chose, 2026-12-26: "fix the links-report
condition, then one review of it".
Round 5, review-change 566be81a..2285a808: 0 blocking. taken: 0; deferred: 1.

6fc6ca79, the sync with main, was not reviewed: its review was waived, under the owner's standing rule for
docs-only changes. Only `CHANGELOG.md` was resolved by hand: git had put this job's line inside v0.24.0's
section, and it went under Unreleased, Added, its words unchanged. `git diff main -- CHANGELOG.md` shows that
line and its heading. What each sentence states:
- "`jig links`: what ties a repo to others and isn't settled, …": `links_report`, jig.py:18374.
- "`--all` covers every repo tied to this one.": the same, its `every`.
- "`jig rig` and `jig status` open with its count.": `links_line`, jig.py:18467, called at 1939 and 18992.

## Fold-in
- [x] docs/commands.md — updated: the `links` line and its three inventory rows, and what `jig status` prints first   (4 files)
- [x] docs/data.md — no change because it describes the data module, and names neither the report nor what rig prints   (1 file)
- [x] docs/hooks.md — no change because its cites sentence is about the hook's check on a row's guards, which is as it was   (1 file)
- [x] docs/interoperability.md — no change because it says `jig rig --json` prints jig's own fields and names none of them   (2 files)
- [x] docs/jobs.md — no change because it describes jobs and what a re-stamp needs, and says nothing about the report   (2 files)
- [x] docs/metarepos.md — updated: `jig status` prints the family's line, no longer first   (2 files)
- [x] docs/records.md — no change because what it says of rig (notes) and of the release's refusal on cites rows is as it was   (3 files)
- [x] docs/workflows.md — updated: the family's line is one `jig status` and `jig rig` print, no longer first   (4 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: the `links` part, its count in rig and status, and `Family` reading the root it is given.
- `rules-roadmap.md`: Links. `rules-docs.md`: the cited repo is told too. `rules-repos.md`: what status and rig print first.
- The rig, hubnode and subnode skills: the Links section, and what `jig status` prints first.
- `docs/commands.md`, `docs/metarepos.md`, `docs/workflows.md`: the command, and the same.
- `CHANGELOG.md`: a line under Unreleased, Added.
- `tests/smoke.sh`: the `links` section and the one `cites` case.

## Test by hand
In a repo with a spec whose `after:` names another repo's unfinished item, run `jig status`, then `jig links`
there and in the other repo: both print the wait with both states. Finish the item, and both lines go.

## Left
Nothing on this job. At the merge the hubnode adds `links` to the `metarepos` system's tests in
`.jig/process/systems.json`, beside `cites`, which only main changes.
