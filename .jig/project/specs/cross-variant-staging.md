---
id: 01MA26XHVRYY7V8RY2Q4M8HSE7
kind: spec
target: this
change: new
destination: .jig/project/specs/cross-variant-staging.md
source: the owner, cross-repo planning chat, 2026-12-07 (staged as cross-variant-staging.md)
---
# cross-variant-staging: jig finds and stages into a registered repo of a jig variant through the shared repo list

Source: the owner, cross-repo planning chat, 2026-12-07 (staged as cross-variant-staging.md)

Source: the owner, 2026-12-03: "can hubs register repos in a .config file and can other hubs stage files to other repos simply by finding them through config, the way jig can? will it work on mac, windows, and pc? Ultimately I want version of jig to be cross-compatible in that they can both access the same repo list and use it to stage docs."
Source: the owner, 2026-12-07: "so they share one registered list, cjig needs fixes for windows, but jig hardcodes staging so may not find where cjig keeps it?", then "(1) settled" and "stage a spec to jig to design it's own method for compatibility in staging to cjig repos (or other future jig variants)".

## Intent
A jig variant that keeps its files in another folder (`.cjig/`, say) and registers its repos in the same `~/.config/jig/repos.json` is a place jig can list, stage into and forward to, on macOS, Windows and Linux, with no `.jig/` folder in the variant's repo.

## Done when
- [ ] A registered repo's entry in `repos.json` may carry `"dir": "<folder>"`, the variant's folder at the repo's root; with none it is `.jig`. `jig repos` reads its name and kind from `<folder>/process/config.json`, keeps every key it doesn't know, and writes `/` paths on every OS (smoke, with an isolated `JIG_CONFIG`).
- [ ] `jig staging check`, `jig staging resolve`'s forward and `/jig:stage` stage into `<folder>/project/staging/` of such a repo, and refuse a registered path whose folder has no `project/staging/` or `process/config.json`, naming both (smoke: a stock variant repo with `.cjig/`, a repo with neither folder).
- [ ] A forwarded file's `destination:` is written under the target's folder (`.cjig/project/specs/…`), and the header is the one item template every variant reads.
- [ ] `rules-staging.md` and the stage and repos skills say how a variant is found.
- [ ] `marketing/FEATURES.md` has a row for it, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `repos` and `staging` smoke sections pass while building.

## Out of scope
- Changes inside the variant itself: that repo's own staged specs.
- A variant's flat layout (`.<variant>/staging/`): the variant moves to the three folders in its own spec, and jig reads only those.
- Pins and metarepo caches across variants: nothing asks for them.

## Touches
- `plugin/templates/jig/jig.py` (`load_repos`, `cmd_repos`, the staging forward and check)
- `plugin/templates/jig/process/rules/rules-staging.md`
- `plugin/skills/stage/SKILL.md`, `plugin/skills/repos/SKILL.md`
- `tests/smoke.sh` (`repos`, `staging`), `marketing/FEATURES.md`

## Alternatives considered
- A separate repo list per variant: ruled out by the owner ("both access the same repo list"). [seen]
- A `.jig/project/staging` symlink in the variant's repo: rejected, since jig's session-start hook checks for `.jig/` and would start in the variant's repo, and symlinks need privileges on Windows. [seen: `plugin/scripts/session-start.sh`]
- Probe each registered repo for any `.<name>/project/staging/`: rejected for one explicit key, which a variant sets when it registers and jig never guesses. [assumed]

## Decisions
- Interpreted: the discovery is one optional `dir` key per entry, the variant's folder, which a variant writes when it registers a repo; the stager left the mechanism open.
- Interpreted: a variant must use jig's three folders under its own; the variant's staged layout spec moves it there.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
