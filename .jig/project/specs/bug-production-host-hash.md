# bug-production-host-hash: the config keeps the production host as a hash, never the address

Source: a repo on jig, 2026-12-14 (jig-?feedback-2026-12-14-production-host-stored-in-plain-text): "`data.production_host` publishes the production database's address in every clone". The owner, 2026-12-14, there: "store private urls like the database's production_host as hashes"
Source: a repo on jig / 2026-12-14 (staged as feedback-2026-12-14-production-host-stored-in-plain-text.md)
Scope: 1.0.0/release-0-21-1

## Why
1. Why is the address exposed? D19 needs to recognise the production host, so `data.production_host` holds it in `.jig/process/config.json`, which is tracked and pushed.
2. Why is it held as the address? D19 tests `host in url` and `host in text`; it never needs the address back, only to recognise it.
3. Why does it matter? D19's own rule is that no tracked file names the host, and the config is the one file the check exempts from it.

## Givens
- [seen] `plugin/templates/jig/jig.py` `DATA_FIELDS["production_host"]`: "the production database's host, never named in a session (D19)". The D19 check: with the private-data hazard and no `production_host` it fails; otherwise it fails when `host in url`, or `host in text` for any tracked file but the config.
- [seen] `rules-data.md` D19: "fails when the URL it reads or a file in the checkout names the production host in the config". `docs/data.md` lists the field; the database skill's setup lists it among the config's keys.
- [seen] `tests/fixtures/data/config.json` holds `"production_host": "prod.db.example.test"`; the `faults` fixture's D19 case names `src/settings.py`.
- [seen] Trunk's `jig.py` is the report's `b4b470a4e01a` (v0.21.0).
- [assumed] A hosted database's host follows a guessable pattern, so a hash can be brute-forced with effort. The host isn't a password; the hash keeps it off GitHub and out of search, which is the ask.

## One layer up
- Any config value kept only to be recognised has this shape. The production host is the only one jig holds today, so the fix is the value's form, not a new list. A `private_hosts` list is the owner's call (Out of scope).
- Sibling: the privacy check (`jig privacy`) recognises the owner's name and email by searching for them in a push; those live in the owner's own config, outside the repo, so they aren't exposed. A repo-tracked value can't use that home, so it takes a hash.

## Correction
A correction: `data.production_host` holds `sha256:<hex>`, the SHA-256 of the lowercased host. D19 parses the host out of the session's URL, hashes it and compares; for tracked files it hashes each host-shaped token and compares. `jig schema hash-host` reads the host on standard input and writes the hash into the config, so the host is never printed. A plain value still works and D19 lists it as a finding naming `jig schema hash-host`; no update code converts it (hand step).

## Intent
No tracked file holds the production host, the config included, and D19 still fails when a session's URL or a tracked file names it.

## Done when
- [ ] With only the hash in the config, `jig schema check` fails when `$DATABASE_URL` names the production host, and when a tracked file names it; it passes when neither does (smoke, the `faults` and `clean` fixtures updated to the hash).
- [ ] `echo <host> | jig schema hash-host` writes `sha256:<hex>` into `data.production_host` and prints neither the host nor the hash's input (smoke).
- [ ] A config with a plain host still fails on the URL and files as today, and adds a D19 line: the host is stored plain, run `jig schema hash-host` (smoke).
- [ ] The host match is case-insensitive and ignores a port: `PROD.db.example.test:5432` in a URL matches (smoke).
- [ ] `rules-data.md` D19, `docs/data.md` and the database skill's setup say the host is stored as a hash, and why.
- [ ] `marketing/FEATURES.md`'s data-standard row (or a new row) names the hash, before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `bash tests/smoke.sh data` pass while building.

## Out of scope
- A general `private_hosts` list guarded the same way: the owner's call, on the roadmap if wanted.
- Converting a plain value in `jig update`: a hand step, `jig schema hash-host`, which D19's finding names.

## Touches
- `plugin/templates/jig/jig.py` (`DATA_FIELDS`, the D19 check, `cmd_schema` and a `hash-host` subcommand)
- `plugin/templates/jig/process/rules/rules-data.md` (D19)
- `plugin/templates/skills/database/SKILL.md`
- `docs/data.md`, `docs/commands.md`, `marketing/FEATURES.md`
- `tests/fixtures/data/config.json`, `tests/smoke.sh` (the schema check cases)

## Alternatives considered
- A separate `production_host_sha256` key beside the plain one — rejected because two keys for one fact invite both being set, and the plain one is what leaks — this reason is [assumed].
- Keep the host in the owner's own config outside the repo, as the privacy terms are — rejected because a clone on another machine or in CI then has no D19 at all — this reason is [assumed].
- `jig update` converts the plain value — rejected by the owner's rule that a format change ships a check and a hand step, never conversion code — this reason is [seen].

## Decisions
- Kept separate from bug-foldin-unticked: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-mark-gated-board: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-owner-docs: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-retro-when-owed: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-share-owned-path: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-staged-attachments: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-trunk-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from bug-wrapped-invariants: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cards-every-turn: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from check-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from coordinator-subnode: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-system-guides: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from cross-variant-staging: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from empty-check: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from handoff-review-flow: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from hubnode-guardrails: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from jig-modules: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from lighter-pinning: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from links: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from meta-para-shape: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from one-header-reader: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from per-repo-mcp: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from privacy-job-branches: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from promises: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from record-and-handoff: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from reported-fixes: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from retire-consolidate: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from roadmap-waits: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from setup-config-access: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from skills-point-only: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from source-provenance: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from standards-rulesets: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from superseded-records: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from survey-page-paths: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from tests-by-module: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from trim: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from update-1-0: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Kept separate from worker-chain: 0.21.1's jobs build in parallel and share one batch check; retire-consolidate removes these lines
- Interpreted: tracked files are matched by hashing each host-shaped token (`[a-z0-9-]+(\.[a-z0-9-]+)+`), so the check never needs the address.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
