# Hooks

jig keeps its prose short and puts what must not be skipped into hooks. A rule an agent reads
in a prompt is a polite request. A rule a git hook checks is a refused commit. There are two
sets of hooks: git hooks the checker installs in your repo, and plugin hooks Claude Code runs.

## Git hooks

`python3 .jig/jig.py install-hooks` writes six git hooks. Each one runs [trunk](glossary.md#trunk)'s copy of `jig.py`,
so a branch can't weaken the rules it's judged by.

- **pre-commit** and **pre-merge-commit** check that git's name and address are your GitHub ones
  (once `jig privacy identity` has saved them), then run the rules on what's staged. The [privacy search](privacy.md) runs on what is staged. A commit outside the
  [job](glossary.md#job)'s files, a scarce number the branch doesn't hold, a [workaround](glossary.md#workaround) with
  no workaround record, or a code file no [system](glossary.md#system) claims is refused, with the reason.
  So is a new Markdown file under `docs/` or at the root with no [home](pages.md#homes); under `docs/`, one the systems map doesn't name needs an Invariants section. The refusal says where a note
  and a report go. One the repo already had is listed by `jig survey` and never refused.
  So is a change to a file under a `.jig/product/cites.json` row's `guards` that the row's stamp
  doesn't answer (C1), and, in a repo whose config sets `held`, a changed page with no line in the
  changelog (C2).
  In a private repo that [exports](export.md), a commit that leaves a tracked file in
  neither or both of an entry's selection and its `private` list in `.jig/product/exports.json` is
  refused, naming each file. So is an entry that can't be read (an unknown key, a system the map
  doesn't hold, a pattern that is no regular expression), one that selects a file in `.jig/` or outside its `root`, two
  whose `root` folders are the same or nested, and one whose `visibility` isn't its target's. A config whose
  [family](glossary.md#family) keys don't fit (`.jig/process/rules/rules-repos.md`) is refused too:
  `head` beside `family` or `docs_only`, no `visibility`, a `publics` key, and
  `kind`, `type`, `members`, `meta`, `paras`, `pair` and `side`, each named with its hand step; so is a
  `firmware` other than true. While trunk's config holds one of those seven, every other commit and
  every push is refused until they are gone.
  In a repo with a [database under the data rules](data.md), so is a
  [destructive migration](data.md#destructive-migrations) without the owner's words and a restore point, a migration holding `jig development`, the development database's mark (D19).
- **commit-msg** runs the privacy search on the commit message. On trunk, a commit that
  deletes an item the roadmap holds must say how it ended, in the subject `jig staging resolve|drop`
  or `jig item split|join` writes. A message carrying `Grant: <id>` is refused when that
  [grant](grants.md) has ended or doesn't cover this repo, and a commit changing
  `.jig/project/grant.json` is refused unless `jig grant` made it on trunk.
- **pre-push** refuses every push made from a worktree, whatever it sends: only the trunk checkout
  pushes. There it runs the privacy search on what the remote doesn't have yet, before anything is sent. It also checks what a metarepo pushes to trunk.
  The hubnode's push of trunk also deletes the remote branch of each merge it carries that was
  finished by hand, when the merge holds the branch's tip, and only that tip. In a private repo
  that exports it refuses any push to a remote anyone can read, whatever the push holds: its
  publics are written by `jig export`, never pushed from it.
- **post-checkout** runs `.jig/process/scripts/setup.sh` in a new worktree. It warns when the trunk
  checkout has moved off trunk.
- **post-merge** runs the setup script again after a merge.

A repo that already had hooks keeps them: jig chains each one as a `.local` hook beside its own. `hook_text` makes each hook's text. `install-hooks` writes them, and `jig init` and `jig update --apply` do the same.

## Plugin hooks

The plugin's whole hook config is `plugin/hooks/hooks.json`, and it's short enough to read in a
minute. It has six hooks:

- **Before a shell command the agent runs**, it refuses one that starts a
  [grant](grants.md) (`jig grant` with any form but `--status`, `--review` or `--end`),
  naming `/jig:grant`, the line the owner types to start one.
- **After an edit**, it runs the repo's own `.jig/process/scripts/format.sh`.
- **When the agent stops**, it runs the repo's own `.jig/process/scripts/check.sh`, the quick level.
  A repo with nothing to check has no `check.sh`, and the hook runs nothing. Nor does it when the
  [quick check](queue.md#the-quick-check) has passed on the same files, in any worktree.
  A failure there (exit 2) sends the agent back. If the agent was already sent back and no file
  has changed since the check failed, the turn ends, with a message saying why the check
  fails. Changed files that still fail send it back again, and so does the next turn.
- **When the hubnode stops** on a turn you began, in the trunk checkout, it refuses once to end
  the turn while a wave has started and one of its specs has no worker recorded, naming each. The
  hubnode starts it and runs `jig wave started <spec>`, or gives the reason with `--not`. jig can't
  see sessions, so the record is the hubnode's word. A turn an event or another session began is
  never refused. Nor is the same turn twice. Another session you type to in the trunk checkout
  sees both too: they say only the hubnode acts on them, and it just ends its turn again.
- **With each prompt** you type, in the trunk checkout, it names the same specs in one line for each
  started wave. With any prompt there, it prints a count of unread messages in the
  repo's [inbox](glossary.md#inbox). It moves nothing. In a clone where a watcher has run it also runs
  `jig watch --owner`: you spoke, so the watcher may wake the session again, and it names the
  questions for you no message has answered yet. A prompt you didn't type (a background
  command's exit notice, another session's message) fires this hook too, and doesn't run that.
- **At session start**, it prints one line naming the session's [node](glossary.md#node):
  [hubnode](glossary.md#hubnode) or [subnode](glossary.md#subnode), and which job. A session
  that lost its instructions to compaction is told again. It runs in any repo with a `.jig/`
  folder, and it only reads and prints.

## Opting in

Claude Code warns about every plugin with hooks, because hooks run shell commands as you.
Two of these need no opt-in, since they run nothing of the repo's: the one before a shell command, and the one at session start, which reads and prints one line. The others run only in a repo that opted in.
`python3 .jig/jig.py install-hooks` writes the opt-in marker, `.git/jig/enabled`. Git never clones `.git/`, so a repo you fetched can't turn itself
on and get its scripts run.

## Commands

- `python3 .jig/jig.py install-hooks` rewrites the hooks.
- `python3 .jig/jig.py rules` runs the rules here, as the hook does.
- `python3 .jig/jig.py hook <name>` is what each git hook calls. Nobody types it.
