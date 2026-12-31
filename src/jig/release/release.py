"""Releasing a version, and what a release is refused for."""
from __future__ import annotations

import contextlib
import io
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

from jig.base.paths import (
    CHANGELOG, CHECK, CONFIG, DATA_RULES, DEFERRED_DIR, DIR, EXPORT, NO_CHECK, PUBLISH, RELEASE, RETROS,
    RULES_DIR, VERSION, WORKAROUNDS)
from jig.base.git import TAG_PATTERN, die, git, latest_tag, show_at, version_key
from jig.base.files import python, read_text, script_cmd, shell_word, write_text
from jig.base.markdown import page_sections
from jig.board.board import Board, EXPOSURES, HAZARDS, SEARCHED_HAZARDS, SIGNED_HAZARDS, config_of, has_database
from jig.registry.registry import repos_file
from jig.family.family import export_targets, load_meta, load_para, shut_in
from jig.pages.homes import is_entry
from jig.decisions.ledgers import is_workaround, released_log
from jig.decisions.records import LOG_SEED, entry_paths, log_entries, read_entries_text
from jig.cites.cites import cites_problems
from jig.staging.staging import release_waits_for, staged_refusal
from jig.privacy.search import (
    default_push, find_places, identity_file, privacy_finds, privacy_scan, refuse_push,
    release_notes)
from jig.reviews.checks import batch_merges, steps_not_run
from jig.jobs.docs_only import meta_problems

RELEASE_TODO = "# TODO: release protocol."
PUBLISH_TODO = "# TODO: publish steps."


def protocol_missing(root: Path, board: "Board", meta: dict | None, para: dict | None) -> str:
    # A metarepo and a pararepo have a default release: jig's own checks, before the tag.
    if meta or para:
        return ""
    script = root / RELEASE
    if not script.exists():
        return f"no {RELEASE}"
    if any(l.startswith(RELEASE_TODO) for l in read_text(script).splitlines()):
        return f"{RELEASE} still holds the template's TODO"
    if not (board.data.get("release") or {}).get("artifacts"):
        return f"the board's release.artifacts is empty"
    return ""


def next_version(last: str, args, meta: dict | None) -> str:
    if args.version:
        if not VERSION.match(args.version):
            die(f"--version takes X.Y.Z, not {args.version}", 2)
        if last and version_key(args.version) <= version_key(last):
            die(f"--version {args.version} is not after {last}", 2)
        return args.version
    # The level is how much the product changed (rules-release.md, Versioning). Leaving 0.y.z is the
    # owner's call, so a milestone counts from 1.0.0 and never makes it.
    if args.milestone and (not last or version_key(last)[0] == 0):
        die(f"--milestone counts milestones from 1.0.0, and the latest release is {last or 'none'}: "
            "1.0.0 is the owner's call, `--version 1.0.0`", 2)
    if not last:
        # A metarepo starts at 0.1.0; any other repo names its first version.
        if not (meta or args.feature):
            die("no v* tag yet: name the first version with --version X.Y.Z, or --feature for 0.1.0", 2)
        return "0.1.0"
    x, y, z = (version_key(last) + (0, 0, 0))[:3]
    if args.milestone:
        return f"{x + 1}.0.0"
    if args.feature:
        return f"{x}.{y + 1}.0"
    return f"{x}.{y}.{z + 1}"


def is_milestone(version: str) -> bool:
    """X.0.0 past 0: a milestone, whose retro also answers for every workaround."""
    x, y, z = (version_key(version) + (0, 0, 0))[:3]
    return x > 0 and y == 0 and z == 0


def names_file(text: str, path: str) -> bool:
    """Whether TEXT names PATH, by its path or its whole file name: `data.md` doesn't name `a.md`."""
    edge = r"(?<![\w.-]){}(?![\w-])"
    return any(re.search(edge.format(re.escape(n)), text) for n in (path, Path(path).name))


