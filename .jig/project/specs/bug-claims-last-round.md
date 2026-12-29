---
id: 01MB1X6AYSFQXCVFH3G5P7HJMC
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-claims-last-round.md
source: the reviewer of jig-modules, 2026-12-29
---
# The last sentences naming a writer the code doesn't have

Source: the reviewer of `jig-modules`, 2026-12-29, in the review after the job's first Bug. The symptom, as the hubnode's brief put it: "pages still name a writer the code doesn't have".
Bug-for: jig-modules
Bug-go: 2026-12-29 "Go"
Rests on: none

## Why
1. Why do pages still name a writer the code doesn't have? Three sentences the first Bug drafted were checked against one function each, not against the function that does the writing.
2. Why did nobody see it before the review? The drafted text was applied as given, and the first Bug's own check compares words, not code.
3. Why was the README wrong too? The first Bug corrected `docs/` alone, and the README says some of the same things.

## Givens
- [seen] `cmd_reviewed` (`src/jig/reviews/steps.py`) writes the findings to the file `findings_file` names, the branch's newest record to the one `review_marker` names, and every record to `.git/jig/reviewed.log`.
- [seen] `addressed_here` (`src/jig/family/names.py`) looks a name up with `repo_matches`: the listed name, an alias, the checkout's own name or its token. The folder only settles whether the one repo found is this checkout, and `this` or an unlisted repo's own name needs no listed folder.
- [seen] Of the six hook scripts in `plugin/hooks/hooks.json`, `grant-guard.sh` and `session-start.sh` never look for `.git/jig/enabled`.
- [seen] `jig init` in a throwaway repo writes no `.jig/product/ideas/`.
- [seen] `cmd_mark` (`src/jig/jobs/open.py`) commits the board itself.
- [seen] The coordinator skill says the coordinator edits only its own folder, and each member's hubnode lands its part.
- [seen] The feedback skill writes the report to the `feedback/` folder beside the repos list where the jig repo isn't registered.
- [seen] `scripts/build_jig.py` writes `plugin/templates/jig/jig.py` from `src/jig/`.
- [seen] `finish_held` (`src/jig/staging/staging.py`) and `item_split` (`src/jig/staging/items.py`) write the roadmap only for an item it holds.
- [seen] `cmd_update` (`src/jig/update/update.py`) lists the approved moves for a job in a metarepo, and holds them anywhere else while a job is open.
- [seen] Every other sentence the first Bug's fix changed, and the other sentences in `README.md` and `AGENTS.md` that say who writes, decides, reads or runs something, were read against the code and hold, but for the `AGENTS.md` line under Out of scope.

## One layer up
The first Bug's list has the same shape and mostly held: where its text came from the function that writes, it was true. The three that failed came from a note or from a helper beside the writer.

## Correction
A correction: each sentence is dropped, or says what the function that writes does. A sentence that isn't needed is dropped, since each new claim is one more to get wrong.

## Intent
No sentence the job added or changed, and none in `README.md`, names a writer, a reader or a place the code doesn't have.

## The fix
One commit of wording. Line breaks are free; the words are these. A `-` line with no `+` after it is dropped.

`docs/reviews.md`

1. The findings, the newest record and the log are three files (Givens).

```diff
- `review_marker` says where in the clone that record is kept.
```

`docs/family.md`

2. A name is looked up, not a folder (Givens).

```diff
- A message's `to` and a staged file's `target` find a listed repo by its folder alone.
```

`docs/roadmaps.md`

3. Dropping, splitting or joining an item the roadmap doesn't hold leaves the file alone.

```diff
- Holding, dropping, splitting or joining an item changes the file too.
+ Holding an item, or dropping, splitting or joining one it holds, changes the file too.
```

`docs/update.md`

4. The moves wait for open jobs, and in a metarepo a job makes them.

```diff
- it moves each page you approved with `git mv`, points the systems map and the page's other answers at the new path, and drops an approval or a deferral whose finding is gone.
+ it drops an approval or a deferral whose finding is gone, and once no job is open it moves each page you approved with `git mv` and points the systems map and the page's other answers at the new path. In a metarepo a job makes those moves, and update lists them.
```

`README.md`

5. Two hooks need no opt-in.
6. `jig init` writes no ideas.
7. `jig mark` makes the commit.
8. The hubnodes make the change; the coordinator sees it carried out.
9. A report waits beside the repos list where the jig repo isn't registered.
10. `jig.py` under `plugin/` is built from `src/jig/`.

