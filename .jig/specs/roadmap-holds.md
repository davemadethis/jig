# roadmap-holds: a scope holds the work it plans, and holding a staged doc tracks it

Source: The owner (owner), 2026-11-27, in jig's hubnode session, on learning that a scope can only be taken whole by one spec: "This is not how I intended for this to work. I intended that scopes could define work that can be taken by a spec AND that a scope could hold any number of specs as well. I hadn't considered if a scope could hold a staged file or a feedback item, but it would be helpful in hindsight to be able to put anyth of these in a scope. the point of scopes and phases is to be able to sequence work and plan it, and planning when staged, feedbacks, or specs get started is very useful." Then, on where unspecced work lives: "We could also just make an "item" a staged doc since that shape already fits something that is nascent and mostly undefined still", and on tracking: "What if the take step is something that happens *when* it gets put on roadmap? If its not on the roadmap then it's staged and untracked." Then: "Yep this matches what I had in mind, spec it."

## Intent
A scope, and the roadmap's No phase list, hold an ordered list of the work they plan: staged
docs (a feedback report among them) and specs, any number. Putting a staged doc on the roadmap
commits it, so planned work is in git and the same on every machine; a staged doc off the
roadmap stays untracked, as now.

## Done when
- [ ] **A scope holds entries.** A scope in `.jig/roadmap.json` carries `holds`, an ordered list
  of `staged:<file>` and `spec:<name>`; the list's order is the order the work starts in. Its
  `text` says what the scope is for. A scope may hold none, and then reads as it does today
  (smoke).
- [ ] **No phase holds entries too.** The roadmap's `no_phase` list holds entries of the same two
  kinds, each with its `product` where a metarepo needs one. `jig update --apply` turns each
  0.17 No phase item into a held staged doc, a `feature-request` whose prose is the item's
  `text`, `stopped_at` and `parked`, committed in the update's commit, and names each one
  (smoke).
- [ ] **A 0.17 scope comes out holding its own work.** `jig update --apply` writes each scope's
  `text` (with its `touches`, `after`, `needed_by` and `labels` as prose) into a
  `feature-request` staged doc that the scope holds, committed in the update's commit. A spec
  taking the scope by its `Scope:` line is held after it, so a scope taken today holds the
  staged doc and that spec; a scope a completed spec took holds the spec alone, done. The scope
  keeps its id, its fields and its place, and its `text` stays as what the scope is for. The
  update names each scope and what it now holds (smoke).
- [ ] **Holding a staged doc tracks it.** `jig roadmap hold <phase>/<scope> <entry>…` (or
  `No phase`) adds entries in place, and stages a held staged doc with `git add -f` at its own
  path, `.jig/staging/<file>`, so the entry never moves; a feedback report waiting in the
  `feedback/` folder beside the repos list is copied into `.jig/staging/` first. The hubnode
  commits it on trunk on the owner's yes, as any roadmap change. `jig roadmap unhold` takes an
  entry off and untracks a staged doc (`git rm --cached`), leaving the file in place (smoke).
- [ ] **The hook keeps them in step.** On trunk it refuses: a tracked file under
  `.jig/staging/` no entry holds; an entry holding a staged doc that isn't tracked, or a spec
  that isn't on trunk, merged or open; one entry held twice; and a committed doc citing a
  `.jig/staging/` path (smoke, each).
