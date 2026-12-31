"""Setting jig up in a repo, and bringing its files to this version."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from jig.base.paths import (
    ADD_CHECK, CHANGELOG, CHECK, CONFIG, DATA_RULES, DEFERRED_DIR, DIR, FIRMWARE_CHECK, FIRMWARE_RULES,
    GLOSSARY, JOBS, JSON_TEMPLATES, NO_CHECK, OLD_EXPORT, PROCESS_DIR, PRODUCT_DIR, PROJECT_DIR, PROMISES, RULES_DIR,
    RULE_FILES, TEMPLATES, TEMPLATE_FILES, TOOL_FILES)
from jig.base.git import die, git, git_common, main_root, tracked
from jig.base.files import copy_text, lf_bytes, read_text, script_cmd, shell_word, write_text
from jig.board.board import (
    BOARD_DEFAULTS, BOARD_OPTIONAL, GONE_BOARD_KEYS, STAMP, config_here, data_repo, export_unmoved, firmware_repo, is_meta,
    missing_keys, save_board, visibility_step)
from jig.board.map import (
    MAP_UNMOVED, SYSTEMS, SYSTEMS_DEFAULTS, map_unmoved, read_systems_text, systems_board,
    systems_json)
from jig.family.family import keys_commit, load_para, unmoved_family
from jig.systems.owners import ending_findings, listing_ending
from jig.pages.findings import (
    approved_moves, carry_out, finding_id, findings_record, settle, state_tag)
from jig.pages.glossary import BASIC_TERMS, GLOSSARY_TITLE, glossary_seed
from jig.roadmap.plan import ROADMAP_RECORDS, ensure_roadmap, roadmap_dumps
from jig.decisions.records import LOG_SEED
from jig.decisions.touches import NONE_FORM, untouched_entries
from jig.messages.inbox import ensure_inbox
from jig.staging.staging import ensure_staging
from jig.reviews.handoff import NOTE
from jig.reviews.checkouts import remove_checkout
from jig.hooks.install import (
    HOOKS, cmd_install_hooks, foreign_hooks, hook_text, live_python, unused_hooks)
from jig.update.review import (
    agents_lines, check_levels_review, family_by_hand, glossary_out_of_form, home_findings,
    items_by_hand, move_lines, overlapping_skills, procedure_lines, project_review, superseded_kept,
    worktree_refusals)

# The rulesets some repos alone follow, each kept in the stash when the tree holds none.
STASHED_RULES = (DATA_RULES, FIRMWARE_RULES)


def cmd_init(root: Path, args) -> int:
    # Visibility is the owner's declaration: jig never reads it off a remote (rules-repos.md).
    if not (root / CONFIG).exists() and not args.visibility:
        die("refused: name this repo's visibility, `jig init --visibility public` or `--visibility private`: "
            "public when anyone may read it, private otherwise (rules-repos.md). Nothing was written", 2)
    for d in (PRODUCT_DIR, PROJECT_DIR, PROCESS_DIR):
        (root / d).mkdir(parents=True, exist_ok=True)
    ensure_staging(root)
    ensure_inbox(root)
    path = root / CONFIG
    if path.exists():
        print(f"{CONFIG} already exists")
        for step in missing_keys(config_here(root)).values():
            print(f"{CONFIG}: {step}")
    else:
        data = json.loads(json.dumps(BOARD_DEFAULTS))
        data["trunk"] = args.trunk
        data["name"] = main_root().name
        data.update(visibility=args.visibility)
        write_text(path, json.dumps(data, indent=2) + "\n")
        print(f"wrote {CONFIG}, visibility {args.visibility}")
    if not (root / JOBS).exists():
        write_text(root / JOBS, "{}\n")
        print(f"wrote {JOBS}")
    if map_unmoved(root):
        print(f"{SYSTEMS} not written: {MAP_UNMOVED}")
    elif not (root / SYSTEMS).exists():
        write_text(root / SYSTEMS, systems_json(json.loads(json.dumps(SYSTEMS_DEFAULTS))))
        print(f"wrote {SYSTEMS}")
    if not (root / CHANGELOG).exists():
        write_text(root / CHANGELOG, LOG_SEED)
        print(f"wrote {CHANGELOG}")
    # A repo's glossary starts with its software product, named for the board, so control and
    # `--owner` work from the start.
    if not (root / GLOSSARY).exists():
        name = json.loads(read_text((root / CONFIG))).get("name") or root.name
        (root / GLOSSARY).parent.mkdir(parents=True, exist_ok=True)
        write_text(root / GLOSSARY, glossary_seed(name))
        print(f"wrote {GLOSSARY}")
    rc = 0
    if getattr(args, "no_hooks", False):
        print("hooks not installed (--no-hooks). Run `jig install-hooks` to cut over.")
    else:
        rc = cmd_install_hooks(root, args)
    ensure_roadmap(root, init=True)
    write_templates(root)
    write_rules(root)
    # The product's promises, from their template: the owner fills each section in their own time.
    if not (root / PROMISES).exists() and (root / TEMPLATES / "promises.md").is_file():
        write_text(root / PROMISES, read_text(root / TEMPLATES / "promises.md"))
        print(f"wrote {PROMISES}")
    return rc


REFERENCE_IGNORES = ("docs/**/datasheets/**/*.[pP][dD][fF]",)


def template_sources(root: Path, here: Path) -> dict[str, "Path | bytes"]:
    """{path under TEMPLATES: its source} for every template: the prose ones from HERE's
    templates/ folder, and the JSON records' one example from ROADMAP_RECORDS."""
    out: dict[str, Path | bytes] = {f"{TEMPLATES}/{n}": here / "process" / "templates" / n for n in TEMPLATE_FILES
                                    if (here / "process" / "templates" / n).is_file()}
    out |= {f"{TEMPLATES}/{n}": roadmap_dumps(ROADMAP_RECORDS[k]).encode() for n, k in JSON_TEMPLATES.items()}
    out[f"{TEMPLATES}/handoff.md"] = NOTE.format(
        job="<job>", head="<the commit it hands off>", today="<YYYY-MM-DD>", spec=f"{DIR}/project/specs/<task>.md",
        item="Id: <the spec's id>\n", partial="", replaces="Replaces: <the job's earlier note, when it hands off again>\n",
        deferred=f"{DEFERRED_DIR}/<job>.md, or none", ran="",
        foldin="- [ ] <page> — updated / no change because ___").encode()
    return out


