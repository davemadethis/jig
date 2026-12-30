# Handoff: interop-walkthrough-and-usher-required

Commit: 5e6609b43b41ae262bcd8908ec044f0639bbcd80
Date: 2026-12-30
Spec: .jig/project/specs/interop-walkthrough-and-usher-required.md
Id: 01MAXBGBKGJRMDXB4N8WMGHED9
Deferred: .jig/process/deferred/interop-walkthrough-and-usher-required.md
Review: tier 2, effort 2
Ran: claude-opus-5-6 at high

## Built
The interop contract requires `walkthrough` and `usher` in every flavor, with a paragraph on each under Command surface. `/jig:walkthrough` is slash-only (`disable-model-invocation: true`), and its "never the owner's word" line names a drop.

## Done-when evidence
- The required list: `docs/interoperability.md` § Command surface names the spec's twelve skills, in its order.
- The `usher` paragraph: `grep -nE "may also ship|not in the required list|loses nothing else" docs/interoperability.md` prints nothing. The paragraph says what the spec asks; its "left as they are" is about writing `usher.json`, an `Interpreted:` line in the spec.
- The `walkthrough` paragraph: same section, above `usher`'s.
- The skill: its header carries the key, its failure rule still says plain text with no buttons, and its **Done, next step** line names a drop.
- The two lists and `docs/commands.md`: `PASS  plugin: only the skills that change the repo, … or walk the owner through steps are user-only; read-only ones stay listed` and `PASS  help: the person-only list is the skills the specs name`. The table says "owner only" and the list **Owner-only.**
- `git diff --stat main...HEAD` lists no `jig.py` and nothing under `src/jig/`.
- On 5e6609b4, in one queued run: `.jig/process/scripts/check.sh` exit 0; `bash tests/smoke.sh staging help walkthrough slash_names` exit 0, 131 PASS by `grep -c '^PASS'`, no FAIL.
- Sections run: staging, help, walkthrough, slash_names. Not run, though `jig next` names them for the two systems: modules, repos, cites, links, export, data. No code changed.
- `tests/smoke.sh § sec_staging, the user-only list`: `walkthrough` added to the expected list, and the message names a skill that walks the owner through steps ← the spec, Done when 5
- `tests/smoke.sh § sec_help, the person-only list`: `walkthrough` added to the expected list ← the spec, Done when 5

## Review
Round 1, review-work main...5e6609b4: 0 blocking, 0 should-fix, 1 optional; taken: 0; deferred: 1.

## Fold-in
- [x] docs/commands.md — updated   (1 file)

## Shared files changed
- `docs/interoperability.md`: Command surface only.
- `docs/commands.md`: walkthrough's two entries, and the lead's sentence on what owner-only skills do.
- `tests/smoke.sh`: the two pinned lists.
- `CHANGELOG.md`: one line under Unreleased, Changed.

## Test by hand
After `/reload-plugins`, in a session that has just listed steps for you, ask in plain words for a walkthrough: the session doesn't start the skill. Then type `/jig:walkthrough`: it shows step 1 with its two answers.

## Left
Nothing.