```diff
- All but one of jig's plugin hooks run only in a repo that opted in, with a marker git never clones. The session-start hook only reads and prints one line.
+ All but two of jig's plugin hooks run only in a repo that opted in, with a marker git never clones. The session-start hook only reads and prints one line, and the one before a shell command only refuses a grant you didn't type.
- an empty [roadmap](docs/glossary.md#roadmap), the [ideas](docs/glossary.md#idea) and the product's promises)
+ an empty [roadmap](docs/glossary.md#roadmap) and the product's promises)
- `python3 .jig/jig.py mark greeting gated` and commits `.jig/project/jobs.json` on trunk.
+ `python3 .jig/jig.py mark greeting gated`, which commits `.jig/project/jobs.json` on trunk.
- a coordinator session settles it with each repo's hubnode, then makes it.
+ a coordinator session settles it with each repo's hubnode, then sees it carried out.
- It looks into the cause and stages a report in the jig repo, without patching your copy.
+ It looks into the cause and writes a report, without patching your copy.
- `.jig/` is the installed release, and `plugin/` is the code you edit.
+ `.jig/` is the installed release, and `plugin/` and `src/jig/` are the code you edit.
```

`.jig/project/specs/bug-one-writer-claims.md`

11. Its `+` lines for the four pages above change with them, and so do the notes beside them that say the same.
12. Its Out of scope puts the promises off in prose. The line names the item that holds that work.
13. Its Touches gains `README.md`, whose hooks sentence says what its `docs/hooks.md` fix corrected.

```diff
- Which promises to keep, if any: the owner's choice, landing after this job's review as its own docs commit.
+ Which promises to keep: the item on invariants in `.jig/project/specs/jig-modules.md` (Done when) holds that work, and the owner's choice answers it.
```

## Done when
- [ ] This, run at the repo's root, prints nothing: every text marked `-` above is gone from its file and every one marked `+` is there once. Before the fix it prints all of them. Source: The fix

```sh
python3 - <<'PY'
import re, pathlib
flat = lambda s: re.sub(r"\s+", " ", s)
spec = pathlib.Path(".jig/project/specs/bug-claims-last-round.md").read_text()
for page, block in re.findall(r"^`(\S+\.md)`\n(?:(?!^`).)*?```diff\n(.*?)```", spec, re.M | re.S):
    for sign, text in re.findall(r"^([-+]) (.*)$", block, re.M):
        if flat(pathlib.Path(page).read_text()).count(flat(text)) != (sign == "+"):
            print(page, sign, text)
PY
```

- [ ] The first Bug's text check (`bug-one-writer-claims.md`, Done when) prints nothing. Source: The fix, 11
- [ ] The symptom is gone: each sentence above, and each other sentence `git diff 657feed4..HEAD -- docs README.md AGENTS.md` adds, matches the function that does the writing. Source: the symptom above
- [ ] The fix's commit changes only the files under Touches, and `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes. Source: AGENTS.md

## Out of scope
- `AGENTS.md`, "`.jig/` changes only by `/jig:update`": read as every file there it is false, since jobs write specs and notes there. It is the owner's rule about the installed release, and it was there before this job.
- Code, checks, tests and rules: what each function writes is right today.
- The one promise the owner chose: the item on invariants in `jig-modules.md` (Done when) holds it, and it lands as a commit of its own beside this fix.

## Touches
- `docs/reviews.md`, `docs/family.md`, `docs/roadmaps.md`, `docs/update.md`
- `README.md`
- `.jig/project/specs/bug-one-writer-claims.md`

## Alternatives considered
- Say on `docs/reviews.md` what each of the three files holds — rejected because the page already says what the reviewer records and that the worker can't change it, no page names any of the three, and it is three more claims to keep true — this reason is [seen]
- The drafted sentence for `docs/family.md`, "the repo a name finds is this one only when its listed folder is this checkout" — rejected because `this`, or an unlisted repo's own name, finds this repo with no listed folder — this reason is [seen]
- Fix only the four findings — rejected because seven more sentences are false in the same way, and the next review would find them — this reason is [seen]

## Decisions
- The owner, 2026-12-29, shown the four findings and the fix for each: "Go". `docs/family.md` departs from the wording shown: the sentence is dropped.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
