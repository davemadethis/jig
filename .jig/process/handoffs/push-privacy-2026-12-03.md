# Handoff: push-privacy

Commit: 23c3eb01e0a5ae7eaaa8175677877c121c72fe34
Date: 2026-12-03
Spec: .jig/project/specs/push-privacy.md
Id: 01MA26XHYN5V8D1AP84FFNMVHY
Scope: 1.0.0/privacy
Source: jig hubnode session / 2026-12-02 / the owner (owner) (staged as push-privacy.md)
Deferred: .jig/process/deferred/push-privacy.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at high
Review-change: tier and effort not recorded
Review-change ran: no review: docs-only change, waived by the owner

## Built
- The pre-push hook searches what a push would send, before anything is sent. A push to a public remote is refused if it holds an unrelated repo's name, the owner's name, email or home folder, a session id, or a pointer into jig's own records.
- `jig privacy` shows a rewrite and makes it on the owner's yes, or lets that one push through.
- `jig privacy identity` sets the GitHub name and no-reply address. A commit under another of the owner's names is refused to every remote.
- `jig repos word` marks a repo name that is also an ordinary word.
- `jig release` and `jig merge` search too, and jig's own skills and templates no longer write such names.

## Done-when evidence
On the commit this note names, after the sync: `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` returned 0. `python3 .jig/jig.py queue -- bash tests/smoke.sh privacy` returned 0 with 95 PASS, 0 FAIL. Section run: `privacy` only. The full suite was not run; `jig next` lists the many sections this change touches, and they are the gate's.

- Unrelated repo refused, place shown: PASS "an unrelated repo's name is refused, with file and line", and the cases for a commit message, file name, branch name and tag.
- Names come from the machine's list at push time: PASS for an invalid `repos.json` (refused) and a missing one (warns). That no list is written into a repo was read in the code, not tested.
- Rewrite offer: PASS "jig privacy shows before and after, and changes nothing", "a code that isn't the one shown is refused", "what it wrote passes the hook", and the cases where jig's checks stop a rewrite that breaks a rule.
- Unpushed text covered, pushed text left alone: PASS "the rewrite changes line, message, hashes, tag and review record", "nothing pushed moved", "a tag the remote already has is never rewritten".
- Open job stops the rewrite: PASS "an open job holding the commit stops the rewrite, naming it and the permit".
- Rename command shown for file, branch and tag names: PASS, three cases.
- First name refused: PASS "refused: first name", and "Annex" passes.
- License and manifests: changed in 687647f; read, no test.
- Author identity: PASS for the commit hook, a push to a private remote, the rewrite and `identity --apply` in a throwaway config. This computer's git settings were not changed; that waits on the owner's yes.
- Family passes: PASS "a metarepo and all its pararepos pass; another repo doesn't".
- Every way out: PASS for a real git push and for `jig release` and its notes file.
- jig stops writing such names: PASS "jig merge refuses a message with a find". The skill, template and rule text was read, not tested.
- Ordinary word: PASS, the `repos word` cases.
- One push let through: PASS, the three `--allow` and permit cases.
- check and the touched smoke section: above.

## Review
Round 1, review-work 45a2997: 4 blocking, all fixed. taken: 8 should-fix, 4 optional; deferred: 1
Round 2, review-change 45a2997..4ab820d: 2 blocking, both fixed. taken: 4 should-fix, 1 optional; deferred: 3
Round 3, review-change 4ab820d..2228dac: 0 blocking. taken: 1 should-fix, 1 optional; deferred: 4
Round 4, review-change 2228dac..76c917d: 0 blocking, 0 should-fix. taken: 0 should-fix, 1 optional (the spec line); deferred: 3

After round 4, 26ae4ba changed only the spec and the deferred file. The hubnode recorded it as waived, on the owner's rule for docs-only changes. No one reviewed it. The sync after it was clean. The four lines, and the code each states:
- Spec: "a commit that holds no jig is checked by the privacy search alone, rewritten, and its files named as unchecked." `check_rewrite` adds a tip without `jig.py` and `config.json` to `skipped` and goes on; the success line prints "No jig to check <files> at <ref>."
- Row, JSON: in `check_rewrite` that skip comes before the "is no longer JSON" test, so the test never runs there.
- Row, wrong branch: the reviewer saw this with a push by commit id (round 4, r2). `check_rewrite` prints whatever `ref` the caller gave the tip.
- Row, short session id: `privacy_spans` replaces the `id` span of `SHORT_SESSION` with `[id]`. The row's Where says `privacy_terms`; `privacy_spans` is the right place. It stays as reviewed here, since editing it would change the waived commit.

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. Each taken scope naming one of those
     pages has its own line: keep one answer, built, untouched or departed: <why>. A scope
     stays in the roadmap, read done once what it holds is. The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/process/systems.json, or say why it needs none. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [x] docs/commands.md — updated: `privacy`, `privacy identity` and `repos word`   (9 files)
- [x] docs/hooks.md — updated: what pre-commit and pre-push search, and what hooks cannot stop   (1 file)
- [x] docs/jobs.md — no change because a search of it for pushes, `Source:` lines, `--force`, staged feedback names and release notes found nothing this job made stale   (2 files)
- [x] docs/metarepos.md — no change because a search of it for pushes, `Source:` lines, `--force`, staged feedback names and release notes found nothing this job made stale   (1 file)
- [x] docs/records.md — no change because a search of it for pushes, `Source:` lines, `--force`, staged feedback names and release notes found nothing this job made stale   (6 files)
- [x] docs/workflows.md — no change because a search of it for pushes, `Source:` lines, `--force`, staged feedback names and release notes found nothing this job made stale   (6 files)

## Shared files changed
- `plugin/templates/jig/jig.py`: the search, the rewrite and the hooks live there.
- `tests/smoke.sh`: the `privacy` section.
- `CHANGELOG.md`: lines under Unreleased.
- Rules, skills, the spec template, `docs/`, `LICENSE` and both manifests: the spec asks for the new wording.

## Test by hand
In a throwaway repo with a public remote, commit a line naming another of your repos and push. Read the refusal, run `jig privacy`, then its `--apply`, and push again.

## Left
- The git identity change on this computer, on the owner's yes.
- `marketing/FEATURES.md` is in the spec's Touches but git ignores it and this worktree has none, so its row is not on this branch. It is the hubnode's to add.
- Not run: the full suite, and anything on Windows.
