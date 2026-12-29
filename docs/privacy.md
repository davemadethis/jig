# Privacy

What is pushed where anyone can read it can't be taken back. So jig searches every commit and push for
what you wouldn't publish, and refuses it before it leaves the machine.

## What it looks for

In a repo with a remote anyone can read, a commit is refused when an added line, a file name or its
message holds your name, email, home folder, machine username or session id, or names a registered repo
outside this repo's [family](glossary.md#family) by anything but its [token](glossary.md#token). A repo
sharing this one's `head` is named plainly. A line is read with its neighbours, so a name split by one
line break and indentation is found, but not one with a comment mark between.

A push is searched for the same things, in everything the remote doesn't have yet: commits, messages,
tags, file names and branch names. For every remote, public or not, a push is refused when it carries
your own commits made under any name but your GitHub one.

## Identity

`jig privacy identity --apply` saves who you are on this machine: your GitHub name and no-reply address,
which every commit then carries, and the names, emails, home folders and usernames to search for. It
sits beside the [list of repos](registry.md), never in a repo.

## A refused push

A refused push lists each find with what it would read as, and names `jig privacy history`, which
writes a replacements file and a mailmap for cleaning the history and changes nothing in the repo.
Its `--replacements` ends by naming the rule for the one trunk commit after the rewrite that
rewrites the hash on each handoff note's `Commit:` line (`rules-workflow.md`, After a history rewrite).
On the owner's word, `jig privacy --allow <code>` lets that one push through. `refuse_push` makes the code from what is pushed, where to, and what was found, so it allows nothing else.

## What it can't stop

The search runs in the [git hooks](hooks.md#git-hooks), and hooks can't stop everything. `git push --no-verify`, another `core.hooksPath`, a clone where
`install-hooks` never ran, and a file uploaded by hand (a release made with `gh`, a web page) all
skip the search. It reads text only, not binary files or built artifacts. If it can't tell whether a
remote is public, it treats it as public. A chained `pre-push.local` runs before jig's own checks, so
what it uploads itself, as git-lfs does with large files, has gone up even when jig then refuses the push.

## Commands

- `python3 .jig/jig.py privacy` shows what a refused push holds and what to write instead of each find; it changes nothing. `--allow <code> --why "…"` lets that one push through, on the owner's word. `privacy identity` shows the GitHub name and no-reply address every commit would carry on this computer, and the names, emails, home folders and usernames every commit is searched for; its `--apply` sets them and writes the token key once, `--home <path>` adds another machine's home folder. `privacy history` lists every find in every branch and tag of this repo, and in its GitHub releases with `gh`, read-only; `--replacements` writes a history rewrite's replacements file and mailmap to `~/.config/jig/cleanup/<token>/`, never into a repo, and ends by naming the rule for the one trunk commit after the rewrite that rewrites the hash on each handoff note's `Commit:` line (`rules-workflow.md`, After a history rewrite).
