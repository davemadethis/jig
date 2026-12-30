# 🔩 jig

AI coding agents are fast, and they drift. They skip the plan, fix the symptom, wave a review
through, and step on each other when two of them share a repo. A woodworker solves the same
problem with a jig: clamp the work in place once, and the cuts come out the same each time.

So that's what this is. A short written [spec](docs/glossary.md#spec) before building, a bug
looked into before it's fixed, and one review per [handoff](docs/glossary.md#handoff) from a
reader who never saw your reasoning. Parallel sessions each get a [job](docs/glossary.md#job)
with its own files, and a git hook refuses a commit outside them. The hooks run
[trunk](docs/glossary.md#trunk)'s copy of the rules, so no branch can weaken them. I built it
for prototyping software and firmware with Claude Code, but the checker runs fine without
Claude Code.

## 📦 Install

You need git, Python 3.9 or newer, and Claude Code. The repo half needs only git and Python.
It runs on a Mac, Linux and Windows. It was tested on Windows 11, but updating an older repo
there is untested. On Windows, use Git for Windows' bash; you don't need WSL.

```sh
claude plugin marketplace add davemadethis/jig
claude plugin install jig@davemadethis
```

To try it for one session without installing, clone this repo and run
`claude --plugin-dir ./jig/plugin`.

Already on jig? Run `/jig:update` in each repo. It refreshes jig's own files and the hooks,
converts nothing, and its dry run lists each step you have left by hand. A repo below 0.22.0
updates to 0.22.0 first.

A repo's config says its `visibility`, the `publics` it exports to, whether it holds docs only
(`docs_only`), and the `head` of its [family](docs/glossary.md#family); the head names the `family`.
Coming from an older version, write them by hand from the release notes' steps, the head first.

## 🧭 A first job

We'll walk one small job from start to finish, in a repo with a `src/app.py` and a `src/other.py`.

**1. Set up.** You run `/jig:init` in the repo, and tell it whether the repo is public or
private. It writes a hidden `.jig/` folder (the checker, the rulebook, the
[board](docs/glossary.md#board), an empty [roadmap](docs/glossary.md#roadmap) and the product's
promises) and installs the git hooks. Inside `.jig/`, `product/` holds what you decide about the
product, `project/` holds the plan and the work in it, and `process/` holds how the repo is
worked. Your root gets a short `AGENTS.md` and a one-line `CLAUDE.md`. Commit what it wrote. Lost
later? `/jig:help` names the few commands you type, and the one the repo needs now.

**2. Write the spec.** You run `/jig:drafter greeting`, and describe the task. It writes
`.jig/project/specs/greeting.md`: what the task is, the files it touches, and how you'll know it's done.
You read it, fix what it got wrong, and commit it.

**3. Open the job.** Your session is the [hubnode](docs/glossary.md#hubnode): the one that owns
trunk, the board and every merge. It opens the job, which may change
only `src/app.py`:

```sh
python3 .jig/jig.py open greeting --spec .jig/project/specs/greeting.md --owns src/app.py
git add .jig/project/jobs.json && git commit -m "open greeting"
```

That makes a branch and a worktree at `.git/jig/worktrees/greeting`, and prints a kickoff
naming both. The board is committed on trunk, because the hooks read trunk's copy.

**4. Build it.** The hubnode starts a second session in that worktree with the kickoff, without
asking you first. That's a [subnode](docs/glossary.md#subnode), the worker
[role](docs/glossary.md#role). Say it edits `src/app.py`, and also strays into `src/other.py`.
The commit is refused:

```
$ git commit -am "greet"
jig: R3 src/other.py is not job greeting's: ask the hubnode to add it to shares
```

The subnode puts `src/other.py` back and commits again. If the job really needs that file, the
hubnode adds it with `python3 .jig/jig.py share greeting src/other.py`.

**5. Review.** The worker starts `/jig:reviewer` as a subagent, in a fresh context: it sees the
diff, the spec and the rules, and none of the conversation. The reviewer records its own verdict
in the review checkout, so the worker can't change it. The record says the reviewer's
[tier](docs/glossary.md#tier) and [effort](docs/glossary.md#effort), and how many blocking
findings it left:
`python3 .jig/jig.py reviewed --tier 2 --effort 2 --blocking 0`.

**6. Hand off.** The worker runs `python3 .jig/jig.py handoff`, which writes a note naming
the reviewed commit. The subnode fills in every heading of the note and commits it. That's the
[handoff](docs/glossary.md#handoff).

**7. [Gate](docs/glossary.md#gate).** The hubnode runs `python3 .jig/jig.py gate greeting`. It
sets up a scratch checkout of that commit with trunk merged in, and prints the complete check
to run there.

**8. Check.** The hubnode starts a checker, which runs that printed check in the scratch
checkout. When it passes, the subnode records it there, with the checker's tier and
effort:
`python3 .jig/jig.py checked --tier 3 --effort 4 --seconds <s>`. Then the hubnode runs
`python3 .jig/jig.py mark greeting gated`, which commits `.jig/project/jobs.json` on trunk.

**9. Merge.** On your word, the hubnode runs `python3 .jig/jig.py merge greeting`. The job's
entry leaves the board in the merge commit. Its worktree and branch go away, and so does
its branch on your remote. A push waits for your word too, and it runs in this checkout: the
hook refuses one made from a worktree.

Every step above belongs to a [workflow](docs/glossary.md#workflow), and each subnode takes one
role in it. At any point, `python3 .jig/jig.py next` says what each job needs next and who
takes it.

## 🛠️ Beyond one session

- **Waves.** `/jig:wave` plans several jobs at once: what would collide, the files they share,
  and the sessions it takes. On your yes, it starts every worker. A worker whose job has to wait
  reads its spec and sends a short plan first. [More](docs/rig.md#waves).
- **Designers and sketchers.** A [designer](docs/glossary.md#designer) is a design session for a
  repo, or for one product in it, kept outside the repo. It keeps your running record of what
  it designs and never edits the repo. A [sketcher](docs/glossary.md#sketcher) sketches for one
  designer. Either one stages a ready sketch, on your word. Start one by saying "you're the
  sketcher for the widget in fw".
- **Privacy.** In a repo with a public remote, your name, email, home folders, machine
  username and session ids never enter a commit. Your other repos appear only as a token,
  `repo-` and 8 hex digits, unless their configs name the same family head as this one's. The
  commit hook checks what each commit adds, and pre-push checks again.
  `jig privacy history` lists what older commits already hold. [More](docs/privacy.md).
- **Exports.** A private repo can publish one or more public repos. `jig export` writes each
  release into a public clone as one commit, with its private parts cut, and never pushes. A
  release that changes nothing in a public leaves that public alone.
  `/jig:publisher` reads that diff before you push it. [More](docs/export.md).
- **Grants.** `/jig:grant` lends your word on merges and rulings to one session for a while:
  for a few hours, until a time, or until a wave or a scope is done. A push still waits for you.
  [More](docs/grants.md).
- **Coordinators.** When a change crosses the repos of a family, a coordinator session settles
  it with each repo's hubnode, then sees it carried out. `/jig:introduce` connects the sessions
  you tag. [More](docs/workflows.md#coordinators).
- **Decisions.** `/jig:decide` puts every decision waiting on you in one card, with a
  recommended answer for each, and turns your picks into one reply.
- **Steps for you to do.** `/jig:walkthrough` takes the steps a session just handed you and gives
  them to you one at a time. `/jig:usher` sets up hosting, data, secrets and other modules from a
  template repo of your own, and shows each command before it runs.
- **Firmware.** Set `"firmware": true` in a repo's config, or list a board, and it gets rules for
  memory, stacks and interrupts, with a check on its C files and the built image.
- **Databases.** Set `data` in a repo's config and it gets a standard for its PostgreSQL
  database: names, table shapes, privacy and security. `jig schema check` reads the schema and
  names each rule it breaks. `jig schema setup` marks your development database, and with
  private data listed, `jig schema check` refuses a database without that mark. The hook
  refuses a migration that drops or deletes until it has your quoted word and a restore
  point. [More](docs/data.md).

## 📚 Read more

- **The work.** [Jobs](docs/jobs.md): owned files, the rules and merge. [Reviews](docs/reviews.md): handoff, review and gate. [Workflows](docs/workflows.md): [nodes](docs/glossary.md#node), roles, and who takes each step. [Rig](docs/rig.md) and its waves, [Grants](docs/grants.md), [Queue](docs/queue.md), [Release](docs/release.md) and [Export](docs/export.md).
- **What a repo keeps.** [Board](docs/board.md), [Systems](docs/systems.md), [Pages](docs/pages.md), [Decisions](docs/decisions.md), [Roadmap](docs/roadmaps.md), [Items](docs/items.md), [Staging](docs/staging.md) and [Data](docs/data.md).
- **Several repos.** [Family](docs/family.md): repos sharing decisions and one roadmap through a [metarepo](docs/glossary.md#metarepo). [Registry](docs/registry.md), [Cites](docs/cites.md), [Messages](docs/messages.md), [Designers](docs/designers.md) and [Interoperability](docs/interoperability.md).
- **Getting in and staying current.** [Update](docs/update.md), [Survey](docs/survey.md), [Privacy](docs/privacy.md), [Firmware](docs/firmware.md) and [Base](docs/base.md).
- [Commands](docs/commands.md): every skill and checker command.
- [Hooks](docs/hooks.md): what runs, when, and why it's safe.
- [Glossary](docs/glossary.md): every jig term, and what it isn't.

After init, the rulesets in `.jig/process/rules/` hold every rule the hooks enforce.

**On trust.** All but two of jig's plugin hooks run only in a repo that opted in, with a marker git
never clones. The session-start hook only reads and prints one line, and the one before a shell
command only refuses a grant you didn't type. [More](docs/hooks.md).

## 💬 Feedback and working on jig

This is a personal tool, built in the open. Issues and discussion are on GitHub. If jig
misbehaves in your repo, run `/jig:feedback`. It looks into the cause and writes a report, without
patching your copy.

To work on jig itself, start with `AGENTS.md`. This repo runs jig on itself: `.jig/` is the
installed release, and `plugin/` and `src/jig/` are the code you edit. `bash tests/smoke.sh` runs
every rule end to end in throwaway repos.