def rules_stash(root: Path) -> Path:
    """Where this clone keeps the data ruleset when its tree doesn't hold it: inside .git/, so a
    repo with no database carries none, while one that gets a database still has the text to
    write from its own copy of jig."""
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir", cwd=str(root))
    return Path(common or root / ".git") / "jig" / "rules"


def rules_sources(root: Path, here: Path) -> dict[str, Path]:
    """{path under RULES_DIR: its source} for every ruleset ROOT follows: all of them,
    but the data ruleset only where the config sets `data`, and the firmware ruleset, with its
    check beside the other scripts, only in a firmware repo. The source is HERE's rules/ folder,
    or for one of those it lacks, the clone's stash."""
    out = {}
    for n in RULE_FILES:
        if n == DATA_RULES and not data_repo(root) or n == FIRMWARE_RULES and not firmware_repo(root):
            continue
        src = here / "process" / "rules" / n
        if n in STASHED_RULES and not src.is_file() and (rules_stash(root) / n).is_file():
            src = rules_stash(root) / n
        out[f"{RULES_DIR}/{n}"] = src
    if firmware_repo(root):
        src = here / "process" / "scripts" / Path(FIRMWARE_CHECK).name
        out[FIRMWARE_CHECK] = src if src.is_file() else rules_stash(root) / src.name
    return out


def stash_rules(root: Path, here: Path) -> None:
    """Keep HERE's data ruleset, and the firmware ruleset and check, in the clone's stash, for a
    database the repo may get or a board it may run on."""
    for src in (*(here / "process" / "rules" / n for n in STASHED_RULES),
                here / "process" / "scripts" / Path(FIRMWARE_CHECK).name):
        if src.is_file():
            rules_stash(root).mkdir(parents=True, exist_ok=True)
            copy_text(src, rules_stash(root) / src.name)


