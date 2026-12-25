---
id: 01MA26XHVXE525NMRH4C70X7T5
kind: spec
target: this
change: new
destination: .jig/project/specs/setup-config-access.md
source: the owner, 2026-12-05, and two reports from a repo on jig, 2026-12-08, investigated 2026-12-10 (staged as setup-config-access.md)
joined-from: 01MA2X6699GRMWX38GG6QX84F2, 01MA2X66MW22S903ZKYX5TXP5Y, 01MAHHGT0FFGD6KA1T2CSY5XZQ
---
# setup-config-access: a stored path is found where this host keeps it, never saved that way, and the designer's and sketcher's setup ask for jig's config

Source: the owner, 2026-12-05, and two reports from a repo on jig, 2026-12-08, investigated 2026-12-10 (staged as setup-config-access.md)

Source: the owner, 2026-12-05, in a designer session for another repo (jig-?setup-config-access): "You may access jig config, ask for permission and it will be granted. Stage a spec to jig to update the designer and sketcher setup commands to ask for access to jig config noting the user will grant it."
Source: a repo on jig, 2026-12-08 (jig-?feedback-2026-12-08-designer-pointer-path-in-cowork): "in Cowork the designer command can't write the owner's real path, so every designer hand-edits the repos list"
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-designer-pointer-path-in-cowork.md)
Source: a repo on jig, 2026-12-08 (jig-?feedback-2026-12-08-stored-paths-translate-at-use): "a stored `/Users/...` path is read as a path on whatever host runs the command"
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-stored-paths-translate-at-use.md)
Source: a repo on jig, 2026-12-21, issue 2: "`from: <this repo's token>` has no rule when the machine has no token key"; `jig repos` printed no tokens and no hint (staged as feedback-2026-12-21-report-header-template.md)
Source: a repo on jig, 2026-12-22: "the sketcher skill says to run `jig.py sketcher`", which six sketcher sessions couldn't, "so each made its folder by hand. One of them overwrote another's `note.md`." (staged as feedback-2026-12-22-cloud-session-cannot-run-jig.md)

The owner, 2026-12-05, after a session said the `designer` command could not run in it: "Part of the designer command is that you're supposed to create that local folder and organize the files that according to the designer's definition in jig, is that not correct? This work should be completed already unless you can explain why its best that it wasn't. Perhaps we need to update that spec we staged to jig."

The owner, 2026-12-05, on the stager's proposed addition (the by-hand steps, under Correction): "amend and stage."

The owner, 2026-12-08, about the designers' folder request: "You just had to ask for permission and Im' guessing the skill didn't tell you to ask for it."

The owner, 2026-12-08, on a session's proposed fix (read a stored path, find where this host mounts it each time it is used, never save what was found): "That's a good fix"

Both reports came from a Cowork session: the Claude desktop app, a cloud session linked to the owner's computer. Both ran jig 0.20.0; main's `jig.py` is the same as 0.20.0's (00efc31).

## Why

1. Why did every designer started in Cowork have its pointer written by hand? `jig designer` can't make its folder at the stored `/Users/...` path there, and given the mounted path it saves that instead.
2. Why? Every command takes a stored path to be a path on the host running it. That host sees the owner's folders only where it mounts them.
3. Why does a wrong path fail quietly? Nothing says where this host keeps the owner's folders, and a path that isn't there falls through to a default: orthorepo, `on request`, nothing staged, a fresh mkdir.

The root: jig has no step between the path the list stores (the owner's machine's) and the path on this host, and no state for "can't read it here".

## Givens
- [seen] (a repo on jig, 2026-12-22) The shell on the owner's computer mounts each granted folder flat, at `$HOME/mnt/<its folder name>`, so granted folders share no prefix there. A1's other half, how a second folder with the same name is mounted, is still unknown. The map doesn't depend on it: each pair is a granted folder and the mount its request made.

Reproduced on this computer at 00efc31 with the worktree's `plugin/templates/jig/jig.py`: a throwaway `HOME`, `XDG_CONFIG_HOME`, `XDG_STATE_HOME` and `JIG_CONFIG`; a repos list naming a metarepo, its pararepo and an orthorepo at `/Users/<x>/code/...`, with designer pointers at `/Users/<x>/Designers/...`, none of which exist here; the same checkouts and folders under a fake `$HOME/mnt/<name>`.

