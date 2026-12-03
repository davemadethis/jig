# jig-0.19.0-upgrade: move the jig repo itself to jig 0.19.0

Source: jig's 0.19.0 rollout / 2026-12-02 / the owner; unreviewed (staged as jig-0.19.0-upgrade.md)

Source: the owner, 2026-12-02: "update the staged update specs with all the other repos that you had written for 0.18." jig was named in the list that followed.
Source: the owner, 2026-11-26: "Each hubnode should also commit and push before running the spec, and remember that point so that it can rollback if needed, and that rollback point will be recorded into its spec before the job opens and must be recorded in the handoff when it finishes."
Source: the owner, 2026-12-02: "decide jig's roadmap change when jig upgrades".

Rollback: main at eb12c0294eecbf0d33487f73c33e84f673900015, pushed to origin on 2026-12-02

## Intent
The jig repo is a stand-alone repo (`ortho`) that runs jig on itself. When this is done its own `.jig/` runs the
released 0.19.0. The product in `plugin/` doesn't change. jig 1.0.0 will update only from 0.19.0.

## What we know
From a trial run on 2026-12-02, in a throwaway copy of trunk at `dc08673`, with 0.19.0's code. **Look again in step 3: trunk has moved.**

- `.jig/` is on 0.17.1's layout, stamp 14. Later on 2026-12-02 two jobs were open, each with its own folder. The update refuses while one is.
- 0.19.0 is out: the tag is `v0.19.0`.
- The staged files that were set aside for the release are back in `.jig/staging/`. Their copies are still in `.git/jig/staging-hold-0.19.0/`.
- The log holds release notes and no decisions, and the ideas file holds no ideas. So the update writes `CHANGELOG.md` and no records.
- `.jig/ledgers/deferred.md` moves whole to `.jig/process/deferred/before-records.md`.
- The config's `queue` key (its width and the GitHub overflow) is dropped. The machine's queue lives in `~/.config/jig/queue.json` now.
- `.jig/docmap.json` goes. `.jig/systems.json` is kept and moves.
- **The roadmap changes shape.** Each scope's text becomes a tracked staged file it holds: `roadmap-1-0-0-build.md`, `roadmap-1-0-0-build-any-order.md` and `roadmap-1-0-0-release-1-0.md`. `1.0.0/release-0-19` holds the specs that name it. Each scope's text already lists the staged files it means to hold, so the owner may want those held in place of the new files. The owner decides this in step 5, when the plan is on screen, and not before.
- Warnings about `plugin/`, `tests/` and `docs/` naming old paths are not mistakes: the product still reads old layouts, and the docs teach the paths. **Change none of them here.** That code goes in a later release.