def retro_problems(root: Path, version: str) -> list[str]:
    """A release waits on a retro, `.jig/process/retros/vX.Y.Z.md`, only when there is something
    for it to settle: a file in `.jig/process/deferred/`, or on a milestone a workaround record.
    The retro names every deferred file it settled and deletes them: one left that the retro
    doesn't name is unsettled. A milestone's retro also has a `## Workarounds` line for each
    workaround record, the owner's word on it: keep, with why, or stage a fix. A retro written
    with nothing owed is still held to the same checks. Nothing has to be resolved."""
    retro = f"{RETROS}/v{version}.md"
    path = root / retro
    deferred = sorted(f"{DEFERRED_DIR}/{f.name}" for f in (root / DEFERRED_DIR).glob("*.md")) \
        if (root / DEFERRED_DIR).is_dir() else []
    milestone = is_milestone(version)
    records = sorted(f"{WORKAROUNDS}/{f.name}" for f in (root / WORKAROUNDS).glob("*.md")
                     if is_workaround(f"{WORKAROUNDS}/{f.name}")) \
        if milestone and (root / WORKAROUNDS).is_dir() else []
    if not path.is_file():
        if not deferred and not records:
            return []
        owed = ([f"{len(deferred)} deferred file{'s' if len(deferred) != 1 else ''}"] if deferred else []) \
            + ([f"{len(records)} workaround record{'s' if len(records) != 1 else ''}"] if records else [])
        return [f"no retro for v{version}: run /jig:retro, which settles the deferred findings "
                f"and workarounds with the owner and writes {retro} ({' and '.join(owed)} wait)"]
    text = read_text(path, errors="replace")
    out = [f"{f} is not in {retro}: run /jig:retro, which settles it and deletes it"
           for f in deferred if not names_file(text, f)]
    if records:
        lines = dict(page_sections(text)).get("Workarounds")
        sec = "\n".join(lines) if lines is not None else None
        if sec is None:
            out.append(f"v{version} is a milestone: {retro} needs a `## Workarounds` section, a line for "
                       f"each workaround record with the owner's word (keep, with why, or stage a fix): "
                       f"run /jig:retro")
        else:
            out += [f"v{version} is a milestone: {retro} § Workarounds has no line for {f}, the "
                    f"owner's keep (with why) or a staged fix: run /jig:retro"
                    for f in records if not any(names_file(l, f)
                                                and re.search(r"(?i)\b(keep|kept|stage|staged)\b", l)
                                                for l in sec.splitlines())]
    return out


def assessment_problems(cfg: dict, was: dict, last: str | None) -> list[str]:
    """What the risk assessment (rules-release.md) still owes. A repo released before it was asked
    for owes nothing until it records one key: WAS is the config at LAST, the latest release."""
    if last and not {"hazards", "exposure"} & {*cfg, *was}:
        return []
    lacks = [] if isinstance(cfg.get("hazards"), list) else [
        f"`hazards` isn't recorded in {CONFIG}: with the owner, list what the product could harm once someone "
        f"relies on it, `[]` for nothing, from: {', '.join(HAZARDS)}"]
    if cfg.get("exposure") not in EXPOSURES:
        lacks.append(f"`exposure` isn't recorded in {CONFIG}: with the owner, set who relies on it, one of: "
                     f"{', '.join(EXPOSURES)}")
    return [f"{x} ({RULES_DIR}/rules-release.md, Hazards and exposure)" for x in lacks]