def write_rules(root: Path) -> None:
    """`jig init`'s share of the rulesets: the copied folder brings them, so this writes only one
    it lacks, and takes the data ruleset out of the tree of a repo with no database, kept in the
    stash."""
    here = Path(__file__).resolve().parent
    stash_rules(root, here)
    for dest, src in rules_sources(root, here).items():
        if (root / dest).exists():
            continue
        if src.is_file():
            (root / dest).parent.mkdir(parents=True, exist_ok=True)
            # Quietly: it is jig's own folder, and init's last line is what to commit.
            copy_text(src, root / dest)
        else:
            print(f"{dest} not written: no copy beside this jig.py or in this clone; `jig update --apply`, "
                  "run from the plugin's jig.py, writes it")
    if not data_repo(root):
        ((root / RULES_DIR) / DATA_RULES).unlink(missing_ok=True)
    if not firmware_repo(root):
        ((root / RULES_DIR) / FIRMWARE_RULES).unlink(missing_ok=True)
        (root / FIRMWARE_CHECK).unlink(missing_ok=True)


def blob_of(src: "Path | bytes") -> bytes:
    """What jig writes for a template SRC, its lines ended by LF."""
    return lf_bytes(src if isinstance(src, bytes) else src.read_bytes())


def write_templates(root: Path) -> None:
    """`jig init`'s share of the templates: those its copy of jig builds (the copied folder
    brings the rest)."""
    here = Path(__file__).resolve().parent
    for dest, src in template_sources(root, here).items():
        if not (root / dest).exists() or not isinstance(src, Path):
            (root / dest).parent.mkdir(parents=True, exist_ok=True)
            (root / dest).write_bytes(blob_of(src))


# Every line but comments that the templates jig shipped as a repo's check.sh held, none of which
# checks anything. The template here now adds its own; a line in neither is the repo's.
SHIPPED_CHECK = frozenset(("#!/usr/bin/env bash", "set -u", 'fail() { echo "check: $1" >&2; exit 2; }', "exit 0",
    'full=0; [ "${1:-}" = "--full" ] && full=1', 'echo "check: quick"', 'echo "check: full"',
    'if [ "$full" = 1 ]; then', ":", "fi",
    "jobs=${JIG_QUEUE_WIDTH:-$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)}"))


def script_lines(text: str) -> set[str]:
    """TEXT's lines but blank ones and comments. A `#!` line isn't a comment: it can name a command."""
    return {l.strip() for l in text.splitlines() if l.strip() and (l.startswith("#!") or not l.lstrip().startswith("#"))}


def unfilled_check(root: Path, here: Path) -> bool:
    """Whether the repo's check.sh is a template nobody filled in: no line of its own, so it
    checks nothing. A link is the repo's doing, whatever it points at."""
    f, template = root / CHECK, here / "process" / "templates" / "check.sh"
    return f.is_file() and not f.is_symlink() and script_lines(read_text(f, errors="replace")) <= (
        SHIPPED_CHECK | (script_lines(read_text(template)) if template.is_file() else set()))


