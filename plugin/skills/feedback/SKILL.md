---
name: feedback
description: Report a bug in the jig tool itself (.jig/jig.py, its rulesets in .jig/process/rules/, its hooks, or a skill), or in the tool of another flavor of jig, for the owner of its repo. Use when the tool, not the repo's code, misbehaved. Changes nothing in the repo.
disable-model-invocation: true
---

Runs only when the owner asks for it. A session that finds a bug in jig says what broke and
tells the owner; it never starts this on its own.

This is a wrapper: it loads the investigator (`/jig:investigator`), pointed at the tool, and stages what
it finds. The owner decides which one applies; don't guess.

**Which tool, and whose repo.** Look at the top of this repo for `.jig`, `.cjig` or `.fjig`, the one that
holds `process/config.json`. Two or more: stop, naming them. None, and no `--target`: stop, saying
so. It gives the flavor, and the report is on that flavor's tool: with `.cjig`, read `.cjig/cjig.py`
and `.cjig/process/` wherever the text below names `.jig/jig.py` and `.jig/process/`. The target is
the repo registered under the flavor's name, `jig`, `cjig` or `fjig`. `--target <reponame>` names another repo in its place, and the report is on the tool that
repo owns. In a repo with no `.jig/jig.py`, run jig's commands from the plugin's copy,
`${CLAUDE_PLUGIN_ROOT}/templates/jig/jig.py`.

Load `/jig:investigator` and investigate exactly as it says — whys, givens tagged `[seen]`/`[assumed]`,
one layer up, workaround or correction, spec — reading `.jig/jig.py`, `.jig/process/rules/`, the
hook output, and the skill involved. Its spec is not written into this repo: it becomes the
staged report below.

Then:

1. Write the report as a staged file, `feedback-<date>-<slug>.md`, the slug a few words
   naming the issue, with no repo, person or session in it: a spec's `Source:` line quotes the file name. Never overwrite a staged file: if the name is taken, pick another slug.
   One section per issue, each with the five steps and a "done when" the plugin owner can
   test. Its header has no `id:` line: `jig item id` gives the report its id when it lands in
   the target. The header is below, as written for jig. For another target, `target:` and
   `destination:` name it, and `from:` goes by its family. In a repo on another flavor, `source:` says
   so (`a repo on cjig`). For another flavor's tool, the last line is `cjig_version:` or `fjig_version:`, the same hash of the launcher the bug was met in:

   ```yaml
   ---
   target: jig
   kind: feedback
   change: new
   destination: a fix in jig
   source: <date> / a repo on jig
   from: <this repo's token, from `jig repos`, unless it is of jig's family>
   jig_version: <first 12 hex digits of `git hash-object .jig/jig.py`>
   ---
   ```

2. Find the target with `python3 .jig/jig.py repos` (it reads `~/.config/jig/`). It is
   the entry with the target's name or alias, or the one whose own name (`name` in its
   `process/config.json`) is the target's. Request access to each folder you
   need with the host's folder-access tool (in the Claude desktop app,
   `request_directory`), `~/.config/jig/` first if you can't read it; if the host has none, ask
   the owner to add the folder to the session. Never stop at "no access": the folder is the
   owner's to grant. If it is registered, write the file into `project/staging/` in its dotfolder,
   `<its path>/.jig/project/staging/` for jig (request exactly that folder). If that
   folder isn't there, say so and suggest that repo's own update, `/jig:update` for jig, and don't create it. Then, or when the target isn't registered,
   write the report into the `feedback/` folder beside your repos list (`repos.json`'s folder;
   `~/.config/jig/feedback/` by default), requesting that folder the same way. Never a temp
   folder: reports there were lost when it was cleared.
3. Print the path. The report waits there until the target's own fix skill, `/jig:fix` for jig, runs in that repo.
4. Stop. Do not edit the launcher or its rules, do not add a `WORKAROUND:` or a workaround record, do not commit.
   If the job is blocked, say so and ask the hubnode to park it.