## Only the owner can
- Start `/jig:update` (Claude can't start it), and install the 0.19.0 plugin.
- Say yes to each push, `--apply`, merge, and removal.
- Decide the roadmap's change **in step 5**, from the plan shown then. No scope changes without a mark on that exact change.
- Answer each finding the update lists.

## Steps
Run these in order, on trunk, in the main checkout. First, in each shell, set `JIG` to the **released** copy. In this repo
that is `plugin/` at the tag. Use a checkout outside the repo's tree, so later edits can't change it:

```sh
git worktree list
git archive --prefix=jig-0.19.0/ v0.19.0 plugin | tar -x -C "${TMPDIR:-/tmp}"
JIG="${TMPDIR:-/tmp}/jig-0.19.0/plugin/templates/jig/jig.py"
grep '"version"' "$(dirname "$JIG")/../../.claude-plugin/plugin.json"
```

It must say `0.19.0`.

### 1. Finish what is open
- The release is out: `gh release view v0.19.0 --repo davemadethis/jig` shows it, and, on the owner's word to push, `git status -sb` shows `main` level with origin, with nothing changed.
- Check each staged file is in `.jig/staging/`. A file that differs from its held copy was changed since on purpose: keep the one in `.jig/staging/`.
- Every open job is merged, or closed on the owner's word, and its folder removed. `python3 .jig/jig.py status` shows none. Specs left in `.jig/specs/` move with the update.
- `python3 "$JIG" update` prints no line that starts with `refused`.

### 2. Save a point to go back to
```sh
python3 .jig/jig.py staging resolve jig-0.19.0-upgrade.md
git add .jig/specs/jig-0.19.0-upgrade.md && git commit -m "TOOL: spec jig-0.19.0-upgrade"
git rev-parse HEAD
```
- On the owner's word: `git push origin main`. The marketplace serves `./plugin` from main, so check `git diff v0.19.0..HEAD -- plugin .claude-plugin` is empty first.
- Write `Rollback: main at <full sha>, pushed to origin on <date>` above. Commit only that line and push again, on the same word. Nothing below runs before that push.
- Put the same line in the session's memory.
- Copy the files git doesn't hold:
```sh
mkdir -p .git/jig/update-0.19.0-backup
for d in staging inbox; do [ -d .jig/$d ] && cp -Rp .jig/$d .git/jig/update-0.19.0-backup/; done
```

### 3. Check the plan
- Read `dist/notes-0.19.0.md` and `plugin/skills/update/SKILL.md`, and read this project's memory list as that skill says.
- Run `python3 "$JIG" update`. It only shows the plan.
- Under `## Process check`, write one line per step: agree, or what you would change and why. A change goes to the owner. Quote the answer and commit it.

### 4. First run: install the checker
1. `python3 "$JIG" update` should list `.jig/jig.py` alone.
2. On a yes: `python3 "$JIG" update --apply`.
3. `git commit -m "TOOL: jig update to 0.19.0, run 1: the checker"`. Write down its sha.

### 5. Second run: convert everything
1. `python3 "$JIG" update`. Show the owner the whole plan. Say each removal out loud. **Show the roadmap's change by itself, and take the owner's decision on it now**: the new files, or the staged files each scope already lists. Quote it in `## Process check`.
2. Ask about each finding by its id, one answer each. Keep the answers for point 7. The many `docs/` lines that name `.jig/` paths are the product's own words: an `exception`, "the product itself reads it", fits if the owner agrees.
3. On a yes: `python3 "$JIG" update --apply`. It commits nothing.
4. Before you commit, in the same change, each on the owner's yes:
   - `AGENTS.md`: `check:`, `setup:`, `derive:`, the spec path, `.jig/config.json`, `.jig/rules/` and the release line name old paths. Give each its new path: `.jig/process/scripts/`, `.jig/project/specs/`, `.jig/process/config.json`, `.jig/process/rules/`. The update leaves lines that aren't jig's exact words.
   - `.jig/process/scripts/release.sh` and `publish.sh` reach the repo's root: each should start with `cd "$(git -C "$(dirname "$0")" rev-parse --show-toplevel)"`.
   - the roadmap, as the owner decided in point 1.
5. `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes.
6. `git commit -m "TOOL: jig update to 0.19.0, run 2: the layout and the records"`. Write down its sha. Never use `--no-verify`.
7. Write the answers as `findings` in `.jig/process/config.json`, commit, and run `python3 "$JIG" update` until it says `up to date`.
8. Run `python3 "$JIG" update --merge-log`, `--glossary` and `--sweep`, one at a time, without `--apply`. Settle what they list.

### 6. Rollout and follow-up
- Open a job only if something is left outside `.jig/` and `AGENTS.md`: `python3 .jig/jig.py open jig-0.19.0-upgrade --spec .jig/project/specs/jig-0.19.0-upgrade.md --shares <the files>`. Else record the work in a handoff note as the hubnode does for trunk work.
- Add this repo's row (layout 18) to the rollout table.
- Delete `.git/jig/staging-hold-0.19.0/` only on the owner's word, once each file is in staging, resolved or dropped.

## Process check
- Step 1: agree. Nothing was open, and the plan refused nothing.
- Step 2: agree but for the empty `plugin/` diff against the tag: the Windows fix was already on main and pushed, so that check was dropped, as the owner was told.
- Steps 3 to 5: both runs were first made in a throwaway copy, commits included. The installed plugin's `jig.py` is the tag's, byte for byte.
- The owner, 2026-12-02, on the update: "push the rollback point and apply both runs".
- The owner, on the roadmap: "roadmap A now, then B after the privacy scrub". A is jig's own files, one for each open scope. B is the staged files each scope lists.
- The owner, on AGENTS.md: "fix the paths and keep the wording". Lines 14, 20 and 25 had their paths fixed. The update fixed 15, 16 and 26.
- Run 1: ef448e5. Run 2: a866d10. Run 2 was committed with no `--no-verify`.
- No finding has an id, so `findings` holds none.

## Done when
- [ ] The `Rollback:` line was committed and pushed before run 1.
- [ ] `python3 "$JIG" update` says `up to date`, and `cmp .jig/jig.py "$JIG"` prints nothing.
- [ ] `python3 -c 'import json;c=json.load(open(".jig/process/config.json"));print(c["version"],c["kind"],"queue" in c)'` prints `18 ortho False`.
- [ ] `ls .jig/config.json .jig/jobs.json .jig/decisions.md .jig/process/docmap.json .jig/process/ledgers 2>/dev/null` prints nothing, and neither does `find .jig/product -maxdepth 1 -name '*.md'`.
- [ ] `CHANGELOG.md` holds every release the old log had, and `.jig/process/systems.json` holds every system it had.
- [ ] `python3 .jig/jig.py roadmap show` prints what the owner decided in step 5, quoted in `## Process check`.
- [ ] Every file in the staging hold is in `.jig/project/staging/`, or was resolved or dropped since.
- [ ] `git diff <Rollback sha>..HEAD -- plugin tests` is empty.
- [ ] `python3 .jig/jig.py check` says ok and the quick check passes. `bash .jig/process/scripts/release.sh` is **not** run as a test: it builds a release.
- [ ] The handoff note carries the `Rollback:` line and both update shas.

## Rollback
Only on the owner's word:
```sh
git reset --hard <the Rollback sha>
python3 .jig/jig.py install-hooks
for d in staging inbox; do [ -d .git/jig/update-0.19.0-backup/$d ] && mkdir -p .jig/$d && cp -Rp .git/jig/update-0.19.0-backup/$d/. .jig/$d/; done
```
Once the backup is back, delete the left-over `.jig/product/`, `.jig/project/` and `.jig/process/`.
Then `git push --force-with-lease origin main`, on the owner's word. This must not move or delete the tag `v0.19.0`.

## Not tested
- `--apply` was never run, here or in a copy. Nor was either commit, so a hook may still refuse one.
- The held staged files under the new checker: some have destinations at old paths.
- The roadmap conversion's result. The dry run only names the files.
- The counts and file names here: trunk has moved since the trial.

## Out of scope
- The product's support for old layouts: a later release removes it.
- Settling the old deferred findings: the next release's retro.
- Other repos. Each has its own spec.

## Touches
- `.jig/**`, `AGENTS.md`, `CHANGELOG.md` (on trunk, by the update and the fixes beside it)

## Alternatives considered
- Run from `plugin/` on trunk: rejected, because trunk may have moved past the release by then [seen: trunk and the plugin are one tree].
- One run in place of two: rejected, because trunk's old checker refuses the moves [seen: jig.py `checker_first`].

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
