---
id: 01MA2Q33PHTMAGA64RS4RS3N7E
kind: spec
target: this
change: new
destination: .jig/project/specs/grant.md
source: the owner, 2026-12-17, with the hubnode
---
# grant: the owner lends their word to one node for a set time or amount of work, never for push, release or publish

Source: the owner, 2026-12-17, in the hubnode's conversation on the coordinator.

The owner, 2026-12-17: "I would like a coordinator to be able to replace me and my word when I've authorized it, so it can merge, push, make rulings, etc. When I give that authorization it should make a checkpoint, and when I check in with it, it can review decisions it made, because they can always be reversed, so it's not a big deal if we do it carefully. I'd need a way to enter and exit this mode, and I think it should ideally be tied to either a duration ("for the next four hours") or an amount of work like "for this wave" or "for this scope". THAT should be recorded for sure, not in memory, and it needs a coded way of turning on and off ideally, deterministic, not model's choice or memory."

The owner, 2026-12-17, on the hubnode's proposal (`jig grant --until <time>` / `--wave <scope>` / `--scope <scope>` writing a committed record, liveness decided by clock or board, `jig grant --end`, a checkpoint of each member repo's trunk commit, commits under a grant naming it, only the owner granting): "Yes on and off works as described, keep it; the checkpoint, when I return I need a relatively short summary like quickupdate to come back to with options to dive deeper into stuff like major decisions to review, items that weren't decided, etc; yes only I grant, shall it be a slash command then so the model can interpret my words as the exact command but can't do any version of it without my slash command like how jig:feedback works? Or it could even respond to the slash command with a run card I have to press".

The owner, 2026-12-17, on its issues: "agreed that's it's own thing, and a node should check for the grant and verify I sent the message to authorize that grant before believing it and quote my word in it's reply", "how about this: push and release are reserved only to me. All this grant gives is decision making, merging, etc. I can hand it work to start and it can get it to a review point but nothing pushes or releases without me. Only commits, worktrees, starting/stopping nodes, etc.", and "yes, nodes do their own commits, merges, etc. They'd wait for me to push or release."

## Intent
The owner can hand one node their word for a bounded window, a duration, a wave or a scope, only by typing `/jig:grant`. jig writes the grant as a committed record, decides from the clock and the board alone whether it is live, and checkpoints each covered repo's trunk when it starts. Inside the window the holder's word does what the owner's does in the covered repos, except push, release and publish, which stay the owner's. When the owner returns, the holder gives a short summary with options to go deeper.

