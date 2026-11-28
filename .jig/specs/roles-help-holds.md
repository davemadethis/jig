# roles-help-holds: roles named for who, a help that guides a person, and scopes that hold the work they plan

Source: The owner (owner), 2026-11-27, in jig's hubnode session, asking whether role and step names match one to one: "my map had different names for each. I just want them to be consistent." On the hubnode's table (investigator, drafter, worker, reviewer, checker as roles; the steps as they are): "Yep I like that solution. Lets rename the roles and keep the step names as they are. write the spec". His map of 2026-11-14 named the roles solver, drafter, worker, reviewer and checker, and the bug step's owner "Investigator".

Source: The owner (owner), 2026-11-27, in jig's hubnode session: "How many of these are actually entered by the user in the frequent every day working of a jig repo? I know I use init and hubnode, update. But I think pretty much all the rest are interpretted by the hubnode just from me talking to it. I'd like to create a help command like jig/help that would guide a user through the ones they need to actually know". Then, on the hubnode's outline (the slash commands by when they're needed, "everything else, just say it" with phrases, and the repo's state with the one command it needs now): "Agreed on what /jig:help would do. Spec it."

Source: The owner (owner), 2026-11-27, in jig's hubnode session, on learning that a scope can only be taken whole by one spec: "This is not how I intended for this to work. I intended that scopes could define work that can be taken by a spec AND that a scope could hold any number of specs as well. I hadn't considered if a scope could hold a staged file or a feedback item, but it would be helpful in hindsight to be able to put anyth of these in a scope. the point of scopes and phases is to be able to sequence work and plan it, and planning when staged, feedbacks, or specs get started is very useful." Then, on where unspecced work lives: "We could also just make an "item" a staged doc since that shape already fits something that is nascent and mostly undefined still", and on tracking: "What if the take step is something that happens *when* it gets put on roadmap? If its not on the roadmap then it's staged and untracked." Then: "Yep this matches what I had in mind, spec it."

Consolidated by the hubnode, 2026-11-27, from `role-names`, `help` and `roadmap-holds`, on the owner's word: "One job".

## Intent
Three changes, one job. Each role has an agent's name and each step an action's (investigator, drafter, worker, reviewer, checker; the steps unchanged). A person who types `/jig:help` learns the slash commands they type, when each is needed, that everything else is said to the hubnode, and what the repo needs now. A scope, and the roadmap's No phase list, hold an ordered list of the work they plan, staged docs and specs, and holding a staged doc commits it.

## Done when
From role-names:
- [ ] `ROLES` in jig.py is keyed `drafter`, `investigator`, `worker`, `reviewer`, `checker`, each
  with its settings and steps unchanged. `jig roles`, `jig flows` and `jig next` print the new
  names, and every step keeps its own (smoke: `jig flows` reads `bug (investigator)`,
  `spec (drafter)`, `review-work (reviewer)`).
- [ ] `roles` in `.jig/config.json` takes the new names. An old key (`spec`, `bug`, `work`,
  `review`, `check`) is still read as its new one, and `jig update --apply` rewrites each with
  its value and reason unchanged, naming it (smoke).
- [ ] A spec's `## Roles` lines are read under either name, so every spec on trunk today still
  gives `jig gate` its review line; the spec template and `jig roles` write the new names
  (smoke: a spec with `review: tier 2, effort 2` gates as before).