- [seen] `jig repos` prints the metarepo and the pararepo as `ortho`, each with `(missing)`. Listed at their mounted paths, the same checkouts print `meta` and `para`.
- [seen] `load_repos` reads each entry's kind from its checkout (`kind_of(config_here(Path(e["path"])))`); a checkout that isn't there gives an empty config, and an empty config is an orthorepo's. That kind is read by `jig repos` and the read marks only.
- [seen] `jig designer <repo>` and `jig sketcher <repo> --name s1`, with the stored pointer under `/Users/<x>/`, exit 1 with a Python traceback: `PermissionError: [Errno 13] Permission denied: '/Users/<x>'`. Nothing is written. This is the report's Mac-side shell, which can't create `/Users`.
- [seen] With the pointer stored at a path this host can create, `jig designer` makes the whole tree there and exits 0. It prints `created: record/, drafts/, staged/, handoff.md`, marks the metarepo `on request`, says `staged in <repo>: nothing`, and says the repo has no staging or inbox folder ("`jig update` there adds it"). Every one of those facts is wrong. A container that may create any path would do the same.
- [seen] `jig sketcher` likewise makes `sketches/s1/note.md` at the stored pointer and marks the pararepo `on request`. With paths that match, the same command marks it `reads: a pararepo of <metarepo>`.
- [seen] `jig designer <repo> --folder $HOME/mnt/designers/<repo>` saves the mounted path as the pointer: `Path(folder).as_posix()` (`cmd_designer`).
- [seen] Without `JIG_CONFIG`, a list mounted at `$HOME/mnt/jig` isn't found: `jig repos` prints "no repos in …: jig repos add", `jig designer` refuses the repo as unknown, and `jig repos add` in a mounted checkout writes a second list in this host's home, holding the mounted path.
- [seen] `JIG_CONFIG` moves `repos.json`, `identity.json` and the `feedback/` folder together: each is `repos_file().parent / …`. `jig repos` printed the feedback folder under the mounted config folder.
- [seen] In a mounted checkout, with the list naming it at its stored path: `jig repos` shows no `← here`; `jig repos which` prints the stored path; `jig repos add` refuses: "<repo> already names /Users/<x>/code/<repo>".
- [seen] In a mounted jig repo, `jig inbox` moves a message addressed to the repo by its listed name into `misaddressed/`: "is to rx, not this repo". With the repo listed at its mounted path, it delivers the message.
- [seen] In the same repo, `jig staging resolve` of a file targeted at the repo by its listed name refuses: "rx is listed at /Users/<x>/code/rx, but that isn't a jig repo (no .jig/): fix it with `jig repos add rx <path>`". Followed in a mounted checkout, that advice would save the mounted path. Listed at its mounted path, the file lands.
- [seen] Each of these compares a stored path with this checkout, or reads one: `cmd_repos`, `is_here`, `in_family`, `addressed_here`, `this_repo_names`, `cmd_inbox_check`, `privacy_terms`, `repo_matches` (through `repo_identity`), `print_read_marks`, `cmd_designer`, `cmd_sketcher`, `designer_sharers`, and everything reaching a repo through `repo_path` or `family_loc` (31 and 10 call sites).
- [seen] `family_loc` and `meta_checkout` already return nothing for a checkout that isn't there, and their callers say it "can't be reached". `forward` refuses a target that isn't there. Those are the readers that already treat an unreadable path as unreadable.
- [seen] `~/.config/jig/queue.json` and the queue's state hold settings and locks for one machine, and no stored path.
- [seen] The designer's and sketcher's Starting, step 1, already say to request `~/.config/jig/` with the host's folder-access tool. Neither says the owner will grant it. `/jig:stage` and `/jig:feedback` say "Never stop at "no access": the folder is the owner's to grant."
- [seen] The README promises Python 3.9 or newer. `jig.py` parses under Python 3.10's grammar (`ast.parse(..., feature_version=(3, 10))`). It wasn't run on 3.10 here.
- [assumed] The reports' and the stager's account of the host, not reproduced here: the plugin's `jig.py` sits in a cloud container that sees none of the owner's folders; a second shell on the owner's computer runs as a non-root user, has Python 3.10.12, has no `/Users` and can't create one, and has no `jig.py`; the host's file tools write at the owner's real paths once a folder is granted; seven `repos.json.bak-designer*` files sit in the owner's config folder, one per designer set up by hand.
- [assumed] The host's own rule blocked a folder request whose path came from a skill's text rather than the owner's words, and the owner's message naming jig's config cleared it (the stager's account, 2026-12-05).

What only a Cowork session can settle, each with the one check that settles it:

- [assumed] **A1. Where a granted folder is mounted.** The report saw `$HOME/mnt/<last segment of its path>`. How a second folder with the same last segment is mounted isn't known (`~/.config/jig` and a checkout named `jig` both end in `jig`). Check: grant both, then `ls -la $HOME/mnt` in the shell on the owner's computer.
- [assumed] **A2. Whether that shell can name each mount's real path.** If it can, jig could build the map itself. Check: `cat /proc/self/mountinfo` there, looking for the owner's path beside each mount.
- [assumed] **A3. Whether `request_directory` grants `~/.config/jig/` when the skill asks for it with the new note.** The stager saw it blocked until the owner's own message named the folder. Check: start a designer with the amended skill in a fresh session; note whether the owner is shown the grant prompt or the request is blocked first.
- [assumed] **A4. Whether `jig.py` runs in that shell.** Check: `python3 <a granted repo>/.jig/jig.py roles` and `git --version` there.
- [assumed] **A5. Whether a granted repo's `.jig/jig.py` is visible there.** Check: grant a repo's checkout read-only, then `ls $HOME/mnt/<repo>/.jig/jig.py`.
- [assumed] **A6. Whether the mounted designers' folder and config folder can be written from that shell.** Check: `touch` a file in each mount, then delete it.

## One layer up

- Sibling readers: `family_loc` and `forward` say a checkout can't be reached, and stop. `load_repos`, the read marks and the designer's facts read the same missing checkout as an empty one and go on.
- Sibling writers: `repos add`, `designer --folder`, and the advice `forward` and `repos add` print all save a path as this host gives it. Only `designer` also makes a folder at a stored path, and `sketcher` makes one inside it.
- The stage, feedback, send and relay skills reach a repo with the host's file tools at the stored path, after a folder grant, which takes the owner's path. The reports' sessions staged files that way. They don't meet this.
- A pattern that already solves this shape: `JIG_CONFIG` lets a host say where the owner's list is. A map of the paths inside it is the same idea, one level down.
- Same shape, not a stored path: git records each worktree by absolute path, and so does a job's `worktree` in `jobs.json`. A hubnode can't run jobs from a mounted checkout either (Out of scope).

## Correction

A correction: the one place a stored path becomes a path on this host changes, so every reader and writer goes through it.

