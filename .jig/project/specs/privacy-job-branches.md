# privacy-job-branches: `jig privacy` rewrites trunk and every open job's branch in one pass

Source: a session in jig, 2026-12-08 (jig-?feedback-2026-12-08-privacy-rewrite-misses-job-branches): "`jig privacy` rewrites only what the current branch's push carries, and refuses while any open job holds those commits"
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-privacy-rewrite-misses-job-branches.md)
Source: a session, 2026-12-10, investigating stored paths (jig-?setup-config-access): "`privacy_terms` searches a push for this host's home folder, not the owner's"

## Intent
`jig privacy` finds unpushed commits holding a refused identity on trunk and on every open job's branch, and rewrites them all in one pass on the owner's yes. A job whose worktree is clean stays open, moved to its rewritten tip.

## Done when
- [ ] In a test repo with a trunk commit and a job-only commit by a refused address, `jig privacy` lists both and `--apply` rewrites both; `git log` on trunk and the job's branch then shows no refused identity (smoke).
- [ ] With an open job whose clean branch holds a rewritten commit, `--apply` succeeds without closing it: the job's worktree HEAD equals the new branch tip and `jig status` still lists the job (smoke).
- [ ] With an open job whose worktree is dirty, `--apply` refuses and names that job and worktree (smoke).
- [ ] `privacy identity --apply`, when it adds a name or address, scans the same branches.
- [ ] With `hubnode-guardrails`' ref hook installed, the rewrite passes it as a move jig itself makes on the owner's yes, and a hand-made rewind of the same branch is still refused (smoke).
- [ ] A push's home-folder check uses the owner's home, read from the repos list's stored paths, not this host's; with no stored path, this host's, as now. Smoke: with `HOME` set apart from the folder the list's paths sit under, a commit naming a path under that folder is refused, and one naming a path under `HOME` alone is not.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the `privacy` smoke section pass while building.

## Out of scope
- Rewriting anything already on a remote: still refused.
- History already scrubbed by hand: `scrub-public-history`.

## Touches
- `plugin/templates/jig/jig.py` (`cmd_privacy`, `default_push`, `rewrite_unpushed`, `privacy_terms`)
- `tests/smoke.sh` (`privacy`)

## Alternatives considered
- Keep the open-job refusal and say "close all jobs first": rejected, since sync spreads one trunk commit into every job. [seen: the report]
- Scan only at merge: rejected, since other jobs sync the commits in again by then. [assumed]

## Decisions
- Interpreted: the owner's yes is `jig privacy --apply` itself, run on the owner's word as today; the ref hook lets through the branch moves that command makes, as it lets through `jig merge`'s branch deletion, so the two specs agree without a second approval step.
- Interpreted: low urgency, since jig's own rewrite is done; it waits on `hubnode-guardrails`, whose ref hook it must pass.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