- [ ] The role skills are `/jig:drafter`, `/jig:investigator`, `/jig:worker`, `/jig:reviewer` and
  `/jig:checker`; `/jig:spec`, `/jig:bug`, `/jig:work`, `/jig:review` and `/jig:check` are gone.
  Every brief, the subnode skill, `jig open`'s kickoff and the session-start line name the new
  skills (grep finds no old skill name outside `jig update`'s rewrite table and its tests).
- [ ] `jig update --apply` rewrites jig's retired AGENTS.md Rulebook line to the new skill names,
  and lists a repo's own lines that name an old role skill, as it lists other retired names.
- [ ] Text that names a role by its old word now says the new one: "the bug role" is the
  investigator, "the spec role" the drafter, "the work session" the worker's, and so on, in the
  rulesets, skills, templates, `docs/` and `README.md`, with `scripts/roles_svg.py` and its
  drawing in `assets/` redrawn (`python3 scripts/roles_svg.py --check` passes). A step's name
  is unchanged where it means the step.
- [ ] `.jig/decisions.md` Unreleased has a Changed line and a Breaking line (the five skill names
  and the `roles` keys).
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass;
  the complete suite runs once, at the gate.

From help:
- [ ] `/jig:help` is a skill in `plugin/skills/help/`, which a person or an agent asked "how do I
  use jig" can start. It runs no command that changes anything.
- [ ] **The repo's state first, in one line.** In a jig repo it reads `jig status`, the plugin's
  update dry run and `jig staging`, and names the one command the repo needs now, or none:
  behind the plugin → `/jig:update`; files staged → `/jig:rig`; otherwise "nothing waiting:
  say what you want to build". Outside a jig repo: `/jig:init`, or `/jig:adopt` for a repo with a
  shape of its own, as `/jig:init` decides it; `/jig:designer` to design a product from a chat.
- [ ] **The commands a person types, grouped by when:**
  - every session: `/jig:hubnode`;
  - most days: `/jig:rig`;
  - after a plugin update: `/jig:update`;
  - when jig misbehaves: `/jig:feedback`;
  - across repos: `/jig:relay`, `/jig:send`;
  - designing outside a repo: `/jig:designer`;
  - releasing: `/jig:release`;
  - once per repo: `/jig:init` or `/jig:adopt`, `/jig:repos`;
  - rarely: `/jig:redocument`.
  Each with one line on what it does.
- [ ] **"Everything else, just say it"**: six to ten phrases a person says to the hubnode, each with
  what it does (for example "spec X", "open a job for X", "what's next?", "gate it", "merge it",
  "push", "release"), and a line that the hubnode runs every `jig` command and the role skills
  from those words.
- [ ] Pointers last: `docs/commands.md` for every skill and command, `jig -h` in a terminal.
- [ ] **It can't drift.** A smoke case lists the skills only a person may start
  (`disable-model-invocation: true`) plus `hubnode` and `rig`, and fails if `/jig:help` misses
  one or names a skill that doesn't exist.
- [ ] `docs/commands.md` lists `/jig:help`; `README.md`'s first job mentions it once; the
  marketing features list has its row; `.jig/decisions.md` Unreleased has an Added line.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass.

From roadmap-holds:
- [ ] **A scope holds entries.** A scope in `.jig/roadmap.json` carries `holds`, an ordered list
  of `staged:<file>` and `spec:<name>`; the list's order is the order the work starts in. Its
  `text` says what the scope is for. A scope may hold none, and then reads as it does today
  (smoke).
- [ ] **No phase holds entries too.** The roadmap's `no_phase` list holds entries of the same two
  kinds, each with its `product` where a metarepo needs one. `jig update --apply` turns each
  0.17 No phase item into a held staged doc, a `feature-request` whose prose is the item's
  `text`, `stopped_at` and `parked`, committed in the update's commit, and names each one;
  an item a spec takes holds that spec alone and writes no staged doc, as a scope does (smoke).
- [ ] **A 0.17 scope comes out holding its own work.** A scope a spec takes (by its `Scope:`
  line, under way or done) holds that spec alone, and writes no staged doc. A scope nothing takes
  holds one `feature-request` staged doc that `jig update --apply` writes from its `text` (with
  its `touches` and `labels` as prose), committed in the update's commit. The scope keeps its id,
  its fields and its place; its `text` is only what the container is for. The update names each
  scope and what it now holds (smoke: a taken scope holds its spec alone and reads taken).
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
  commit leaving them apart, naming both. `jig roadmap hold` adds the line to a spec it holds;
  a spec committed with a `Scope:` line its scope doesn't hold is refused, naming `jig roadmap
  hold <phase>/<scope> spec:<name>`, and the hook writes nothing (smoke).
- [ ] **States come from the entries.** An entry is waiting (staged, or a spec no job has
  opened), under way (a spec an open job builds) or done (a spec complete on trunk, as
  `rules-roadmap.md` defines it). A scope with entries is done when all of them are done;
  open while it holds nothing but waiting staged docs; taken otherwise, so a scope holding a
  spec reads taken. `jig roadmap show` lists each scope's
  entries in order with their states, and `jig roadmap --json` carries them (smoke).
- [ ] **A page's move leaves the roadmap where it is.** `jig move` of a page (down, up or
  sideways) moves no scope, entry or held doc: a scope belongs to its phase, and a phase to one
  product. The only roadmap change is that a `touches` path naming the moved page is rewritten to
  the page's new path, in the same commit or proposal. Nothing describes roadmap items following
  a moved page (smoke: a page moved with a scope touching it leaves that scope and its holds in
  place, with the new path).
- [ ] **Rig gets what's ready going, then lines up more.** `/jig:rig` and `jig rig` keep their
  shape (the picture, one batch of decisions, then acting on the answers) and order the work as
  holds have it:
  1. the earliest ready spec held in a scope, walking the phases from the front and each scope's
     entries in order, offered to open as a job;
  2. the staged docs, held ones in their scopes' order and then loose staging, each said to look
     ready to spec or not, for the owner's input;
  3. the No phase entries, each with a strong placement (a scope or phase it plainly fits) when
     there is one, else asked where it goes.
  No phase work is never offered ahead of a phase's scopes (smoke).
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
From role-names:
- Renaming any step, workflow or node: the owner kept the steps' names, and `hubnode`,
  `subnode` and `designer` already name who.
- A supporter role for the hubnode's small steps, from the owner's map of 2026-11-14: not asked
  for here.

From help:
- A `jig help` command in `jig.py`: the checker stays free of the plugin's slash commands, and
  `jig -h` is its help.
- Help for each `jig` command: `jig <command> -h` and `docs/commands.md` hold it.

From roadmap-holds:
- Ideas (`.jig/ideas.md`) on the roadmap: an idea is an undecided product question; it reaches
  the roadmap only once accepted, as work a staged doc or spec states.
- A scope holding another repo's files or specs: a metarepo's roadmap holds what its own repo
  has, and a pararepo's work reaches it through a proposal, as today.
- Tracking every staged doc: only held ones are tracked, so a drop from outside the repo leaves
  trunk's tree clean.

## Alternatives considered
From role-names:
- Keep the skills under their step names and rename only the roles in the settings: rejected,
  because each role is one skill, and a skill named for a step is the who-and-what mix the
  owner asked to end. [seen: the owner's "I just want them to be consistent"]
- The owner's first names (solver for the bug role): rejected for investigator, the name his
  own step table gave the bug step's owner and the one the owner accepted here. [seen: his map
  of 2026-11-14 and "Yep I like that solution"]

From help:
- A `jig help` command in `jig.py`: rejected, because the commands a person types are the
  plugin's slash commands, and `jig.py` names nothing Claude-specific (AGENTS.md). [seen:
  AGENTS.md, Code]
- A static list in the README: rejected, because it can't read the repo's state and say the one
  command it needs now, which the owner agreed is part of what help does. [seen: the owner's
  "Agreed on what /jig:help would do"]

From roadmap-holds:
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
From role-names:
- Interpreted: the role skills take the roles' new names. On 2026-11-16 the owner chose `spec`,
  `bug`, `review` and `check` as the role skills' names when they were also the roles' names;
  with the roles renamed, the skills follow them.
- Interpreted: the work role's steps include `fix` and `sync`, as `ROLES` lists them, so the
  worker takes work, handoff, fix and sync.

From help:
- Interpreted: the list of commands a person types is the skills marked
  `disable-model-invocation: true`, plus `hubnode` (started by the person, or by the session-start
  line) and `rig` (run only when invoked by name).

From roadmap-holds:
- Interpreted: a held staged doc stays at `.jig/staging/<file>`, committed with `git add -f`,
  so its entry never changes path when it is held or let go.
- Interpreted: a scope's `holds` and a spec's `Scope:` line are kept equal by the hook, both
  ways, rather than one replacing the other, so every spec on trunk today stays valid.
- Interpreted: a 0.17 No phase item becomes a held `feature-request` staged doc, since the
  staged doc is the one shape for nascent work.
- The owner, 2026-11-27, on converting scopes: "Since a scope is currently an item, can we make
  the conversion to leave the scope as holding a taken staged item instead?" Fork 4, below, then
  settled it: a scope a spec takes holds that spec alone; one nothing takes holds one staged doc.
- Interpreted: a scope with entries is done only when every entry is; one with none reads as
  today, done when a spec taking it completes.
- Interpreted (worker): a No phase record is `{"entry", "product"}`, one entry each; `No phase/<id>`
  is no ref, and a spec No phase holds says `Scope: No phase`. The update rewrites old `Scope:
  No phase/<id>` lines in specs and notes and keeps each wait on an item, pointed at its held
  entry (1a); placed in a scope, the entry takes the wait with it as `<phase>/<scope>/<entry>`
  (the owner's answer (b) to the bug spec's question 1).
- Interpreted (worker): "one entry held twice" is an entry twice in one list, or a staged doc in
  two places; a spec taking several scopes is held by each, so every spec on trunk stays valid.
- Interpreted (worker): the hook refuses a spec whose `Scope:` line its holder doesn't hold only
  for a spec the commit writes, so a spec from before the holds reads as it did until it is
  written again.
- Interpreted (worker): No phase entries are no step of rig's walk: rig lists them last (ruling
  5), each one question, start it now or place it on the roadmap (the owner's answer (c) to the
  bug spec's question 2). Fold-in asks about a scope holding a spec not yet done
  as about a taken one, since working alone no job ever opens a spec. The gate's refusal of
  `built` on a No phase item is gone with the items.
- Interpreted (worker): `jig staging drop <held file>` takes `--reason "<the owner's words>"`, which
  its commit carries; `jig release` doesn't wait on a staged doc the roadmap holds.
- Interpreted (worker): a metarepo's roadmap holds only its own files, so `jig move-in` carries a
  pararepo's scopes without their holds and leaves its No phase entries, untracking their docs
  at step 2 and naming them; in a pararepo planning from its metarepo, `jig update --sweep`
  refuses, naming the proposal (3a).

- The owner, 2026-11-28, on whether the hook adds a spec's `Scope:` to its scope's `holds` or refuses: "Refuse and name the command". jig's hooks check and refuse; none writes a file.

- The owner, 2026-11-28, on the review's held should-fixes: "1a: keep the wait, pointed at the held entry" (a scope's `after` or `needed_by` on a 0.17 No phase item is rewritten to that item's held entry, `No phase/staged:<file>`, never dropped); and "3a: restore the refusal: propose to the metarepo first" (in a pararepo planning from its metarepo, `jig update --sweep` refuses, as in 0.17, naming the proposal).

- The owner, 2026-11-28, on how 0.17 scopes convert: "phase and scopes are just containers", "only staged and specs are actually items that contain work". So a scope a spec takes holds that spec alone; a scope nothing takes holds one staged doc of its sentence; a scope's `text` is only what the container is for (holds fork 4a).
- The owner, 2026-11-28, on rig: "I do not want no-phase items to be offered first … The earliest scheduled work in a scope in a phase should be offered first. Then rig should show me staged and suggest what might be ready to spec and get my input. Then it should look at no_phase and offer strong placement choices if there are any or just ask. The idea of rig is to get what's ready going then line up more to be ready. Try not to change it too much from what it was before because it worked well."

- The owner, 2026-11-28, on holds fork 2: "a page isn't moving from product a to product b, you're mixing products and repos … the page can move without any scope or roadmap item being affected. The scope still holds a phase and is still tied to one product." So roadmap items never follow a moved page; this reverses 0.16's "its roadmap items follow the page".
- The owner, 2026-11-28, on fork 4: "you wouldn't turn an old scope into both a staged doc and a spec, just stage it and it'll get added to a scope from there."

From the consolidation:
- Interpreted: role-names is built first within the job, so roadmap-holds' skill edits land in
  the renamed skills (`drafter/` where its Touches say `spec/`) and help's text names the new
  ones; each done-when item is kept as its input wrote it.

## Touches
- `plugin/templates/jig/jig.py` (`ROLES`, `jig roles`/`flows`/`next`, the Roles-section reader,
  `jig open`'s kickoff, the update step)
- `plugin/skills/spec/`, `bug/`, `work/`, `review/`, `check/` → `drafter/`, `investigator/`,
  `worker/`, `reviewer/`, `checker/`; `plugin/skills/*/SKILL.md` (briefs and mentions)
- `plugin/scripts/session-start.sh`, `plugin/templates/AGENTS.md`, `AGENTS.md`
- `plugin/templates/jig/rules/*.md`, `plugin/templates/jig/templates/spec.md`
- `scripts/roles_svg.py`, `assets/**`
- `docs/*.md`, `README.md`
- `tests/smoke.sh`, `tests/fixtures/**`
- `.jig/decisions.md`
- `plugin/skills/help/SKILL.md` (new)
- `tests/smoke.sh`
- `docs/commands.md`, `README.md`
- `marketing/FEATURES.md` (untracked here; its row before the feature)
- `plugin/templates/jig/jig.py` (the roadmap records and their check, `roadmap_records` and the
  state derivation, `jig roadmap hold`/`unhold`/`show`/`--json`, `jig staging resolve`/`drop`,
  the hook's staging and `Scope:` checks, rig's next step, the update step for No phase items)
- `plugin/templates/jig/rules/rules-roadmap.md`, `rules-staging.md`
- `plugin/templates/jig/templates/scope.json`, `no-phase-item.json`, `phase.json`, `spec.md`
- `plugin/skills/rig/`, `stage/`, `hubnode/`, `spec/`, `fix/` `SKILL.md`
- `docs/records.md`, `docs/commands.md`

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