1. **One translation, never saved.** A new environment variable, `JIG_PATHS`, maps prefixes of the owner's paths to where this host keeps them: `<stored prefix>=<host prefix>`, pairs separated by `;`. A stored path that exists on this host is used as it is. Otherwise its longest mapped prefix, compared by whole folder names, is replaced. Every reader in Givens goes through this. A path given on this host (`--folder`, `repos add [<path>]`, the folder `repos add` runs in) is saved in its stored form: its longest mapped host prefix, compared by whole folder names, becomes its stored prefix. The list never holds a path the map produced. This is what the owner called "a good fix". It also covers what the first report's `--record-as` was for.
2. **Unreadable is a state, said once.** A checkout the translation can't find is printed as unreadable, with its stored path, by `jig repos` and the read marks, never as `ortho` or `on request`. The designer's facts say the repo's checkout couldn't be read, not "nothing staged" or "no staging folder". Printed paths show the stored path, and where it was found here when that differs.
3. **Nothing made fresh at a stored path that isn't here.** `jig designer` makes a folder only where the folder's parent exists on this host. That covers a stored pointer, or the default beside the other designers' folders. A path typed with `--folder` keeps today's behavior. `jig sketcher` makes its folder only inside a designer folder that exists here. Otherwise each refuses, naming the stored path and `JIG_PATHS`, with no traceback and nothing written.
4. **No second list.** With `JIG_PATHS` set and no list at the config path, `jig repos add` refuses, naming `JIG_CONFIG`, and writes nothing.
5. **The setup.** The designer's and sketcher's Starting:
   - Request `~/.config/jig/`, saying the owner will grant it (the owner's first quote). Where the host refuses the request or has no folder-access tool, ask the owner to add the folder, or to name it in one line of their own words, which cleared the host's rule on 2026-12-05. Never stop at "no access". `/jig:stage` and `/jig:feedback` already say this.
   - Where the session's shell doesn't see the owner's folders at their stored paths, request before running the command:
     - for the designer, its repo's checkout, read-only, and the designers' parent folder (the parent of the other designers' folders in the list; with none, ask the owner where);
     - for the sketcher, the designer's folder and the designer's repo's checkout, read-only.
   - Then run that repo's own `.jig/jig.py` in the shell that sees them, with `JIG_CONFIG` naming the mounted list and `JIG_PATHS` pairing each granted folder's own path with its mount. With `JIG_PATHS` set, it prints the mappings it applied. A copy that prints none predates this spec: do the steps by hand.
   - Where no such shell can run `jig.py`, do the command's steps by hand, at check-in, without first asking the owner. That is the stager's proposal the owner answered "amend and stage.": make the folders, back up the repos list, add the pointer. On such a host the by-hand route is the right fix, not a patch, because nothing of jig's can run beside the files.

No `WORKAROUND:` comment: nothing patches a symptom.

Build after `family-declaration`

## Intent

A path in the owner's repos list is always the owner's machine's. Every jig command finds it on the host it runs on through one translation it never saves. A checkout or folder it can't find there is reported as unreadable, never read as something else and never made fresh. The designer's and sketcher's setup ask for jig's config, noting the owner will grant it, and say what to do where jig can't run beside the owner's files.

## Done when

**The translation** (the owner, 2026-12-08: "That's a good fix"). Smoke, with a stored list naming paths that aren't on the test machine and a fake `$HOME/mnt/<name>` holding the checkouts and folders:
- [ ] With `JIG_PATHS` mapping the stored prefixes to the mount, `jig repos` prints each entry's kind from its mounted checkout (`meta`, `para`), with the stored path and where it was found, and one line per mapping applied. `jig repos which` prints the stored path.
- [ ] Flat mounts: with `$HOME/mnt/widget` and `$HOME/mnt/widget-x` mounting two stored folders that share no prefix, and one pair each in `JIG_PATHS`, every stored path under either resolves to its own mount, and `jig designer <repo> --folder $HOME/mnt/widget-x/<f>` saves the stored path under the second folder. With only `widget` paired, neither `$HOME/mnt/widget-x/<f>` nor its stored path is translated (smoke, `stored-paths`).
- [ ] With the map, `jig designer <repo>` makes its folder under the mount and saves the pointer in its stored form. `jig designer <repo> --folder <a mounted path>` saves that path in its stored form. After each, `grep` finds no mounted path in the list.
- [ ] With the map, `jig sketcher <repo> --name <slug>` makes its folder under the mounted designer folder, and the list is unchanged byte for byte (`cmp`).
- [ ] With the map, the read marks show the pararepo as `reads: a pararepo of <metarepo>`, the same as with paths that match.
- [ ] In a mounted jig repo listed at its stored path, with the map:
  - `jig repos` marks it `← here`;
  - `jig inbox` delivers a message addressed to its listed name, and moves nothing to `misaddressed/`;
  - `jig staging resolve` lands a file targeted at its listed name;
  - `jig repos add` keeps the stored path.

**Unreadable, and nothing made fresh.** Smoke, without a map:
- [ ] `jig repos` and the read marks print a checkout that isn't there as unreadable, with its stored path, never `ortho` or `on request`.
- [ ] `jig designer` says its repo's checkout couldn't be read, in place of `staged in <repo>: nothing` and the missing-folder lines.
- [ ] `jig designer` with a stored pointer whose parent isn't there, and with the default beside a designers' folder that isn't there, exits 2 naming the stored path and `JIG_PATHS`. So does `jig sketcher` with a designer folder that isn't there. Each is run once where the path can't be created and once where it can. In every run there is no traceback, nothing is made, and the list is unchanged.
- [ ] With `JIG_PATHS` set and no list at the config path, `jig repos add` exits 2 naming `JIG_CONFIG`, and no list file exists afterwards.
- [ ] With neither variable set and paths that match, the existing `repos`, `designer`, `inbox` and `staging` smoke sections pass unchanged.

**The setup** (the owner, 2026-12-05).
- [ ] `/jig:sketcher`, Starting: a new sketcher never writes into a `sketches/<name>/` that already exists unless the owner named that folder to resume. Run through the command, `created: nothing (all there already)` for a name the owner didn't give means another sketcher's folder: run it again with another name. By hand, the name is one no folder in `sketches/` has. The original symptom, a note overwritten by another sketcher, can't follow either path.
- [ ] `/jig:designer` and `/jig:sketcher`, Starting step 1, say to request `~/.config/jig/` and that the owner will grant it (the owner's first quote).
- [ ] Both Starting sections say what to do where the host refuses that request or has no folder-access tool: ask the owner to add the folder, or to name it in one line of their own words, and never stop at "no access" (the owner, 2026-12-10).
- [ ] Both Starting sections say what to request before the command where the shell doesn't see the owner's folders at their stored paths. They say to run the designer's repo's own `.jig/jig.py` there, from its checkout granted read-only, with `JIG_CONFIG` and `JIG_PATHS`, naming each. They say that a copy printing no mapping line is too old, and the steps are then done by hand (the owner, 2026-12-10).
- [ ] Both say what to do where no shell that sees the owner's folders can run `jig.py`. From the owner's "amend and stage.": do the command's steps by hand. The steps:
  - make the folders and the files the command makes;
  - back up the repos list as `repos.json.bak-designer-<repo>`, matching the files already there;
  - add the pointer, written as `save_repos` writes it;
  - for the sketcher, make only its own folder and files;
  - learn what the command would have printed by reading the repos list and the repo;
  - carry on with the rest of Starting.
- [ ] From "This work should be completed already unless you can explain why its best that it wasn't.": both say the by-hand steps are done at check-in without first asking the owner whether to; folder grants stay the owner's to give. The designer's Touches line "jig's config: nothing but your own pointer, through the command" reads "through the command, or by hand as Starting says where the command can't run".

**The symptom.**
- [ ] In a Cowork session, a designer and a sketcher started with the amended skills end with:
  - the folder made on the owner's computer;
  - the list holding the owner's real path;
  - no hand edit of the list, and no new `repos.json.bak-designer-*`.
  
  That holds where a shell that sees the owner's folders can run the repo's own `.jig/jig.py` at this spec's version. Where none can, the by-hand steps complete the setup. Checked once by hand, with A1–A6 answered, and the result goes in the handoff note.

**While building.**
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections pass: `repos`, `designer`, `inbox`, `staging` and the new `stored-paths`.
- [ ] `jig repos` prints each entry's token (`repo-xxxxxxxx`, as `jig privacy` writes it) on a machine with a token key. On one with none, it prints `no_key_hint`'s line once, naming `jig privacy identity --apply` (smoke, `repos`).

## Out of scope

- Which folders the host asks the owner to approve: the host's (both reports).
- The note that the owner will grant access covers jig's config only. No other folder gets one (the staged spec's reading).
- Jobs, worktrees and the hubnode in a mounted checkout: git and `jobs.json` record worktrees by absolute path. Jobs run where the owner's paths are this host's.
- The stage, feedback, send and relay skills: they reach a repo with the host's file tools at the stored path, which a grant takes, so they don't change.
- The home folder a push is searched for: `privacy_terms` uses this host's home, not the owner's. `privacy-tokens` builds that.
- The `repos.json.bak-designer*` files earlier sessions left: the owner's to delete. jig never wrote them and reads none.
- A list that already holds a mounted path, from a `--folder` run before this lands: run `jig designer <repo> --folder <the owner's path>` on the owner's computer. The list's format doesn't change, so there is nothing to convert.
- The queue's settings and state: one machine's own.

## Touches

- `plugin/templates/jig/jig.py`:
  - the map: a new helper, and `repos_file`;
  - the list: `load_repos`, `save_repos`, `repo_path`, `repo_matches`, `repo_identity`'s callers;
  - `jig repos`: `cmd_repos` (list, `add`, `which`);
  - designers and sketchers: `print_read_marks`, `cmd_designer`, `cmd_sketcher`, `designer_sharers`;
  - "is it here": `is_here`, `in_family`, `addressed_here`, `this_repo_names`, `cmd_inbox_check`, `privacy_terms`;
  - `forward`'s advice.
- `plugin/skills/designer/SKILL.md`: Starting, steps 1–3, and the Touches line on jig's config.
- `plugin/skills/sketcher/SKILL.md`: Starting, steps 1–3.
- `plugin/skills/stage/SKILL.md`: read only, for its "Never stop at "no access"" line.
- `docs/commands.md`: the `jig repos`, designer and sketcher lines.
- `tests/smoke.sh`: a new `stored-paths` section, plus the `repos`, `designer`, `inbox` and `staging` sections, which run unchanged.
- `CHANGELOG.md`: one line on `JIG_PATHS`.
- `marketing/FEATURES.md`: a row for `JIG_PATHS`.

## Alternatives considered
- A `.jig-id` file in every managed folder, found by scanning `$HOME/mnt/*` (the 2026-12-22 report) — rejected because one pair per granted folder resolves flat mounts and same-named folders without a new file in every folder, and a scan would guess from one host's layout — reason is [seen] (a simulation of the specced rule on flat mounts).
- A runnable copy at `~/.config/jig/bin/jig.py` (the same report) — rejected because the owner settled the repo's own `.jig/jig.py` on 2026-12-10 and this spec already rejects a kept copy — reason is [seen] (Decisions).

- `--record-as` on `jig designer` (the first report) — rejected because it fixes one writer, while `sketcher`, the read marks, `inbox` and `staging resolve` misread stored paths too — reason is [seen] (Givens).
- Find a mount by the last folder of the stored path under `$HOME/mnt/` — rejected because it fits one host's layout, and two folders ending in the same name would collide — reason is [assumed] (A1).
- Save the path this host found — rejected because no later session on the owner's computer could use it, and it is what the owner's approved fix rules out — reason is [seen]: `--folder` with a mounted path saved it.
- The by-hand steps alone (the staged spec's first choice) — rejected as the whole answer because each session did them differently and lost the command's printed facts — reason is [assumed] (the reports' account). They stay for a host where `jig.py` can't run.
- Run against a temporary copy of the list (the second report's session) — rejected because it is a hand edit per run that changes nothing on the owner's computer, and its read marks are wrong — reason is [seen]: the sketcher's marks with an unreadable metarepo.
- For the shell that sees the owner's folders, keep a copy of `jig.py` in `~/.config/jig/` — rejected because it is a new thing to keep current, and only a local session could write it — reason is [assumed].
- For that shell, fetch the plugin's release into it — rejected because it depends on the shell's network, and adds a step either way — reason is [assumed] (A4).
- Have jig read the mounts from the shell (`/proc/self/mountinfo`) — not rejected: it waits on A2. An explicit map works whatever A2 shows — reason is [assumed].
- Treat a missing checkout as an orthorepo, as now, and leave `jig repos`' `(missing)` to show it — rejected because the read marks and the designer's facts print no such thing — reason is [seen].

## Decisions
The owner, 2026-12-23: "keep the by-hand setup, with the sketcher folder guard". A host where no shell that sees the owner's folders can run `jig.py` gets the by-hand setup, and a new sketcher never writes into a `sketches/<name>/` that exists unless the owner named it; the 2026-12-22 report's stop is not taken.

- Interpreted (the staged spec): "the designer and sketcher setup commands" are `/jig:designer`'s and `/jig:sketcher`'s Starting steps; "jig config" is `~/.config/jig/`. The sketcher skill exists on main; the staged spec, written on 0.19.0, didn't find it.
- Interpreted: the owner's "That's a good fix" covers reading a stored path, finding it where this host keeps it each time, and never saving what was found. These are the session's, kept because they make the fix observable: use the stored path when it is here, print both paths, report an unreadable checkout. So is the refusal to make a folder at a stored path that isn't here, which is the investigator's.
- Interpreted: `--record-as` isn't needed. A path given on this host is saved in its stored form through the same map. The second report left this for the drafter to settle with the owner; the hubnode can put it to the owner if it wants it said.
- The map is explicit, set by the session from the folders it was granted, and never guessed from one host's layout. That is one code path on every OS, and it serves any host that mounts folders away from their own paths: Cowork, a dev container with bind mounts, Linux on Windows reading a Windows list.
- The owner, 2026-12-10, on this spec's two open calls: "Agreed with your analysis and suggestions on the last turn resulting from setup-confic-access. Take next steps." So, settled:
  - The shell that sees the owner's folders runs the designer's repo's own `.jig/jig.py`, from its checkout granted read-only. That copy is already on the owner's computer, and the designer reads that checkout anyway. A copy that prints no mapping line is too old, and the session does the steps by hand.
  - A refused request is built. Where the host refuses the config request or has no folder-access tool, the setup says what `/jig:stage` and `/jig:feedback` say: ask the owner to add the folder, and never stop at "no access". It also says the owner may instead name the folder in one line of their own words.
- `jig repos which` keeps printing the stored path: skills pass it to the host's folder grant, which takes the owner's path.
- No format change: the list stores what it stores now. No check, no hand steps, no conversion in `jig update`.
- After `jig-?record-and-handoff`: both change both skills' Starting and `cmd_sketcher`. That is the fix plan's order (designers and sketchers first, then this). Opens after item-ids merges.
- General? A checkout that moved or was deleted reads as an orthorepo on the owner's own computer too, so reporting unreadable checkouts helps every repo. The map helps any repo on a host that mounts folders away from their paths. Neither asks for more than the rules promise. Only the by-hand setup is one host's, and it is the owner's ask.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