def cmd_update(root: Path, args) -> int:
    """Refresh jig's own files from this copy (the checker, the rulesets, the templates, the
    hooks) and list what the repo's own files need by hand. A dry run unless --apply; it stages
    and commits nothing."""
    here = Path(__file__).resolve().parent
    files = tracked(root)
    if not (root / CONFIG).exists():
        return update_blocked([f"no board at {CONFIG}: `jig init` writes one",
                               *(f"a hook jig didn't write: {h}" for h in foreign_hooks())])
    try:
        data = json.loads(read_text(root / CONFIG))
        if not isinstance(data, dict):
            raise ValueError("not a JSON object")
        open_jobs = json.loads(read_text(root / JOBS)) if (root / JOBS).exists() else {}
        if not isinstance(open_jobs, dict):
            raise ValueError(f"{JOBS} is not a JSON object")
    except ValueError as e:
        return update_blocked([f"{CONFIG} or {JOBS} is not valid JSON: {e}"])
    unknown = [key for key in data if key not in BOARD_DEFAULTS and key not in BOARD_OPTIONAL
               and key not in GONE_BOARD_KEYS]
    data.update(systems_board(read_systems_text(root)))
    version = data.get("version") if isinstance(data.get("version"), int) else 0
    if version != STAMP:
        print("refused: " + (f"repo is ahead; update the plugin ({CONFIG} is at version {version}, this jig "
                             f"writes {STAMP})" if version > STAMP else
                             f"{CONFIG} is at version {version or 'none'}, older than this jig reads ({STAMP}): "
                             "update the repo with jig 0.22.0 first"), file=sys.stderr)
        return 2
    refused = []
    # An open job meets this jig from its next commit, since every hook runs trunk's copy: its
    # worktree is no refusal. Only the approved moves could reach its files, so they are held.
    trunk = data.get("trunk", "main")
    branches = frozenset((j.get("branch") if isinstance(j, dict) and j.get("branch") else n)
                         for n, j in open_jobs.items())
    worktrees, gate_left = worktree_refusals(root, trunk, branches)
    refused += worktrees
    if map_unmoved(root):
        refused.append(MAP_UNMOVED)
    dirty = git("status", "--porcelain", "--untracked-files=no")

    def read(f: str) -> str:
        return read_text(root / f, errors="replace") if (root / f).is_file() else ""
    warnings = [f"board key `{key}` is not one jig knows: kept, and the checker ignores it" for key in unknown]
    if (keys := [key for key in GONE_BOARD_KEYS if key in data]) and (when := keys_commit(root, data)):
        warnings.append(f"by hand: commit the update first, then the keys below, {when}")
    warnings += [f"by hand: {CONFIG}'s `{key}`: {GONE_BOARD_KEYS[key]}" for key in keys]
    if left := export_unmoved(root):
        warnings.append(f"by hand: {OLD_EXPORT}: {left}")
    # Which pages are at home and which form the glossary takes turn on what the repo is, a metarepo or
    # not, and that is settled by the commit that takes a removed family key out.
    unsettled = bool(unmoved_family(data))
    if unsettled:
        warnings.append("the pages and the glossary are read once those keys are gone, so run update again after "
                        f"the commit that deletes them: until then no page moves and no answer in {CONFIG} "
                        "findings is dropped")
    # With no stored next number, a counter's pattern is the only way to know what is taken.
    blind = [k for k, v in (data.get("reserve") or {}).items()
             if not (isinstance(v, dict) and v.get("pattern") and v.get("files"))]
    if blind:
        refused.append(f"reserve counters without a pattern and files: {', '.join(blind)}. Add "
                       f"both to each in {CONFIG} (\"reserve\": {{\"{blind[0]}\": {{\"pattern\": "
                       f"..., \"files\": [...]}}}}), then update again: the pattern is how jig "
                       "knows which numbers are taken")
    sources = {f"{DIR}/jig.py": Path(__file__).resolve(), **rules_sources(root, here),
               **template_sources(root, here)}
    replace = []
    for dest, src in sources.items():
        if isinstance(src, Path) and not src.exists():
            warnings.append(f"no {src.name} beside this jig.py: {dest} is left as it is")
        elif not (root / dest).exists() or lf_bytes((root / dest).read_bytes()) != blob_of(src):
            replace.append(dest)
    # A template or ruleset jig no longer has, or this repo no longer follows, leaves.
    gone = [f for f in files if f.startswith((TEMPLATES + "/", RULES_DIR + "/", FIRMWARE_CHECK))
            and f in TOOL_FILES and f not in sources]
    if CHECK in files and unfilled_check(root, here):
        gone.append(CHECK)
    hooks_dir = git_common() / "hooks"
    stale_hooks = [n for n in HOOKS if not (hooks_dir / n).exists()
                   or (h := read_text(hooks_dir / n, errors="replace")) != hook_text(trunk, n, live_python(h))]
    if not (git_common() / "jig" / "enabled").exists():
        stale_hooks = stale_hooks or list(HOOKS)
    stale_hooks += [h.name for h in unused_hooks()]
    warnings += [f"hook {h} isn't jig's: install-hooks keeps it, running first, as {h}.local"
                 for h in foreign_hooks() if h in HOOKS]
    # The owner's recorded yeses to a page's move (`findings` in the config).
    carried, gone_ids, held = ([], [], []) if unsettled else approved_moves(root, files, data, read)
    rec = findings_record(data)
    review = agents_lines(root, here.parent / "AGENTS.md")
    if not unsettled:
        review += home_findings(root, files, data, [f for f, _ in review])
    review += [(f, f"{e} has no Touches line: add one under its status line, naming the pages "
                f"it touches, a term as `{GLOSSARY} § <term>`, or {NONE_FORM} ({RULES_DIR}/rules-decisions.md, Decision records)")
               for f, e in untouched_entries(root, trunk)]
    review += superseded_kept(root)
    if CHECK in gone:
        review += [("AGENTS.md", f"names {CHECK}, which update removes: take out `{l.strip()}`")
                   for l in read("AGENTS.md").splitlines() if CHECK in l]
    else:
        review += check_levels_review(root)
    # Items convert by hand: the dry run's list is the migration's check.
    by_hand = items_by_hand(root, load_para(trunk, root) is not None) + family_by_hand(root, trunk)
    by_hand += [(CONFIG, step) for step in missing_keys(data).values()]
    review += by_hand
    review += [(CONFIG, step) for step in visibility_step(data)]
    review += procedure_lines(root, files, here.parent / "AGENTS.md")
    review += overlapping_skills(root, files)
    if not unsettled:
        review += project_review(root, files, rec)
    review += [(f"ending:{e['ref']}", f"an ending of product files no system claims ({', '.join(e['files'][:3])}"
                f"{' …' if len(e['files']) > 3 else ''}): code, as {listing_ending(e['ref'], data)}, or the owner's "
                f"exception that it isn't" + state_tag(e, rec))
               for e in ending_findings(files, data)]
    if not unsettled and (problems := glossary_out_of_form(root)):
        review.append((GLOSSARY, f"isn't in the one form ({RULES_DIR}/rules-docs.md, Documentation), and update "
                       f"re-forms nothing: {'; '.join(problems)}. Rebuild it by hand: `# {GLOSSARY_TITLE}` "
                       f"first, then `# {BASIC_TERMS}`, a product per #, a feature per ##, a term per ###"))
    ignore = root / ".gitignore"
    have_ignores = {l.strip() for l in read_text(ignore).splitlines()} if ignore.exists() else set()
    if data.get("reference_files") == "ignore" and not set(REFERENCE_IGNORES) <= have_ignores:
        review.append((".gitignore", "reference_files is ignore, and no line is jig's for the "
                       "PDFs under datasheets/ folders: add " + ", ".join(f"`{g}`" for g in REFERENCE_IGNORES)
                       + ", or keep the repo's own line if it covers them"))

    # A metarepo's pages change only in a job (M4), and trunk is where the record is: the move
    # is the job's, and its entry drops on trunk once the move has merged and the finding is gone.
    jobs_moves = carried if is_meta(root) else []
    carried = [] if jobs_moves else carried
    if open_jobs and carried:
        held += [f"{finding_id(e)}: git mv {shell_word(e['path'])} {shell_word(e['to'])} waits until no job "
                 f"is open ({', '.join(sorted(open_jobs))}); update again once each has merged or closed"
                 for e in carried]
        carried = []
    # What the moves touch beyond the rename, read before it: the session's to do.
    left = [l for e in carried
            for l in move_lines(root, data, files, os.path.dirname(e["path"]) + "/", [e], {})
            if not l.startswith(("git mv ", "fold ", f"{SYSTEMS} page:"))]
    # What --apply will leave at its old id, said before it runs.
    recorded = data.get("findings") if isinstance(data.get("findings"), dict) else {}
    kept_ids: list[str] = settle(dict(recorded), carried, gone_ids) if carried else []

    def carried_report(done: bool) -> None:
        if held:
            print(f"\nApproved in {CONFIG} findings, held back:")
            for line in held:
                print(f"  {line}")
        if carried or gone_ids:
            print(f"\nIn {CONFIG} findings, {'done' if done else 'done by --apply'}:")
            for e in carried:
                print(f"  git mv {shell_word(e['path'])} {shell_word(e['to'])}  [{finding_id(e)}: approved]")
            for i in gone_ids:
                print(f"  {i}: the finding no longer fires; its entry is dropped")
            for line in kept_ids:
                print(f"  {line}")
        if jobs_moves:
            print(f"\nApproved in {CONFIG} findings, a job's in a metarepo (M4): open one for these "
                  "pages and move them there. Each approval drops on the next --apply once its "
                  f"move is on {trunk}; record each moved page's exception again at its new path "
                  "then, since jig moves an answer only with its own move:")
            for e in jobs_moves:
                print(f"  git mv {shell_word(e['path'])} {shell_word(e['to'])}  [{finding_id(e)}]")
        if left and done:
            print("\nLeft for the session, in the same commit:")
            for line in left:
                print(f"  {line}")

    def report() -> None:
        if warnings:
            print("\nWarnings:")
            for w in warnings:
                print(f"  {w}")
        if review:
            print(f"\nRepo files to review (update applies none of these but the moves {CONFIG} "
                  "findings approves):")
            for f, what in review:
                print(f"  {f}: {what}")

    if not (replace or gone or stale_hooks or gate_left):
        print("up to date" if not by_hand else
              f"{len(by_hand)} left to do by hand, under Repo files to review, by the release notes' steps")
        report()
        if not (carried or gone_ids or jobs_moves or held):
            return 1 if by_hand else 0
        # A recorded yes is carried out whether or not jig's own files are current.
        if args.apply and (refused or dirty):
            print("refused: " + ("; ".join(refused) or
                                 "commit or stash tracked changes first; update moves files by name"),
                  file=sys.stderr)
            return 2
        if not args.apply or not (carried or gone_ids):
            carried_report(False)
            if carried or gone_ids:
                print("\nDry run: nothing changed. Run again with --apply to carry these out; it "
                      "stages and commits nothing.")
            return 0
        kept_ids[:] = carry_out(root, data, carried, gone_ids)
        save_board(root, data)
        carried_report(True)
        print("\nApplied and staged; nothing is committed. Repoint what names a moved page, "
              "then commit on trunk.")
        return 0
    if refused:
        print("refused: jig's files here are behind this copy, but:", file=sys.stderr)
        for r in refused:
            print(f"  {r}", file=sys.stderr)
        if args.apply:
            return 2
        # The plan still prints, so the fix and what follows it are read together.
        sys.stderr.flush()
    if args.apply and dirty:
        print("refused: commit or stash tracked changes first; update writes files by name",
              file=sys.stderr)
        return 2

    print("jig update: jig's own files, from this copy")
    if replace:
        print("\nWritten from this copy of jig:")
        for dest in replace:
            print(f"  {dest}")
    if gone:
        # Named before anything is applied: nobody should learn of a removal from the diff.
        print("\nRemoved:")
        for g in gone:
            print(f"  {g} " + (f"(it runs nothing. To add a check: {ADD_CHECK})" if g == CHECK
                               else "(nothing of jig's replaces it)"))
    if open_jobs:
        print("\nOpen jobs, each meeting this jig from its next commit, since the hooks run "
              f"{trunk}'s copy; `jig sync` in its worktree brings its files up to date:")
        for name in sorted(open_jobs):
            print(f"  {name}")
    if stale_hooks or gate_left:
        print("\nGit state:")
        for w in gate_left:
            print(f"  remove {Path(os.path.relpath(w, root)).as_posix()} (jig's scratch checkout, removed on --apply)")
        if stale_hooks:
            print(f"  hooks: rewrite {', '.join(stale_hooks)} to run {trunk}:{DIR}/jig.py")
    if not args.apply:
        report()
        carried_report(False)
        if refused:
            print("\nDry run: nothing changed, and --apply refuses until the above is fixed.")
            return 2
        print("\nDry run: nothing changed. Run again with --apply to apply it; it stages and commits nothing.")
        return 1 if warnings else 0

    blobs = {dest: blob_of(sources[dest]) for dest in replace}
    # Before the data ruleset leaves the tree, so a repo that gets a database later can write it.
    stash_rules(root, here)
    for g in gone:
        git("rm", "-q", "-f", g, check=True)
    for dest, blob in blobs.items():
        (root / dest).parent.mkdir(parents=True, exist_ok=True)
        (root / dest).write_bytes(blob)
    if carried or gone_ids:
        kept_ids[:] = carry_out(root, data, carried, gone_ids)
        save_board(root, data)
    if replace:
        git("add", "--", *replace, check=True)
    for w in gate_left:
        if problem := remove_checkout(w, Path(os.path.relpath(w, root)).as_posix()):
            warnings.append(problem)
    cmd_install_hooks(root, argparse.Namespace(replace=False))
    report()
    carried_report(True)
    passed = True
    if (root / CHECK).exists():
        rc = subprocess.run(script_cmd(root / CHECK), cwd=root).returncode
        passed = rc == 0
        print(f"\n{CHECK} {'passed' if passed else f'FAILED (exit {rc})'}")
    print("\nApplied and staged; nothing is committed. "
          + ("Fix what the check shows, then commit" if (root / CHECK).exists() else f"{NO_CHECK}. Commit") + " on trunk.")
    return 0 if passed else 1


def update_blocked(why: list[str]) -> int:
    print("blocked: the repo would not work after an update, so nothing was changed", file=sys.stderr)
    for w in why:
        print(f"  {w}", file=sys.stderr)
    return 2
