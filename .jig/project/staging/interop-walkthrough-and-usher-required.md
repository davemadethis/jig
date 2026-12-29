---
id: 01MAXBGBKGJRMDXB4N8WMGHED9
kind: spec
target: jig
change: new
destination: .jig/project/specs/interop-walkthrough-and-usher-required.md
source: the owner / 2026-12-27
---
# Make `walkthrough` and `usher` required on the interop surface and make `/jig:walkthrough` slash-only

Source:
- The owner, 2026-12-27, on the interop contract: "usher should be in all of them, too. it guides the user through conforming their repos to a template repo" and "they all need an usher that works with template repos."
- The owner, 2026-12-27, on invocation mode: "Slash-only (disable-model-invocation: true)" and "Stage across all 3 repos now (Recommended)".

## Intent
Update `docs/interoperability.md` so both `walkthrough` and `usher` are **required** slash skills across every jig flavor (no longer optional), and tighten `plugin/skills/walkthrough/SKILL.md` to `disable-model-invocation: true` with matching `tests/smoke.sh` and `docs/commands.md` updates — zero lines added to `jig.py`.

## Done when
- [ ] `docs/interoperability.md` (`## Command surface`) adds both `walkthrough` and `usher` to the **required** slash-skill list: `rig`, `decide`, `walkthrough`, `usher`, `hubnode`, `stage`, `worker`, `reviewer`, `investigator`, `init`, `feedback` and `fix`.
- [ ] The `usher` paragraph in `docs/interoperability.md` no longer describes `usher` as optional ("may also ship" / "not in the required list" / "loses nothing else" removed); it states that every flavor ships `usher` to guide the owner through conforming a repo to a template repo, reading `usher.json` beside `repos.json` (`template` and `secrets_cli`, unknown keys kept on write, `repos.json` and repo configs left untouched).
- [ ] A concise `walkthrough` paragraph in `docs/interoperability.md` specifies: slash-only (`disable-model-invocation: true`), turns the session's last owner step list into one step per turn with two answers (`Done, next step` and `It didn't work`), asks what happened in plain text with no buttons or panel on failure (unless already stated), revises remaining steps, changes nothing in the repo itself, and `Done, next step` is never the owner's word for a merge, push, release, publish, drop or config change.
- [ ] `plugin/skills/walkthrough/SKILL.md` carries `disable-model-invocation: true` in its YAML frontmatter (and keeps its plain-text, no-buttons failure rule).
- [ ] `tests/smoke.sh` adds `walkthrough` to both pinned user-only skill lists (`:1610` and `:8319`), and `docs/commands.md` (`:380`) marks `/jig:walkthrough` user-only.
- [ ] `git diff` touches zero lines of `.jig/jig.py` or `plugin/templates/jig/jig.py`.
- [ ] Touched smoke sections pass cleanly.

## Out of scope
- Any code change to `jig.py`.
- Any vendor names, template contents, or user repo names inside `docs/interoperability.md` or `plugin/skills/walkthrough/SKILL.md`.
- Changes to the other jig flavors (tracked in their own specs).

## Touches
- `docs/interoperability.md`
- `plugin/skills/walkthrough/SKILL.md`
- `tests/smoke.sh`
- `docs/commands.md`

## Alternatives considered
- Keep `walkthrough` and `usher` optional in `docs/interoperability.md` — rejected by the owner ("usher should be in all of them, too. it guides the user through conforming their repos to a template repo" / "they all need an usher that works with template repos.") — reason is seen.
- Leave `disable-model-invocation: true` omitted on `walkthrough` — rejected by the owner ("Slash-only (disable-model-invocation: true)") — reason is seen.

## Decisions
- Keep both skills strictly `0L` in `jig.py` and strictly vendor-free.
- Update `docs/interoperability.md` directly since `interoperability-contract-doc.md` is already merged on `main`.

## Owner's answers

- The owner, 2026-12-28: "add the walkthrough and usher spec to the interop wave". That wave starts once `jig-modules` has merged (the owner, 2026-12-26: "start the interop wave once jig-modules has merged").