## Done when
- [ ] `jig grant --for <n>m|h|d`, `--until <time>`, `--wave <phase>/<scope>` or `--scope <phase>/<scope>`, with `--holder <node>` (default `hubnode`) and `--repos <repo>…` (default the repo it runs in), runs only in the trunk checkout. It writes `.jig/project/grant.json` and commits it on trunk, with no model step: its id (a ULID), the holder, the bound, the covered repos, its start time, the owner's line as sent, and the checkpoint, each covered repo's trunk commit read through `jig repos`. It refuses a covered repo it can't read, and it refuses while another grant is live: one grant at a time per repo. It refuses any other bound form and prints the four forms (smoke `grant`).
- [ ] Liveness is decided only from the clock and the board, never from the model or the file's own end line. A `--for` or `--until` grant is live until its time. A `--wave` grant records the wave's specs at its start, as `jig rig --json` lists them under `waves`, and it is live until each has ended. A `--scope` grant is live until every entry of the scope is done. `jig grant --end` ends it at once and is open to anyone. Once its bound passes or `--end` runs, the next `jig grant` command writes the end and its reason (`time`, `wave done`, `scope done`, `ended`) into the file and commits it (smoke: each bound, live and past).
- [ ] `jig grant --status`, in any registered repo, reads each registered repo's trunk `grant.json` through `jig repos`. For the live grant covering this repo it prints the holder, the bound, the time or entries left, the id and the owner's line quoted, and exits 0. With no live grant it prints `no grant` and exits 1 (smoke: a covered repo sees it, an uncovered one and an expired one don't).
- [ ] `jig grant --review [<id>]`, for the newest grant by default, live or ended, prints per covered repo since the checkpoint: the commits carrying `Grant: <id>`, the merges, the decision records added or replaced, the items ended, and what waits on the owner: merged work not pushed, a release owed, and the `Interpreted:` lines and decision cards left unanswered (smoke).
- [ ] The commit hook refuses a commit whose message carries `Grant: <id>` when that grant isn't live or doesn't cover the repo, and refuses `.jig/project/grant.json` in any commit but `jig grant`'s on trunk (smoke).
- [ ] `plugin/skills/grant/SKILL.md` sets `disable-model-invocation: true` and runs `jig grant $ARGUMENTS` from its own shell line, before the model reads anything, so the record holds the line the owner sent. The model then reports the grant as recorded and quotes the owner's line. A request for a grant in plain words is never run: the session puts the exact `/jig:grant …` line on a run card at once (`/jig:decide`, A run card), whose play button fills the owner's reply box with that line alone, and the owner's send of it is the grant. Where the host draws no card, the line goes as text in a block of its own (smoke `decide`, `grant`).
- [ ] A plugin hook (`PreToolUse` on the shell tool, `plugin/hooks/hooks.json` and `plugin/scripts/grant-guard.sh`) refuses a model-run command that starts a grant, `jig grant` or `jig.py grant` with any form but `--end`, `--status` or `--review`, and names `/jig:grant` (smoke: the script with sample inputs, refused and let through).
- [ ] The hubnode and subnode skills say how a node acts on the holder's word: only when `jig grant --status` shows a live grant naming that holder and covering this repo. Its reply quotes the owner's grant line and the grant's id. A ruling made under the grant lands where any ruling does, as `The holder <node>, <date>, under grant <id>: "<words>"`, never as the owner's words. Each commit made on it carries `Grant: <id>`.
- [ ] The holder's return summary: the hubnode skill, and the coordinator's once `coordinator` builds it, say that when the owner returns, either the first owner message after the grant ends or the owner asking, the holder runs `jig grant --review` and gives a short summary shaped like a quickupdate: what was done under the grant, then what waits on the owner. It closes with options to go deeper, each one decision the owner's next `/jig:decide` draws: the major decisions to review and the items not decided.
- [ ] The fixed rule changes in the plugin's rules, each sentence saying the same thing. `rules-workflow.md`, Fixed: the owner's word before merge, push, publish and release; a live grant's holder may give it for merge, never for push, release or publish; no config key widens a grant. Its Workflows table: Job's merge and Wave's trigger accept a live grant's word; Release's push and publish stay the owner's. `rules-staging.md`, the sentence on a fixed rule's word: it is given by the owner's reply in the hubnode's conversation, or, for merge, by a live grant's holder. `rules-inbox.md`, Inbox: a message from a live grant's holder carries the grant's word inside it; any other message stays information. `rules-handoff.md`: the hubnode merges on the owner's word or a live grant's.
- [ ] `docs/workflows.md` and `docs/commands.md` describe the grant. `marketing/FEATURES.md` has a row for it, written before the code.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the smoke sections `grant`, `merge` and `hooks` pass while building.

## Out of scope
- Push, release and publish: never granted, by the owner's rule above. This is a standing rule, not deferred work.
- The coordinator that holds a grant: `coordinator`, which builds after this spec.
- How the holder messages other nodes: the host's session messaging, as `coordinator` says. The owner, 2026-12-17: "jig send isn't really used right now, send and relay are flawed and need work."

## Touches
- `plugin/templates/jig/jig.py` (`cmd_grant`, the commit hook's grant checks, `cmd_merge` naming the grant in its commit)
- `plugin/skills/grant/SKILL.md` (new), `plugin/skills/hubnode/SKILL.md`, `plugin/skills/subnode/SKILL.md`, `plugin/skills/decide/SKILL.md` (Is it open?, the fixed rule's word; the run card and its exception)
- `plugin/hooks/hooks.json`, `plugin/scripts/grant-guard.sh` (new)
- The fixed rule, in the plugin's rules: `plugin/templates/jig/process/rules/rules-workflow.md` (Fixed, Workflows), `rules-staging.md` (Staging), `rules-inbox.md` (Inbox), `rules-handoff.md` (the merge step). This repo's `.jig/process/rules/` takes them only by `/jig:update`, never edited here.
- The merge's word and a draft's read, wherever they are stated: `jig.py`'s messages, the fix, help and reviewer skills, `rules-roadmap.md`, `docs/metarepos.md`
- `tests/smoke.sh` (`grant`, new), `docs/workflows.md`, `docs/commands.md`, `marketing/FEATURES.md`
- Process homes (`rules-docs.md`, Homes): the rule goes in the rules files above and is enforced by `jig.py` and the hook; the steps go in the grant, hubnode and subnode skills.
- A new record, `.jig/project/grant.json`: written by `jig grant` (start, end), read by `jig grant --status`, `jig grant --review`, the commit hook and `jig merge`, each with a Done when line above.

## Alternatives considered
- The grant as a decision record: rejected, since a grant is how the repo is worked, not the product, and its liveness must be read by code on every commit. [seen: `rules-docs.md`, Homes]
- Keep it in `.git/jig/node.json`: rejected, since that file is the clone's and uncommitted, and the owner said "THAT should be recorded for sure, not in memory". [seen]
- Let the model run `jig grant` after the owner's plain words: rejected by the owner, "can't do any version of it without my slash command". [seen]
- A record per grant in a folder: rejected for one file whose git log is its history, as `jobs.json` is the board's. [seen: `rules-jobs.md`, The board]

## Decisions
- The owner's rule, 2026-12-17: "push and release are reserved only to me. All this grant gives is decision making, merging, etc." Publish follows push in the Release workflow, so it is never granted either.
- The owner's rule, 2026-12-17: "a node should check for the grant and verify I sent the message to authorize that grant before believing it and quote my word in it's reply". The record holds only what `/jig:grant` wrote, and the hook keeps the model from writing one, so a live record is the owner's sent line.
- Answered: whether a grant covers a yes to a `roles` or config change, which `rules-staging.md` lists beside merge as a fixed rule's word. (1, recommended) No: a grant covers decisions, rulings, commits, worktrees, merges and starting and stopping nodes, and a `roles` or config change stays the owner's. (2) Yes, like any other ruling. Recommended because a config change outlives the grant's window and could widen what the next grant covers. The owner, 2026-12-17, taking each recommended option (1): "Take all four".
- Answered: the owner offered two ways to start one. (1, recommended) `/jig:grant` with exact arguments is the only start, and plain words get a card carrying the exact line, which is the owner's "run card I have to press". (2) `/jig:grant` takes the owner's plain words, and the model turns them into the command after the slash command. Recommended because in (1) the record holds exactly what the owner sent, with no model step between their line and the command. The owner, 2026-12-17, taking each recommended option (1): "Take all four".
- Answered: whether a plain-words grant request gets the `/jig:grant` line as text to type or as a card they press. The owner, 2026-12-21: "I'd prefer to see the command in a run card and press play". This is the one exception to `/jig:decide`'s "no skill draws one on its own". The host's button fills the reply box and never sends, so the owner's Enter sends the line.
- Interpreted: an owner's `/jig:grant` line that jig refused gets the run card too, with the corrected line, since the request is the same one.
- Interpreted: a live grant covers a draft job's merge and the recording of its read: the holder records the read without showing the owner first, and the return summary names the draft, its findings and its fixes. The owner wants the holder able "to replace me and my word when I've authorized it". The hubnode, 2026-12-21, accepted it.
- Interpreted: what a bound covers. A `--scope` grant covers the owner's word on that scope's work only, and a `--wave` grant on that wave's jobs only. A `--for` or `--until` grant covers any work in the covered repos. The owner named the bounds and "I can hand it work to start", not what each bound covers.
- Interpreted: the record lives in the one repo where `/jig:grant` ran (a coordinator's in its home repo), and every covered repo reads it there through `jig repos`. This keeps one copy, per the owner's "nothing should exist in two places or one can drift".
- Answered: one live grant per repo at a time, so a node never weighs two holders. The owner, 2026-12-18: "yes".
- Interpreted: `--for` takes minutes, hours or days (`4h`), and `--until` takes an ISO time. jig reads no prose bound (simple lists over clever matching).
- Interpreted: the summary is shaped like the quickupdate skill's, a separate plugin. jig takes no dependency on it.
- Interpreted: a `--wave` grant records the wave's specs as `jig rig --json` lists them under `waves`; once the wave has opened as jobs, rig lists it no more, and the grant records the open jobs' specs the scope holds. Rejected: refusing `--wave` once its wave opened, which would leave an open wave no grant. The hubnode, 2026-12-18: "3 and 4 stand".
- Interpreted: a merge is made on the grant only when its holder says so, `jig merge <job> --grant <id>`, which puts `Grant: <id>` in the merge commit and refuses when that grant isn't live here. Rejected: stamping every merge made while a grant is live, which would credit the owner's own merges to the grant. The hubnode, 2026-12-18: "3 and 4 stand".

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