def privacy_gate(root: Path, notes: list[Path]) -> str:
    """Why the privacy search holds a wider exposure back, or "". It reads all of trunk's history:
    what was pushed while few could read it is what a wider audience newly sees. It names places
    and kinds, never the text found, and a search that couldn't look everywhere isn't clean."""
    unread = [f.name for f in (identity_file(), repos_file()) if not f.exists()]
    if unread:
        return (f"the privacy search can't look for everything: this machine has no {' or '.join(unread)} "
                f"(`{python()} {DIR}/jig.py privacy identity --apply`, `{python()} {DIR}/jig.py repos add`)")
    if git("rev-parse", "--is-shallow-repository") == "true":
        return "the privacy search can't look at trunk's whole history in a shallow clone (`git fetch --unshallow`)"
    try:
        # die's line may quote what was being read, so it is dropped with the error's own.
        with contextlib.redirect_stderr(io.StringIO()):
            ref = f"refs/heads/{git('branch', '--show-current')}"
            places = find_places(privacy_scan(root, [[ref, git("rev-parse", "HEAD"), ref, "0" * 40]], "", notes))
    except (Exception, SystemExit) as e:
        return (f"the privacy search failed ({type(e).__name__}; `{python()} {DIR}/jig.py privacy history` "
                "shows why)")
    if not places:
        return ""
    more = [f"and {len(places) - 20} more"] if len(places) > 20 else []
    return (f"the privacy search finds what no wider audience may read (`{python()} {DIR}/jig.py privacy history` "
            "shows each and how to clean it):" + "".join(f"\n    {p}" for p in places[:20] + more))


def hazard_gates(root: Path, cfg: dict, was: dict, last: str | None, notes: list[Path]) -> list[tuple[str, str]]:
    """(the hazard, why it refuses) for each gate that holds a release whose exposure is above the
    one at LAST, WAS its config. Before any release, or any record, the exposure was the owner's
    alone."""
    now, then = cfg.get("exposure"), was.get("exposure")
    then = then if then in EXPOSURES else EXPOSURES[0]
    if now not in EXPOSURES or EXPOSURES.index(now) <= EXPOSURES.index(then):
        return []
    hazards, public = cfg.get("hazards") or [], now == EXPOSURES[-1]
    rises = f"exposure rises from {then} to {now}"
    since = git("log", "-1", "--format=%cs", last) if last else ""
    out = []
    searched = [h for h in SEARCHED_HAZARDS if h in hazards] or ([now] if public else [])
    if searched and (why := privacy_gate(root, notes)):
        out.append((", ".join(searched), f"{', '.join(searched)}: {rises}, and {why}"))
    # D24 (rules-data.md): a backup never restored is a hope.
    restored = cfg["data"].get("restored") or "" if has_database(cfg) else ""
    if has_database(cfg) and (hazards or public) and not (restored and restored > since):
        out.append(("D24", f"D24 {rises}, and `data.restored` "
                    + (f"is {restored}, not after {last} ({since})" if restored else "is not set")
                    + f": restore the database from its backup once, then set `data.restored` to that day in {CONFIG} "
                    f"({RULES_DIR}/{DATA_RULES})"))
    signed = cfg.get("hazard_signoffs") or {}
    for h in SIGNED_HAZARDS:
        day = signed.get(h, "")
        if h in hazards and not (day and day >= since):
            out.append((h, f"{h}: {rises}, and `hazard_signoffs` "
                        + (f"holds {day}, before {last} ({since})" if day else "holds no day for it")
                        + f": once the owner signs off that this hazard is handled, set it to that day in {CONFIG}"))
    return out