- [ ] **An entry follows its work.** `jig staging resolve <held file>` writes the spec, removes
  the staged doc with `git rm`, and rewrites the entry to `spec:<name>`, all in one commit; the
  same when `/jig:fix` turns a held report into a bug spec, matched by the spec's `Source: …
  (staged as <file>)` line. `jig staging drop <held file>` removes it and its entry in one
  commit whose message carries the owner's reason. An unheld file resolves and drops as today
  (smoke).
- [ ] **A spec's `Scope:` line and the scope's `holds` agree.** A spec whose header says `Scope:
  <phase>/<scope>` is held by that scope, and a held spec carries that line; the hook refuses a
  commit leaving them apart, naming both. `jig roadmap hold` adds the line to a spec it holds,
  and a spec committed with a `Scope:` line is added to the scope's `holds` in that commit
  (smoke).
- [ ] **States come from the entries.** An entry is waiting (staged, or a spec no job has
  opened), under way (a spec an open job builds) or done (a spec complete on trunk, as
  `rules-roadmap.md` defines it). A scope with entries is done when all of them are done;
  open while none is under way or done; taken otherwise. `jig roadmap show` lists each scope's
  entries in order with their states, and `jig roadmap --json` carries them (smoke).
- [ ] **The next step is an entry.** `/jig:rig` and `jig rig` offer the first waiting entry of
  the first scope the front reaches (the walk `rules-roadmap.md` defines), as the step it needs:
  resolve a staged doc, `/jig:fix` a report, open a spec. A scope with no entries is offered as
  today (smoke).
- [ ] **The splitting rule is gone.** A spec builds what it builds; a scope's other entries,
  and its `text`, stay where they are. `rules-roadmap.md` (A spec takes only what it builds),
  the spec template's `Scope:` comment and the spec skill say so, and nothing describes
  splitting a scope for a partly built spec.
- [ ] **Staging's rules say which staged docs are tracked.** `rules-staging.md` says a staged
  doc is untracked until a roadmap entry holds it, and nothing in it is decided either way; the
  stage and hubnode skills say holding is a roadmap change, on the owner's yes.
- [ ] `docs/records.md` and `docs/commands.md` describe `holds`, `jig roadmap hold`/`unhold`,
  and tracked staged docs; `.jig/decisions.md` Unreleased has Added and Changed lines and a
  Breaking line (a tool reading `no_phase` items reads entries, and the splitting rule is gone).
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass;
  the complete suite runs once, at the gate.

## Out of scope
- Ideas (`.jig/ideas.md`) on the roadmap: an idea is an undecided product question; it reaches
  the roadmap only once accepted, as work a staged doc or spec states.
- A scope holding another repo's files or specs: a metarepo's roadmap holds what its own repo
  has, and a pararepo's work reaches it through a proposal, as today.
- Tracking every staged doc: only held ones are tracked, so a drop from outside the repo leaves
  trunk's tree clean.

## Touches
- `plugin/templates/jig/jig.py` (the roadmap records and their check, `roadmap_records` and the
  state derivation, `jig roadmap hold`/`unhold`/`show`/`--json`, `jig staging resolve`/`drop`,
  the hook's staging and `Scope:` checks, rig's next step, the update step for No phase items)
- `plugin/templates/jig/rules/rules-roadmap.md`, `rules-staging.md`
- `plugin/templates/jig/templates/scope.json`, `no-phase-item.json`, `phase.json`, `spec.md`
- `plugin/skills/rig/`, `stage/`, `hubnode/`, `spec/`, `fix/` `SKILL.md`
- `docs/records.md`, `docs/commands.md`
- `tests/smoke.sh`, `tests/fixtures/**`
- `.jig/decisions.md`

## Alternatives considered
- A one-sentence "item" entry kept in `roadmap.json`, staged out when it grows: rejected by the
  owner for the staged doc, "that shape already fits something that is nascent and mostly
  undefined still". [seen: the owner's words above]
- Tracking every staged doc, taken in by a hubnode commit at intake: rejected by the owner for
  tracking at the moment work is planned, "If its not on the roadmap then it's staged and
  untracked". [seen: the owner's words above]
- Keeping the splitting rule for a spec's own `Scope:` line: rejected, because a scope holding
  any number of specs is the owner's intent, "a scope could hold any number of specs as well".
  [seen: the owner's words above]
- Ideas as roadmap entries: rejected; ideas are product questions and the roadmap is the
  project, the split the owner set for `.jig/`'s files. [seen: the owner, this session,
  "decisions & ideas are product, roadmap & jobs are project"]

## Decisions
- Interpreted: a held staged doc stays at `.jig/staging/<file>`, committed with `git add -f`,
  so its entry never changes path when it is held or let go.
- Interpreted: a scope's `holds` and a spec's `Scope:` line are kept equal by the hook, both
  ways, rather than one replacing the other, so every spec on trunk today stays valid.
- Interpreted: a 0.17 No phase item becomes a held `feature-request` staged doc, since the
  staged doc is the one shape for nascent work.
- The owner, 2026-11-27, on converting scopes: "Since a scope is currently an item, can we make
  the conversion to leave the scope as holding a taken staged item instead?" So every 0.17 scope
  holds a staged doc of its own text. Interpreted: a scope a completed spec took holds that spec
  alone, since its work is built and a staged doc of it would read as waiting.
- Interpreted: a scope with entries is done only when every entry is; one with none reads as
  today, done when a spec taking it completes.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
