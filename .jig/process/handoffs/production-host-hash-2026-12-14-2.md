# Handoff: production-host-hash

Commit: cc4b19cb3a3a3a578887745c2fa8420ef2bdd10f
Date: 2026-12-14
Spec: .jig/project/specs/bug-production-host-hash.md
Id: 01MA26XHYCCEGW50NT9MPDVHTP
Replaces: .jig/process/handoffs/production-host-hash-2026-12-14.md
Deferred: .jig/process/deferred/production-host-hash.md
Review: tier 2, effort 2
Ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)
Review-change: tier 2, effort 2
Review-change ran: claude-opus-5-5 at medium (the host started it at the hubnode's effort)

## Built
`data.production_host` now holds `sha256:<hex>`, the SHA-256 of the lowercased host with its port and any trailing dot dropped, so the tracked config never holds the address. D19 hashes each host-shaped word, and the host of each URL, in the session's URL and in tracked files, and compares the hashes. `jig schema hash-host` reads the host on standard input, writes the hash and prints neither. A plain host still matches and gets a D19 line naming `jig schema hash-host`. Rules D19, docs/data.md, docs/commands.md, the database skill and CHANGELOG (a Breaking line with the hand step) say so.

## Done-when evidence
- Hash only; check fails on the URL and on a file, passes on neither: `bash tests/smoke.sh data`, all PASS: `schema check: with only the host's hash in the config, a URL naming another host passes`, `schema check: the hashed host matches a URL in any case and with a port`, `schema check: the faults fixture fails, naming each rule …` (holds `D19 src/settings.py:` with the hashed fixture), `schema check: with the hash, a tracked file naming the host fails D19 and the config is not named`, `schema check: the clean fixture passes`.
- hash-host writes the hash and prints neither: `PASS  schema hash-host: the host on standard input goes into the config as its hash, and neither is printed`.
- Plain host still fails and adds the D19 line: `PASS  schema check: a plain host still fails on the URL, and D19 names jig schema hash-host`.
- Case and port: `PASS  schema check: the hashed host matches a URL in any case and with a port` (`PROD.db.example.test:5432`).
- Dotless host (review rounds): `PASS  schema check: a production host with no dot is matched in the URL`, `PASS  schema check: a tracked file naming a production host with no dot in a URL fails D19`.
- Rules D19, docs/data.md and the database skill's setup say the host is stored as a hash, and why: in the diff at b12ba41.
- marketing/FEATURES.md row: added by the hubnode in the trunk checkout (marketing/ is gitignored, outside the worktree).
- `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh`: rc=0. `python3 .jig/jig.py queue -- bash tests/smoke.sh data`: 39 PASS, 0 FAIL, rc=0.
- Sections run: data only. `jig next` lists every section because jig.py changed; the complete suite is the gate's.

## Review
Round 1, review-work ..b64b5e9: 0 blocking recorded (the FEATURES.md row, taken by the hubnode in trunk's checkout); taken: 1 should-fix (dotless host in the URL), 3 optional (trailing dot, `< host.txt` form, refusal names the subcommand); deferred: 1 (whole-config rewrite)
Round 2, review-change b64b5e9..23191a3: 0 blocking; taken: 1 should-fix (dotless host in a URL in a tracked file), 0 optional; deferred: 1 (libpq `host=` form)
Round 3, review-change 23191a3..b12ba41: 0 blocking; taken: 0 should-fix, 0 optional; deferred: 1 (dotless host followed by `)` or `,`)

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
- [x] docs/commands.md — updated   (2 files)
- [x] docs/data.md — updated   (3 files)
- [x] docs/hooks.md — no change because the change is D19 and `jig schema`, which only docs/data.md and docs/commands.md describe   (1 file)
- [x] docs/jobs.md — no change because the change is D19 and `jig schema`, which only docs/data.md and docs/commands.md describe   (1 file)
- [x] docs/metarepos.md — no change because the change is D19 and `jig schema`, which only docs/data.md and docs/commands.md describe   (1 file)
- [x] docs/records.md — no change because the change is D19 and `jig schema`, which only docs/data.md and docs/commands.md describe   (1 file)
- [x] docs/workflows.md — no change because the change is D19 and `jig schema`, which only docs/data.md and docs/commands.md describe   (1 file)

## Shared files changed
- plugin/templates/jig/jig.py: DATA_FIELDS, the D19 check, `host_hash`/`names_host`, `schema hash-host`.
- plugin/templates/jig/process/rules/rules-data.md, plugin/templates/skills/database/SKILL.md, docs/data.md, docs/commands.md: say the host is kept as a hash, and why.
- tests/fixtures/data/config.json: the fixture's host as its hash. tests/smoke.sh: the data section's D19 and hash-host cases.
- CHANGELOG.md (an append file): the Breaking line and its hand step.

## Test by hand
In a repo with `data` and the private-data hazard: put the production host in a file outside the repo, run `python3 .jig/jig.py schema hash-host < that-file`, and see the config hold `sha256:…` and the output name neither. Then `DATABASE_URL=postgres://<the host>:5432/x python3 .jig/jig.py schema check --dump <dump>` fails with `D19 DATABASE_URL:`.

## Left
Nothing on this spec. Three optional findings are in the deferred file for the retro.