def cmd_release(root: Path, args) -> int:
    os.chdir(root)        # every git path below, `.` and `add -u` included, is the whole repo
    board = Board.load(root)
    trunk = board.trunk
    meta = load_meta(trunk)
    para = None if meta else load_para(trunk)
    kind = "metarepo" if meta else "pararepo" if para else "repo"
    print(f"jig release: {board.data.get('name') or root.name} ({kind})")
    if unmoved := shut_in(board.data):
        die(f"refused: {unmoved}", 2)
    if git("branch", "--show-current") != trunk:
        die(f"release from {trunk}", 2)
    if git("status", "--porcelain", "--untracked-files=no"):
        die("commit or stash first: a release names one commit", 2)
    missing = protocol_missing(root, board, meta, para)
    if missing:
        die(f"the release protocol isn't defined ({missing}): run /jig:release, which asks what "
            f"this repo builds and ships and fills in {RELEASE} and release.artifacts", 2)
    problems = meta_problems(trunk) if meta else []
    left = release_waits_for()
    if not args.force:
        problems += staged_refusal("the release")
        # A batch's jobs merged on a check owed by one complete run on the trunk they made.
        owed = batch_merges(trunk) if (root / CHECK).is_file() else []
        if owed:
            # Any commit since the last of them: a retro or a page may have landed after the run.
            since = git("rev-list", "--first-parent", f"{owed[-1][0]}~..{trunk}", "--").splitlines()
            left_out = next(filter(None, map(steps_not_run, since)), "")
            problems.append(
                f"{len(owed)} merge{'s' if len(owed) > 1 else ''} since the last complete check on "
                f"{trunk} owe{'' if len(owed) > 1 else 's'} the batch's check ("
                + ", ".join(f"{c[:12]} {s}" for c, s in owed)
                + f"): `jig checkout check` makes the checkout to run it in, with `jig queue --full`, then `jig checked`"
                + (f". The one recorded isn't complete (not run: {left_out}): install the tool first" if left_out else ""))
    # Released, a D-?<slug> would be frozen under its version and never get its number.
    problems += [f"{e['file']}:{e['line']} {e['id']} isn't numbered: a merge numbers it (`jig merge "
                 f"--number` while one is in progress); number it on a branch before releasing"
                 for e in log_entries(read_entries_text(root)) if "?" in e["id"]]
    pat = re.compile(TAG_PATTERN)
    last = latest_tag([t for t in git("tag", "--list").splitlines() if pat.match(t)])
    version = next_version(last, args, meta)
    problems += retro_problems(root, version)
    notes = release_notes(root, board, version)
    was = config_of(show_at(last, CONFIG)) if last else {}
    problems += cites_problems(root)
    problems += assessment_problems(board.data, was, last)
    gates = hazard_gates(root, board.data, was, last, notes)
    hazards = ", ".join(dict.fromkeys(h for h, _ in gates))
    if not args.force:
        problems += [why for _, why in gates]
    if problems:
        for p in problems:
            print(f"refused: {p}", file=sys.stderr)
        if gates and not args.force:
            print(f"Of these, `--force` covers only the hazard refusals ({hazards}), staged files and a batch's "
                  "owed check, on the owner's word; the release commit names each hazard skipped.", file=sys.stderr)
        return 2
    for _, why in gates:
        print(f"skipped by --force: {why}", file=sys.stderr)
    # Before the build: once the tag is made and the push refused, the release is half done.
    refs, remote, url = default_push(root)
    if refs and refuse_push("this release", refs, remote, url, privacy_finds(root, refs, remote, url, files=notes), notes):
        return 2
    if meta:
        # No rename detection: a cited file moved out of the set still changed what is cited.
        # A changelog line is a change released too, its page outside the entry files.
        changed = [f for f in git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames",
                                  last, "HEAD").splitlines()
                   if f == CHANGELOG or is_entry(f)] if last else entry_paths("HEAD")
        if not changed:
            die(f"nothing to release: no entry file changed since {last}", 2)
    tag = f"v{version}"
    def undo(why: str) -> int:
        # The tree was clean, so putting tracked files back loses only what the release wrote.
        git("checkout", "-q", "--", ".")
        print(f"refused: {why}. Tracked files are back as they were; nothing is tagged.",
              file=sys.stderr)
        return 2

    env = {k: v for k, v in os.environ.items()
           if k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
    globs = (board.data.get("release") or {}).get("artifacts", [])
    # What the globs match before the build, by mtime: a file counts only if this run wrote it.
    before = {f: f.stat().st_mtime_ns for g in globs for f in root.glob(g) if f.is_file()}
    def run(script: Path, argv: list) -> int:
        # Piped, Python holds its stdout back: flush so jig's lines come before the script's.
        sys.stdout.flush()
        cmd = script_cmd(script) + argv
        return subprocess.run(cmd, cwd=root, env=env).returncode

    if not (root / CHECK).is_file():
        print(NO_CHECK)
    for script, argv in ((root / CHECK, []), (root / RELEASE, [version])):
        if not script.exists():
            continue
        rc = run(script, argv)
        if rc:
            return undo(f"{script.relative_to(root).as_posix()} exited {rc}")
    # Only files this run wrote count: last release's build left in dist/ proves nothing.
    made = {g: [f for f in root.glob(g) if f.is_file() and before.get(f) != f.stat().st_mtime_ns]
            for g in globs}
    empty = [g for g, fs in made.items() if not fs]
    if empty:
        return undo(f"this release made no file matching {', '.join(empty)}")
    log = root / CHANGELOG
    write_text(log, released_log(read_text(log) if log.exists() else LOG_SEED, tag))
    git("add", "--", CHANGELOG, check=True)
    git("add", "-u", check=True)
    msg = f"release {tag}"
    if left:
        msg += (f"\n\nReleased with {len(left)} staged file{'s' if len(left) > 1 else ''} left "
                "unresolved.")
    if gates:
        msg += f"\n\nReleased with --force past the hazard gates: {hazards}."
    tree = git("write-tree", check=True)
    commit = git("rev-parse", "HEAD")
    if tree != git("rev-parse", "HEAD^{tree}") or left:
        # Written with plumbing, so no hook sees it: in a metarepo this is the one commit on
        # trunk that isn't a merge, and the tag beside it is what marks it.
        commit = git("commit-tree", tree, "-p", "HEAD", "-m", msg, check=True)
        git("update-ref", f"refs/heads/{trunk}", commit, check=True)
        git("reset", "-q")
    git("tag", "-a", tag, "-m", tag, commit, check=True)
    print(f"released {tag} at {commit[:12]}.")
    # Overlapping globs match one file twice; publish.sh gets each file once, in glob order.
    built = list(dict.fromkeys(f.relative_to(root).as_posix() for fs in made.values() for f in sorted(fs)))
    for f in built:
        print(f"  {f}")
    publish = root / PUBLISH
    # The TODO line means the repo hasn't said what a release publishes yet: it never blocks.
    unset = not publish.exists() or any(l.startswith(PUBLISH_TODO) for l in read_text(publish).splitlines())
    if exports := export_targets(show_at(trunk, EXPORT)):
        # The owner reads the export between the tag and any push (rules-export.md).
        again = [Path(c).as_posix() for c in script_cmd(publish)[:-1]] + [PUBLISH, version, *built]
        print(f"Next, the publisher (a new session, `/jig:publisher`, in the checkout `jig checkout publish {tag}` makes): "
              + "; ".join(f"{python()} {DIR}/jig.py export " + (f"{shell_word(e.name)} " if len(exports) > 1 else "") + tag
                          for e in exports) + ", then it reads each diff and reports.\n"
              "Once the owner has read the export: "
              + ("git push --follow-tags" if unset else shlex.join(again)))
        return 0
    if unset:
        print("Push it: git push --follow-tags")
        return 0
    rc = run(publish, [version, *built])
    if rc:
        # The tag may already be pushed, so it stays: the release happened, the publish didn't.
        again = [Path(c).as_posix() for c in script_cmd(publish)[:-1]] + [PUBLISH, version, *built]
        # The release may have run from a subfolder; the command works from anywhere.
        print(f"released {tag} at {commit[:12]}, but {PUBLISH} exited {rc}. Run it again:\n"
              f"  cd {shlex.quote(root.as_posix())} && {shlex.join(again)}", file=sys.stderr)
        return 1
    return 0
