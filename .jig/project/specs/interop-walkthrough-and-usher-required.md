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
- The owner, 2026-12-28: "add the walkthrough and usher spec to the interop wave". That wave starts once `jig-modules` has merged (the owner, 2026-12-26: "start the interop wave once jig-modules has merged").
Rests on: none

Build after `jig-modules`

## Intent
Update `docs/interoperability.md` so both `walkthrough` and `usher` are **required** slash skills across every jig flavor (no longer optional), and tighten `plugin/skills/walkthrough/SKILL.md` to `disable-model-invocation: true` with matching `tests/smoke.sh` and `docs/commands.md` updates — zero lines added to `jig.py`.

## Givens
Read at ac2d73eb.
- [seen] `docs/interoperability.md` § Command surface lists ten slash skills, with neither of these. Its `usher` paragraph calls the skill optional; nothing in the page names `walkthrough`.
- [seen] `plugin/skills/usher/SKILL.md` already carries `disable-model-invocation: true` and reads the two keys of `usher.json`. `plugin/skills/walkthrough/SKILL.md` does not carry it, though its text says it runs only when the owner calls it.
- [seen] The walkthrough skill already does all the contract paragraph below asks, but its list of what "Done, next step" never approves leaves out a drop.
- [seen] `tests/smoke.sh` pins the user-only skills in two places, in `sec_staging` and `sec_help`; both hold `usher` and not `walkthrough`. `docs/commands.md` marks `/jig:walkthrough` "owner, or the model when the task calls for it".
- [seen] No other skill starts `/jig:walkthrough`: only the help skill names it, for the owner to type.

## Done when
- [ ] `docs/interoperability.md` (`## Command surface`) adds both `walkthrough` and `usher` to the **required** slash-skill list: `rig`, `decide`, `walkthrough`, `usher`, `hubnode`, `stage`, `worker`, `reviewer`, `investigator`, `init`, `feedback` and `fix`. Source: the owner, 2026-12-27
- [ ] The `usher` paragraph in `docs/interoperability.md` no longer describes `usher` as optional ("may also ship" / "not in the required list" / "loses nothing else" removed); it states that every flavor ships `usher` to guide the owner through bringing a repo in line with a template repo they keep, all of it or only the parts they choose, reading `usher.json` beside `repos.json` (`template` and `secrets_cli`, unknown keys kept on write, `repos.json` and repo configs left untouched). Source: the owner, 2026-12-27
- [ ] A concise `walkthrough` paragraph in `docs/interoperability.md` specifies: runs only when the owner types it, and a session never starts it; turns the session's last owner step list into one step per turn with two answers (`Done, next step` and `It didn't work`), asks what happened in plain text with no buttons or panel on failure (unless already stated), revises remaining steps, changes nothing in the repo itself, and `Done, next step` is never the owner's word for a merge, push, release, publish, drop or config change. Source: the owner, 2026-12-27, and the skill's own text
- [ ] `plugin/skills/walkthrough/SKILL.md` carries `disable-model-invocation: true` in its YAML frontmatter (and keeps its plain-text, no-buttons failure rule), and its "never the owner's word" line names a drop too. Source: the owner, 2026-12-27; the paragraph above
- [ ] `tests/smoke.sh`, or the tests by module, adds `walkthrough` to both pinned user-only skill lists (`sec_staging` and `sec_help`), the message above the first naming a skill that walks the owner through steps, and `docs/commands.md` marks `/jig:walkthrough` "owner only" in its Every skill table and **Owner-only.** in its list, as it marks `/jig:usher`. Source: the owner, 2026-12-27
- [ ] `git diff --stat main...HEAD` lists neither `.jig/jig.py` nor `plugin/templates/jig/jig.py`, nor a module it is built from. Source: Intent
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh staging help walkthrough` pass. Source: AGENTS.md

## Out of scope
- Any code change to `jig.py`.
- Any vendor names, template contents, or user repo names inside `docs/interoperability.md` or `plugin/skills/walkthrough/SKILL.md`.
- Changes to the other jig flavors (tracked in their own specs).

## Touches
- `docs/interoperability.md`
- `plugin/skills/walkthrough/SKILL.md`
- `tests/smoke.sh`, or the tests by module: the two lists
- `docs/commands.md`
- `CHANGELOG.md` (Unreleased, Changed)

## Alternatives considered
- Keep `walkthrough` and `usher` optional in `docs/interoperability.md` — rejected by the owner ("usher should be in all of them, too. it guides the user through conforming their repos to a template repo" / "they all need an usher that works with template repos.") — reason is [seen].
- Leave `disable-model-invocation: true` omitted on `walkthrough` — rejected by the owner ("Slash-only (disable-model-invocation: true)") — reason is [seen].

## Decisions
- Interpreted: both skills add no line to `jig.py` and name no vendor.
- Interpreted: `walkthrough` is required in every flavor as `usher` is. The owner's "in all of them, too" and "across all 3 repos" say so without naming it.
- Interpreted: the paragraph states what jig's own skill does, so that flavors match it. The owner's words settle only that it is slash-only.
- Interpreted: the owner's words name `disable-model-invocation: true`, one host's header key. Flavors on other hosts read the page, so it states the behavior, and jig's own skill carries the key.
- Interpreted: "conforming their repos to a template repo" covers taking only some of the template, as jig's own `usher` does module by module.
- Interpreted: the lead of `docs/commands.md` lists what the owner-only skills do, so it gains "walks you through steps": the skill does none of the things it named.
- Interpreted: "`repos.json` and repo configs left untouched" is about writing `usher.json`. jig's own `usher` sets `data.schema` in a repo's config on the owner's yes, for a data module, so the page says it of that write only.
- Update `docs/interoperability.md` directly since `interoperability-contract-doc.md` is already merged on `main`.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
