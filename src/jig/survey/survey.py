"""The survey: a read-only report of where a repo differs from jig's shape."""
from __future__ import annotations

import json
import os
import posixpath
import re
from pathlib import Path

from jig.base.paths import (
    ADD_CHECK, CHANGELOG, CHECK, CHECK_TEMPLATE, CONFIG, DATA_RULES, DECISIONS, DIR, FIRMWARE_CHECK, FIRMWARE_RULES, GLOSSARY,
    HANDOFFS, JOBS, LOG, OLD_EXPORT, PROCESS_DIR, PRODUCT_DIR, PROJECT_DIR, ROADMAP, RULES_CAP, RULES_DIR, is_record)
from jig.base.git import at_rev, git, matches, tracked
from jig.base.files import read_text
from jig.base.markdown import clip, unfenced
from jig.board.board import (
    Board, config_here, export_unmoved, firmware_repo, has_database, is_meta, missing_keys)
from jig.board.map import SYSTEMS
from jig.items.specs import path_spans
from jig.systems.owners import (
    board_pages, code_endings, ending_findings, frozen_systems, is_code, listing_ending,
    system_code, systems_findings, tests_unrun)
from jig.systems.forms import DATASHEETS, GENRES, folder_page, reference_file, same_page
from jig.pages.homes import guide_paths, homes_findings, product_pages, record_folders
from jig.pages.checks import (
    DOC_HOMES, PROCESS_WHY, datasheet_links, doc_homes, meta_hidden, misfiled_seams, page_problems,
    page_shapes, process_lines, shape_fix, unpaged_build, unpaged_fix)
from jig.pages.pages import (
    deep_fix, flat_page, inbound, name_forms, named_pages, owner_page, page_in)
from jig.pages.levels import (
    level_line, level_pages, named_by, page_cover, page_levels, structure_maps)
from jig.pages.findings import (
    FINDING_KINDS, REMAP, entry_problem, findings_record, home_fix, level_findings,
    remap_contradictions, state_tag, stray_fix, tagged)
from jig.pages.glossary import (
    BASIC_TERMS, README_GLOSSARY, glossary_terms, glossary_unheaded, readme_glossary)
from jig.pages.tuneup import AGENTS_CAP, rule_lines, tuneup_advisory, tuneup_line
from jig.roadmap.plan import ensure_roadmap
from jig.decisions.records import released_lines
from jig.decisions.touches import placement_hints
from jig.reviews.checks import one_core
from jig.reviews.touched import runner_gaps
from jig.hooks.install import foreign_hooks
from jig.hooks.text import project_prose, project_sections, root_doc_mentions, scope_ids


def origins(root: Path, paths: list[str], files: list[str]) -> dict[str, dict]:
    """Where each of PATHS came from, as {commit, date, subject, job, notes}: the commit that
    added it, the job whose merge brought that commit to trunk, and the job's handoff notes that
    name the file. {} for a file no commit added yet. One `git log` for them all."""
    if not paths:
        return {}
    # -c: a file added in a merge commit itself shows in no parent's diff. Its status has a letter
    # per parent (AA, or AR when the merge moved what one side added), where a plain move has a score.
    raw = git("-c", "core.quotePath=false", "-c", "log.showRoot=true", "-c", "log.showSignature=false",
              "log", "--topo-order", "-c", "-M100%",
              "--name-status", "--format=%x00%H%x1f%P%x1f%h%x1f%as%x1f%s", "HEAD", cwd=str(root))
    parents: dict[str, list[str]] = {}
    subjects: dict[str, str] = {}
    added: dict[str, tuple[str, str, str]] = {}
    # Newest first, so a file moved unchanged is followed under its old name: {name then: names now}.
    then = {p: {p} for p in paths}
    called = {p: [p] for p in paths}
    for block in raw.split("\0")[1:]:
        head, *changes = block.split("\n")
        sha, above, short, day, subject = head.split("\x1f", 4)
        parents[sha], subjects[sha] = above.split(), subject
        for status, *names in (c.split("\t") for c in changes if "\t" in c):
            now = then.pop(names[-1], None) if set(status) <= {"A", "R"} or status.startswith("R1") else None
            for p in now or ():
                if status.startswith("R1"):
                    then.setdefault(names[0], set()).add(p)
                    called[p].append(names[0])
                else:
                    added[p] = (sha, short, day)
    # Along trunk, oldest first, a merge brings what no earlier commit there had. Trunk's own
    # line, not HEAD's: on a job's branch HEAD's first parents pass through the job's syncs.
    job_of: dict[str, str] = {}
    for m in reversed(git("rev-list", "--first-parent", Board.trunk_name(root), "--", cwd=str(root)).splitlines()):
        job = re.search(r"(?:^|: )merge (\S+)$", subjects.get(m, "")) if len(parents.get(m, ())) > 1 else None
        todo = [m]
        while todo:
            c = todo.pop()
            if c in parents and c not in job_of:
                job_of[c] = job.group(1) if job else ""
                todo += parents[c]
    # Read from disk, not git: a repo keeps hundreds of notes, and a `git show` each takes seconds.
    notes: dict[str, dict[str, str]] = {}
    for n in sorted((root / HANDOFFS).glob("*.md")):
        text = read_text(n, errors="replace")
        notes.setdefault(text.split("\n", 1)[0].removeprefix("# Handoff: "), {})[n.relative_to(root).as_posix()] = text
    out = {}
    for p in paths:
        if p not in added:
            out[p] = {}
            continue
        sha, short, day = added[p]
        job = job_of.get(sha, "")
        filed = notes.get(job, {}) if job else {}
        bounds = [name_forms(n, files)[1] for n in called[p]] if filed else []
        out[p] = {"commit": short, "date": day, "subject": subjects[sha], "job": job,
                  "notes": [n for n, text in filed.items() if any(b.search(text) for b in bounds)]}
    return out


def origin_line(o: dict) -> str:
    """An origin as survey and update print it."""
    if not o:
        return "no commit adds it yet"
    return (f"added {o['date']} by {o['commit']} \"{o['subject']}\"" + (f", job {o['job']}" if o["job"] else "")
            + (f"; {', '.join(o['notes'])}" if o["notes"] else ""))


# What a repo may already have for coordinating parallel work, under its standard
# name, and the jig concept each one maps to. The survey reports these so that
# adoption speaks the repo's language, not jig's.
COORDINATION = [
    ("CODEOWNERS", "owns / shares",
     ["CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS", ".gitlab/CODEOWNERS"]),
    ("pull-request template", "the handoff note",
     [".github/PULL_REQUEST_TEMPLATE.md", ".github/pull_request_template.md",
      ".gitlab/merge_request_templates"]),
    ("git hooks (husky / pre-commit / lefthook)", "the hooks",
     [".husky", ".pre-commit-config.yaml", "lefthook.yml", ".lefthook.yml"]),
    ("agent instructions", "AGENTS.md",
     ["CLAUDE.md", "AGENTS.md", ".cursorrules", ".cursor/rules", ".windsurfrules",
      ".github/copilot-instructions.md", "GEMINI.md", ".kiro/steering"]),
    ("decision records (ADRs)", f"{DECISIONS}/: /jig:adopt moves each record of a folder of "
     "decision records there by hand, one file a decision", ["docs/adr", "docs/decisions", "doc/adr", "adr", "decisions"]),
    ("changelog", f"{CHANGELOG}: /jig:adopt moves a release log kept before jig there by hand",
     ["CHANGES.md", "HISTORY.md"]),
    ("handoff / round records", f"{DIR}/process/handoffs/",
     [".claude/handoffs", "handoffs", "docs/handoffs", "records", "docs/records"]),
    ("skills directory", ".claude/skills/ (kept as is)",
     [".claude/skills", "skills", ".cursor/skills"]),
]


def coordination_report(root: Path) -> dict:
    out: dict = {"found": [], "worktrees": 0, "open_branches": [], "homebrew_boards": [],
                 "git_hooks": []}
    folders = list(record_folders(root, tracked(root)))
    for label, maps_to, paths in COORDINATION:
        hits = [p for p in paths if (root / p).exists()]
        if label.startswith("decision records"):
            # A folder is one by what it holds, wherever it is: adr-tools writes doc/adr.
            hits = [*folders, *(p for p in hits if p not in folders)]
        if hits:
            out["found"].append({"what": label, "maps_to": maps_to, "at": hits})
    out["worktrees"] = max(0, len([l for l in git("worktree", "list", "--porcelain").splitlines()
                                   if l.startswith("worktree ")]) - 1)
    trunk = Board.trunk_name(root)
    out["open_branches"] = [b.strip("* ").strip() for b in
                            git("branch", "--no-merged", trunk).splitlines() if b.strip()]
    out["git_hooks"] = foreign_hooks()
    out["homebrew_boards"] = board_like_json(root, tracked(root))
    return out


def board_like_json(root: Path, files: list[str]) -> list[str]:
    """Tracked JSON in any root dot-folder whose entries carry owns, shares or lanes: a
    homebrew board, or jig's own under a name this copy doesn't know. Not only the tooling
    dirs: a board may sit in a dot-folder of any name."""
    out = []
    for f in files:
        if f.endswith(".json") and f.startswith(".") and "/" in f and f not in (CONFIG, SYSTEMS, JOBS):
            try:
                txt = read_text(root / f, errors="replace")
            except OSError:
                continue
            if '"owns"' in txt or '"shares"' in txt or '"lanes"' in txt:
                out.append(f)
    return out


def gone_paths(trunk: str, pages: dict[str, str]) -> list[dict]:
    """Each backticked path a page (path → text) names that trunk once held and no longer does,
    with its line. Only a path trunk deleted: one it never held is an example, another repo's
    file or a word with a dot, which no pattern tells from a mistake."""
    named = [(f, n, span) for f, text in pages.items() for lines in [text.splitlines()]
             for n, (line, prose) in enumerate(zip(lines, unfenced(lines)), 1) if prose
             for span in path_spans(line)]

    def with_folders(names: str) -> set[str]:
        files = set(filter(None, names.splitlines()))
        return files | {p.as_posix() for f in files for p in Path(f).parents}
    quiet = ("-c", "core.quotePath=false")
    here = with_folders(git(*quiet, "ls-tree", "-r", "--full-tree", "--name-only", trunk))
    # `src/pay.py:12` names the file; a folder's trailing slash goes with normpath.
    named = [(f, n, span, path) for f, n, span in named
             if (path := posixpath.normpath(re.sub(r":\d[\d-]*$", "", span.split("§")[0].strip()))) not in here]
    if not named:
        return []
    # No renames: a moved file's old path is as gone as a deleted one's.
    gone = with_folders(git(*quiet, "log", "--no-renames", "--no-relative", "--diff-filter=D", "--name-only", "--format=", trunk))
    return [{"path": f, "line": n, "names": span} for f, n, span, path in named if path in gone]


# A shell test for whether a tool is installed, and what ends a check when it isn't.
TOOL_PROBE = re.compile(r"(?:\bcommand\s+-[vV]|\bwhich|\bhash|\btype(?:\s+-\w+)?)\s+[\"']?[\w$./-]")
STOPS = re.compile(r"\bfail\b|\bdie\b|\b(?:exit|return)\s+(?:[1-9]|\"?\$)|\bfalse\b")


def silent_skips(text: str) -> list[dict]:
    """Each line of the check script TEXT that asks whether a tool is installed and goes on when it
    isn't, as {line, text}. A pattern: jig's own helper, `need`, is what tells for sure."""
    # Comments blanked, so a word in one is never read as a command.
    lines = ["" if l.lstrip().startswith("#") else l for l in text.splitlines()]
    out, helper = [], False
    for i, line in enumerate(lines):
        # Inside `need` the probe is the helper's own.
        helper = bool(re.match(r"need\s*\(\)", line)) or helper and not line.startswith("}")
        m = TOOL_PROBE.search(line)
        if helper or not m or line[:m.start()].rstrip().endswith("$("):
            continue
        if re.match(r"\s*(?:el)?if\b", line):
            then, other = if_branches(lines, i)
            absent = then if re.search(r"!\s*$", line[:m.start()]) else other
        elif "||" in line[m.end():]:
            rest = line[m.end():].partition("||")[2]
            absent = rest
            if rest.rstrip().endswith("{"):
                end = next((j for j in range(i + 1, len(lines)) if lines[j].strip().startswith("}")), i)
                absent = "\n".join(lines[i + 1:end])
        elif "&&" in line[m.end():]:
            absent = ""
        else:
            continue          # its result is read elsewhere, which no pattern follows
        if not STOPS.search(absent):
            out.append({"line": i + 1, "text": line.strip()})
    return out


def if_branches(lines: list[str], i: int) -> tuple[str, str]:
    """What the `if` or `elif` at line I runs when true, and when not, up to its own `fi`."""
    head = lines[i].partition("then")[2]
    parts, depth, side = [[head], []], 0, 0
    if re.search(r"\bfi\b", head):
        yes, _, no = head.partition("else")
        return yes, no
    for l in lines[i + 1:]:
        word = l.split()[0].rstrip(";") if l.split() else ""
        if word == "if" and not re.search(r"\bfi\s*(?:;|$)", l):
            depth += 1
        elif word == "fi":
            if not depth:
                break
            depth -= 1
        elif word in ("else", "elif") and not depth:
            side = 1
        parts[side].append(l)
    return "\n".join(parts[0]), "\n".join(parts[1])


def cmd_survey(root: Path, args) -> int:
    files = tracked(root)
    md = [f for f in files if f.endswith(".md")]
    # Survey runs on repos that have no board yet; then nothing is declared.
    try:
        loaded = Board.load(root)
        board, advice = loaded.data, tuneup_advisory(root, loaded)
    except SystemExit:
        board, advice = {}, None
    # A file a system's code claims is code whatever its ending or folder.
    src = [f for f in files if is_code(f, code_endings(board)) or matches(f, system_code(board))]
    if board:
        ensure_roadmap(root)
    not_docs = board.get("not_docs") or []
    report: dict = {"markdown": [], "homeless": [], "oversized": [], "present": {}, "tuneup_advisory": advice,
                    "src_count": len(src), "not_docs": not_docs,
                    # "docs-src/" reads like a directory but matches nothing; say so, or
                    # the files it meant to cover are back on the homeless list unexplained.
                    "not_docs_unmatched": [g for g in not_docs
                                          if not any(matches(f, [g]) for f in files)]}

    deep = board.get("deep_subsystems") if isinstance(board.get("deep_subsystems"), dict) else {}
    # A trailing slash or a missing docs/ approves no folder, silently; say so.
    report["deep_unmatched"] = [k for k in deep if not any(f.startswith(f"{k}/") or f == f"{k}.md" for f in files)]
    docmap = named_pages(board)
    homes = {h["path"]: h for h in doc_homes(root, files, not_docs, deep=deep, docmap=docmap)}
    for f in md:
        n = rule_lines(read_text(root / f, errors="replace")) if (root / f).exists() else 0
        last = git("log", "-1", "--format=%ad", "--date=short", "--", f)
        home = homes.get(f)
        entry = {"path": f, "lines": n, "last_commit": last,
                 "inbound": len(home["naming"]) if home else inbound(root, f, files)}
        report["markdown"].append(entry)
        if home:
            report["homeless"].append({**entry, **{k: home[k] for k in ("kind", "to", "fold", "naming", "named_at")}})
        if f in ("AGENTS.md", "CLAUDE.md") and n > AGENTS_CAP:  # rule lines, not raw lines
            report["oversized"].append(entry)

    report["long_rules"] = [{"path": f.relative_to(root).as_posix(), "lines": n}
                            for f in sorted((root / RULES_DIR).glob("*.md"))
                            if (n := len(read_text(f, errors="replace").splitlines())) > RULES_CAP]

    # rules-data.md: a repo with a database runs `jig schema check` in its quick check, or no stop
    # holds the rules it checks (D1 to D8, D10, D13 to D15, D18). The template carries the step commented, as it carries the build lines.
    chk = root / CHECK
    report["schema_check_missing"] = has_database(board) and not (
        chk.is_file() and any(re.search(r"\bschema check\b", l) and not l.lstrip().startswith("#")
                              for l in read_text(chk, errors="replace").splitlines()))
    # rules-firmware.md: the same for its check, which holds nothing until check.sh runs it.
    report["firmware_check_missing"] = firmware_repo(root) and not (
        chk.is_file() and any(Path(FIRMWARE_CHECK).name in l and not l.lstrip().startswith("#")
                              for l in read_text(chk, errors="replace").splitlines()))
    report["silent_skips"] = silent_skips(read_text(chk, errors="replace")) if chk.is_file() else []
    report["tests_unrun"] = tests_unrun(root, board)
    report["one_core"] = one_core()
    # A repo with nothing to check has no check.sh. The spec template and the ledgers are made on first use, so their absence is no gap.
    for name in ("AGENTS.md", "CLAUDE.md", PRODUCT_DIR, PROJECT_DIR, PROCESS_DIR, f"{DIR}/process/scripts/setup.sh",
                 f"{DIR}/jig.py", RULES_DIR, CONFIG, SYSTEMS, JOBS):
        report["present"][name] = (root / name).exists()
    report["config_missing"] = missing_keys(config_here(root)) if (root / CONFIG).is_file() else {}
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    hook = common / "hooks" / "pre-commit"
    report["present"]["git hooks"] = hook.exists() and "jig hook" in read_text(hook)

    report["coordination"] = coordination_report(root)
    report["export_unmoved"] = export_unmoved(root)
    report["docmap_present"] = bool(board.get("docmap"))
    # The fold-in asks about a page only when docmap names it, so a board page left out
    # of docmap is never checked against the code that targets that board.
    boards = board_pages(board)
    report["boards_unmapped"] = [f for f in boards if not any(same_page(k, f) for k in (board.get("docmap") or {}))]
    report["boards_missing"] = [f for f in boards if page_in(f, set(files)) not in files]
    report["boards_unpaged"] = [{"path": f, "page": p} for f, p in unpaged_build(board, files)]
    report.update(systems_findings(board, files, src))
    report.update(runner_gaps(board, files))
    report["frozen"] = list(frozen_systems(board))
    have = set(files)

    def read(f: str) -> str:
        return read_text(root / f, errors="replace") if (root / f).is_file() else ""
    guides = set(guide_paths(root))
    flats = {f for f in md if flat_page(f, have, docmap, read) and f not in guides}
    pages = [f for f in md if (folder_page(f) or f in flats) and f not in homes and not matches(f, not_docs)]
    # The repo's own files that hold its docs structure are evidence too, not only its pages.
    bmap = board.get("docmap") if isinstance(board.get("docmap"), dict) else {}
    lpages = level_pages(files, board, read) if GENRES is None else []
    report["structure_maps"] = structure_maps(root, files, lpages, page_cover(files, bmap, lpages), read)
    report["levels"] = page_levels(root, files, board, read, args.levels, report["structure_maps"])
    sections = frozenset(e["path"] for e in report["levels"] if e["level"] == "section")
    report["page_shapes"] = page_shapes(root, files, not_docs, docmap, set(homes), read, sections)
    report["seams_misfiled"] = misfiled_seams(files, board)
    report["datasheets_unlinked"], report["datasheets_missing"], report["datasheets_misplaced"] = datasheet_links(
        root, files, pages, deep, not_docs)
    report["datasheets_orphan"] = [f for f in files if reference_file(f) and not f.endswith(".md")
                                   and not matches(f, not_docs)
                                   and not reference_file(f, have)]
    origin = origins(root, [*homes, *report["code_unclaimed"], *report["datasheets_orphan"]], files)
    for e in report["homeless"]:
        e["origin"] = origin[e["path"]]
    report["genres"] = None if GENRES is None else list(GENRES)
    report["not_docs_hiding"] = meta_hidden(root, files, not_docs, read)
    report["decision_placement"] = placement_hints(root, Board.trunk_name(root))
    readme = root / "README.md"
    gloss = read(GLOSSARY) if GLOSSARY in files else ""
    report["glossary_terms"] = glossary_terms(gloss)
    report["glossary_unheaded"] = glossary_unheaded(gloss)
    # The old home, which update moves: a repo already on docs/glossary.md has no finding.
    report["readme_glossary"] = ("README.md" in files and readme.is_file()
                                 and readme_glossary(read_text(readme, errors="replace")) is not None)
    report["page_contract"] = [
        {"path": f, "problems": probs} for f in md
        if (folder_page(f) or f in flats) and (f not in homes or homes[f]["kind"] == "deep")
        and not matches(f, not_docs) and f != GLOSSARY
        and (probs := page_problems(read_text(root / f, errors="replace") if (root / f).exists() else ""))]
    product = product_pages(root, md)
    sids = scope_ids(at_rev(Board.trunk_name(root), ROADMAP))
    report["project_in_product"] = [
        {"path": f, "problems": probs} for f in product
        if (probs := (project_sections(read(f)) if f != LOG else []) + project_prose(read(f), sids))]
    report["process_in_pages"] = process_lines(root, product)
    report["gone_paths"] = gone_paths(Board.trunk_name(root), {
        f: read(f) for f in product if f.startswith("docs/") and not reference_file(f)})
    report["root_docs_named"] = [
        {"path": f, "lines": hits} for f in product if f == LOG or f.startswith("docs/") or is_record(f)
        if (hits := root_doc_mentions(f, read(f), released_lines(read(f)) if f == LOG else set()))]
    rec = findings_record(board)
    report["homeless"] = [tagged(e, rec) for e in report["homeless"]]
    report["page_shapes"] = [tagged(e, rec) for e in report["page_shapes"]]
    report["page_contract"] = [tagged({**e, "kind": "contract"}, rec) for e in report["page_contract"]]
    report["level_findings"] = [tagged(e, rec) for e in level_findings(
        report["levels"], set(homes), {e["path"] for e in report["seams_misfiled"]})]
    report["process_in_pages"] = [tagged(e, rec) for e in report["process_in_pages"]]
    report["endings"] = [tagged(e, rec) for e in ending_findings(files, board)]
    finds = {e["id"]: e for e in report["homeless"] + report["page_shapes"] + report["page_contract"]
             + report["level_findings"] + report["process_in_pages"]
             + report["endings"] if "id" in e}
    report["remap_contradictions"] = remap_contradictions(
        root, files, board, at_rev(Board.trunk_name(root), REMAP))
    raw_rec = board.get("findings") if isinstance(board.get("findings"), dict) else {}
    report["findings_not_counted"] = [{"id": k, "why": w} for k, v in raw_rec.items()
                                      if (w := entry_problem(k, v))]
    # An exception jig never drops, so one whose finding is gone waits for the owner. While
    # a remap is open the pages are mid-move and its last step settles them: not listed until then.
    # Every kind of document has one home (rules-docs.md, Homes): what breaks one, with where it goes.
    report["homes"] = [{"path": f, "fix": fix} for f, fix in homes_findings(root, files, board, read)]
    report["exceptions_unused"] = [] if at_rev(Board.trunk_name(root), REMAP) else [
        {"id": k, "outcome": v} for k, v in rec.items()
        if v.startswith("exception:") and k.partition(":")[0] in FINDING_KINDS and k not in finds]
    if args.json:
        print(json.dumps(report, indent=2))
        return 0

    def came(f: str) -> str:
        return f"\n      {origin_line(origin[f])}"
    if advice:
        print(tuneup_line(advice))
    print(f"{len(md)} markdown files ({len(src)} source files). Line counts are rule lines:\n"
          "blank lines, headings and table rows are not counted.\n")
    missing = [k for k, v in report["present"].items() if not v]
    print("jig pieces present: " + (", ".join(k for k, v in report["present"].items() if v) or "none"))
    if missing:
        print("                 missing: " + ", ".join(missing))
    for step in report["config_missing"].values():
        print(f"{CONFIG}: {step}")
    if report["frozen"]:
        print(f"\nFrozen systems, whose code changes only on the owner's waiver ({RULES_DIR}/rules-jobs.md, R9): "
              + ", ".join(report["frozen"]))
    if report["oversized"]:
        print(f"\nToo long to be always-loaded: cut to 40 lines. A rule every task needs stays; the "
              f"rest of how the repo is\nworked, code style included, goes to a section of "
              f"{DIR}/process/process.md, a release step to {DIR}/process/scripts/release.sh,\na fact about the "
              "product to its system's page, history to git. How the repo is worked never goes "
              "to a page:")
        for e in report["oversized"]:
            print(f"  {e['path']:<40} {e['lines']} lines")
    if report["tests_unrun"]:
        print("\n" + report["tests_unrun"])
    if report["one_core"]:
        print("\njig saw about one core in use in the last two complete checks: if the test runner can run "
              "side by side, pass it `$JIG_QUEUE_WIDTH`")
    if report["silent_skips"]:
        print(f"\nLines of {CHECK} that go on when a tool isn't installed, so the check passes without its step: "
              f"name the tool with `need` ({CHECK_TEMPLATE}), or `need --optional` with the reason it may be skipped:")
        for e in report["silent_skips"]:
            print(f"  {e['line']}: {e['text']}")
    # With no check.sh there is no step to uncomment yet.
    add = "" if (root / CHECK).is_file() else f"{ADD_CHECK}; "
    if report["schema_check_missing"]:
        print(f"\nThe config sets `data`, and {CHECK} doesn't run `jig schema check`: {add}"
              f"uncomment its step, so each stop holds the data rules ({RULES_DIR}/{DATA_RULES})")
    if report["firmware_check_missing"]:
        print(f"\nThis repo follows the firmware rules, and {CHECK} doesn't run "
              f"{Path(FIRMWARE_CHECK).name}: {add}add its step ({RULES_DIR}/{FIRMWARE_RULES}, How a rule is held)")
    if report["export_unmoved"]:
        print(f"\n{OLD_EXPORT}: {report['export_unmoved']}")
    if report["long_rules"]:
        print(f"\nRulesets over {RULES_CAP} lines, each loaded whole by the roles that read it: a refine "
              "pass may cut what no role needs. Reported, never refused:")
        for e in report["long_rules"]:
            print(f"  {e['path']:<40} {e['lines']} lines")
    for kind, title in (("rules", "Agent instruction files off root"),
                        ("copy", f"Copies of jig's rules in {RULES_DIR}/"),
                        ("reserved", f"Pages named {DATASHEETS}, a reserved name")):
        found = [e for e in report["homeless"] if e["kind"] == kind]
        if found:
            print(f"\n{title}:")
            for e in found:
                print(f"  {e['path']}: {home_fix(e)}{state_tag(e, rec)}{came(e['path'])}")
    misplaced = [e for e in report["homeless"] if e["kind"] == "page"]
    if misplaced:
        have = set(files)
        print(f"\nPages outside the docs tree ({RULES_DIR}/rules-docs.md, Documentation); move each, "
              "or nest it\nunder its system's folder if it is a subsystem:")
        for e in misplaced:
            # A folder page owns its own folder: what it sits in is the folder above.
            p = e["path"]
            inside = owner_page(os.path.dirname(p) if folder_page(p) else p, have, deep)
            # At a metarepo's root, nothing in the path says which genre: the remap picks one.
            to = e["to"] or f"docs/<genre>/{Path(e['path']).name}"
            print(f"  {e['path']} → {to}{' (fold it in: that page exists)' if e['fold'] else ''}"
                  + (f" (a subsystem candidate: it sits in {inside}'s folder)" if inside else "")
                  + state_tag(e, rec) + came(e["path"]))
    if report["decision_placement"]:
        print("\nPages two pararepos' decisions touch, and no decision here does: the ruling is "
              "probably the metarepo's:")
        for line in report["decision_placement"]:
            print(f"  {line}")
    for e in report["not_docs_hiding"]:
        print(f"\n`not_docs` glob {e['glob']} hides {len(e['pages'])} page{'s' if len(e['pages']) > 1 else ''} "
              f"of this metarepo ({', '.join(e['pages'][:3])}{' …' if len(e['pages']) > 3 else ''}): "
              "drop it from not_docs so they convert")
    ungenred = [e for e in report["homeless"] if e["kind"] == "genre"]
    if ungenred:
        print(f"\nPages under docs/ in no genre folder ({RULES_DIR}/rules-docs.md, Genre folders): "
              "a metarepo's\npages are docs/<genre>/<name>.md:")
        for e in ungenred:
            g = e["path"].split("/")[1] if e["path"].count("/") > 1 else ""
            print(f"  {e['path']}: " + (f"{g}/ is no genre {SYSTEMS} declares ({', '.join(GENRES or ())}): "
                                        f"move it under one, or add {g} to genres" if g else
                                        f"needs a genre: move it to docs/<genre>/{Path(e['path']).name}")
                  + came(e["path"]))
    if report["page_shapes"]:
        print(f"\nPages in the wrong shape ({RULES_DIR}/rules-docs.md, Documentation): a page is one file, "
              "flat in its\nparent's folder, until it holds another; then it moves into a folder "
              "named for it:")
        for e in report["page_shapes"]:
            print(f"  {e['path']}: {shape_fix(e)}{state_tag(e, rec)}")
    if report["seams_misfiled"]:
        print(f"\nPages in one system's folder that cover another's files ({RULES_DIR}/rules-docs.md, "
              "Documentation):")
        for e in report["seams_misfiled"]:
            print(f"  {e['path']}: covers files of two systems (also {e['other']}'s): a seam "
                  "lives in their nearest shared folder")
    below = [e for e in report["homeless"] if e["kind"] == "deep"]
    if below:
        print(f"\nPages below a subsystem ({RULES_DIR}/rules-docs.md, Documentation). Each line says what to do; "
              f"only a page\nwith files of its own may be proposed to the owner for {SYSTEMS} deep_subsystems:")
        levels = {e["path"]: e for e in report["levels"]}
        for e in below:
            print(f"  {e['path']}: {deep_fix(e, deep, levels.get(e['path']))}{state_tag(e, rec)}{came(e['path'])}")
    # One answer per page: a deep page and a misfiled seam are answered under their own headings.
    nofiles = report["level_findings"]
    if nofiles:
        print(f"\nPages below a system that own no files, or that no system names ({RULES_DIR}/rules-docs.md, "
              "Documentation:\na subsystem has files of its own):")
        for e in nofiles:
            print(f"  {e['path']}: {level_line(e)}{state_tag(e, rec)}")
    if report["structure_maps"]:
        print("\nFiles that declare the docs structure: one that declares the systems' files is a second "
              "declaration,\nand the two must change together: keep one, or derive one from the other:")
        for m in report["structure_maps"]:
            print(f"  {m['path']}: declares {', '.join(m['declares'])}; "
                  + (f"differs from {SYSTEMS} for {', '.join(m['differs'])}" if m["differs"]
                     else f"the same files as {SYSTEMS}")
                  + named_by(m["naming"]))
    if args.levels:
        print("\nPage levels, from evidence (own files, structure maps, CODEOWNERS, manifests, imports):")
        for e in report["levels"]:
            print(f"  {e['path']}: {level_line(e)}")
    if report["homes"]:
        print(f"\nOff their homes ({RULES_DIR}/rules-docs.md, Homes): /jig:update proposes each move:")
        for e in report["homes"]:
            print(f"  {e['path']}: {e['fix']}")
    strays = [e for e in report["homeless"] if e["kind"] == "stray" and not e["to"]]
    for e in (e for e in report["homeless"] if e["kind"] == "stray" and e["to"]):
        print(f"\n{e['path']} → {e['to']}: {stray_fix(e['to'])}{named_by(e['naming'])}{came(e['path'])}")
    if strays:
        linked = sorted((e for e in strays if e["inbound"] > 0),
                        key=lambda e: -e["inbound"])
        cold = sorted((e for e in strays if e["inbound"] == 0),
                      key=lambda e: -e["lines"])
        if linked:
            print("\nNo home in the taxonomy, but other files point at them — these are"
                  "\nmisfiled, not stale. Give each a home; do not drop them:")
            for e in linked:
                print(f"  {e['path']:<44} {e['lines']:>5} lines  {e['inbound']:>4} inbound"
                      f"  last {e['last_commit'] or '?'}{named_by(e['naming'])}{came(e['path'])}")
                if not any(n.endswith(".md") for n in e["naming"]):
                    folder = os.path.dirname(e["path"])
                    print(f"      only code names it: if it ships with that code, `{f'{folder}/**' if folder else e['path']}`"
                          f" under `not_docs` in {SYSTEMS} covers it")
        if cold:
            print("\nNo home and nothing links them."
                  "\nGive each a job or let git keep it:")
            for e in cold:
                print(f"  {e['path']:<44} {e['lines']:>5} lines  last {e['last_commit'] or '?'}{came(e['path'])}")
        print(f"\nIf a directory ships markdown as code, list it under `not_docs` in {SYSTEMS}"
              " as a glob such as `dir/**`.")
    if report["deep_unmatched"]:
        print(f"\n{SYSTEMS} deep_subsystems keys that name no tracked folder (no trailing /, "
              "and the path starts at docs/):")
        for k in report["deep_unmatched"]:
            print(f"  {k}")
    if report["not_docs_unmatched"]:
        print("\n`not_docs` globs that match no tracked file (a directory needs `/**`):")
        for g in report["not_docs_unmatched"]:
            print(f"  {g}")
    if src and not report["docmap_present"]:
        print("\nNo systems: handoff cannot tell which page a change touches, nor next which tests it runs."
              f"\nName each system's page, code and tests in {SYSTEMS} (see {RULES_DIR}/rules-systems.md).")
    if report["code_unclaimed"]:
        print(f"\nCode files in no system ({RULES_DIR}/rules-systems.md): add each to a system's code in {SYSTEMS}:")
        for f in report["code_unclaimed"]:
            print(f"  {f}: {origin_line(origin[f])}")
    if report["systems_untested"]:
        print(f"\nSystems with no tests and no check: list each one's test files or smoke sections under `tests` in {SYSTEMS}, "
              "or the command that guards it as its `check`:")
        for n in report["systems_untested"]:
            print(f"  {n}")
    if report["tests_unnamed"]:
        print(f"\nTest files `test_files` matches that no system names, so a gate runs one only when a job changes it or a file it "
              f"imports: add each to the `tests` of the system it guards in {SYSTEMS}:")
        for f in report["tests_unnamed"]:
            print(f"  {f}")
    if report["test_globs_empty"]:
        print(f"\n`test_files` globs in {SYSTEMS} that match no file:")
        for g in report["test_globs_empty"]:
            print(f"  {g}")
    if report["tests_unmatched"]:
        print("\n`tests` entries `test_files` matches nowhere. A helper goes under a glob in the system's `tests`, where it owes "
              "nothing; a test run by hand stays listed:")
        for e in report["tests_unmatched"]:
            print(f"  {e['system']}: {e['entry']}")
    if report["tests_partly"]:
        print("\n`tests` entries `test_files` matches in part. The files left over owe nothing; if one is a test, give "
              "`test_files` a glob that matches it:")
        for e in report["tests_partly"]:
            print(f"  {e['system']}: {e['entry']}: {', '.join(e['left'])}")
    if report["pages_no_code"]:
        print(f"\nSystem pages covering no code: each one's `code` globs in {SYSTEMS} match no tracked file:")
        for e in report["pages_no_code"]:
            print(f"  {e['system']}: {e['page']}")
    if report["boards_missing"]:
        print(f"\n{SYSTEMS} boards entries that name no tracked page:")
        for f in report["boards_missing"]:
            print(f"  {f}")
    if report["boards_unpaged"]:
        print("\nBoard-build files no board page covers: jig gate refuses a branch that changes one:")
        for e in report["boards_unpaged"]:
            print(f"  {e['path']}: {unpaged_fix(e['path'], e['page'])}")
    if report["boards_unmapped"]:
        print("\nBoard pages no system names: no handoff will ask whether they still"
              "\nmatch the code. Make each a system's page, its code the code that targets its board:")
        for f in report["boards_unmapped"]:
            print(f"  {f}")
    if report["readme_glossary"]:
        print(f"\nREADME.md has a {README_GLOSSARY} section: the glossary's home is {GLOSSARY}, since "
              f"pages cite its terms and docs point only at docs ({RULES_DIR}/rules-docs.md, Documentation). "
              f"Move its terms there by hand, and repoint what cites them.")
    if report["glossary_unheaded"]:
        terms = report["glossary_unheaded"]
        print(f"\nTerms in {GLOSSARY} written as bold words, not headings: {len(terms)} "
              f"({', '.join(terms[:5])}{' …' if len(terms) > 5 else ''}).\nMake each a `### <term>` "
              f"heading, so `{GLOSSARY} § <term>` names it ({RULES_DIR}/rules-docs.md, Documentation).")
    if report["root_docs_named"]:
        print(f"\nPages and decision records that name a root document ({RULES_DIR}/rules-docs.md, Documentation): "
              f"docs point only at docs; a root document may point into docs/, never the reverse:")
        for e in report["root_docs_named"]:
            for n, line in e["lines"]:
                print(f"  {e['path']}:{n}: {clip(line.strip())}")
    if report["page_contract"]:
        print(f"\nPages off the page contract ({RULES_DIR}/rules-docs.md, Documentation):")
        for e in report["page_contract"]:
            for p in e["problems"]:
                print(f"  {e['path']}: {p}" + state_tag(e, rec))
    if report["project_in_product"]:
        print(f"\nThe project in the product's pages and entries ({RULES_DIR}/rules-docs.md, Documentation): a "
              f"page or an entry says\nwhat the product does today; phases, order and parked work "
              f"live in {ROADMAP}:")
        for e in report["project_in_product"]:
            for p in e["problems"]:
                print(f"  {e['path']}: {p}")
    if report["process_in_pages"]:
        print(f"\nHow the repository is worked, in the product's pages ({RULES_DIR}/rules-docs.md, Documentation: "
              f"Product and process):\neach line {PROCESS_WHY}:")
        for e in report["process_in_pages"]:
            print(f'  {e["path"]}:{e["line"]}: "{e["names"]}"' + state_tag(e, rec))
    if report["gone_paths"]:
        print("\nPaths a page names that trunk no longer has: fix the page, or name the path the code moved to:")
        for e in report["gone_paths"]:
            print(f'  {e["path"]}:{e["line"]}: {e["names"]}')
    if report["endings"]:
        print(f"\nEndings of files no system claims, neither code nor answered ({RULES_DIR}/rules-systems.md, "
              f"What the map leaves out):\nlist each that is product code, as its line says, or record "
              "the owner's exception that it isn't:")
        for e in report["endings"]:
            print(f"  {e['ref']}: {', '.join(e['files'][:3])}{' …' if len(e['files']) > 3 else ''}" + state_tag(e, rec))
            if e["outcome"] is None:
                print(f"    code: {listing_ending(e['ref'], board)}")
    if report["datasheets_unlinked"]:
        print(f"\nFiles in a page's folder, or in docs/{DATASHEETS}/, that no page links: link each"
              "\nfrom the page that leans on it (a datasheet from its Components table), or drop it:")
        for f in report["datasheets_unlinked"]:
            print(f"  {f}")
    if report["datasheets_orphan"]:
        print(f"\nFiles in a {DATASHEETS}/ folder that is in no page's folder: move each into the "
              f"{DATASHEETS}/\nof the page that uses it, or of the nearest folder two pages share "
              f"(docs/{DATASHEETS}/ at the top):")
        for f in report["datasheets_orphan"]:
            print(f"  {f}: {origin_line(origin[f])}")
    if report["datasheets_missing"]:
        print(f"\nPages linking a file under {DATASHEETS}/ that doesn't exist: fetch it again from"
              "\nthe source URL the page records, and check its hash:")
        for page, target in report["datasheets_missing"]:
            print(f"  {page:<40} -> {target}")
    if report["datasheets_misplaced"]:
        print(f"\nPages linking a datasheet in another page's {DATASHEETS}/: a datasheet two pages "
              "use lives in\nthe nearest folder both share. Move it there, and relink both pages:")
        for page, target, home in report["datasheets_misplaced"]:
            print(f"  {page} -> {target}: move it to {home}")
    if report["findings_not_counted"]:
        print(f"\n{CONFIG} findings entries that count as no answer ({RULES_DIR}/rules-docs.md, Documentation):")
        for e in report["findings_not_counted"]:
            print(f"  {e['id']}: {e['why']}")
    if report["exceptions_unused"]:
        print(f"\n{CONFIG} findings exceptions that answer no finding now ({RULES_DIR}/rules-docs.md, "
              "Documentation): drop each on trunk, or record it at the page's new path:")
        for e in report["exceptions_unused"]:
            print(f"  {e['id']}: {e['outcome']}")
    if report["remap_contradictions"]:
        print(f"\nRemap rows that keep a page where survey moves it, with no exception recorded "
              f"({RULES_DIR}/rules-docs.md, Documentation):")
        for c in report["remap_contradictions"]:
            print(f"  {c['path']}: survey moves it to {c['to']}; move it in the remap, or record "
                  f"\"{c['id']}\": \"exception: <the owner's reason>\" in findings")
    co = report["coordination"]
    print("\nHow parallel work is coordinated today (and what each maps to in jig):")
    for f in co["found"]:
        print(f"  {f['what']:<42} -> {f['maps_to']:<32} {', '.join(f['at'])}")
    if co["git_hooks"]:
        print(f"  {'git hooks installed':<42} -> {'the hooks':<32} {', '.join(co['git_hooks'])}")
    if co["homebrew_boards"]:
        print(f"  {'a homebrew board (owns/shares/jobs)':<42} -> {'the board':<32} "
              f"{', '.join(co['homebrew_boards'])}")
    if co["worktrees"]:
        print(f"  {'git worktrees in use':<42} -> {'one per job':<32} {co['worktrees']} linked")
    if co["open_branches"]:
        n = len(co["open_branches"])
        print(f"  {'branches not merged into trunk':<42} -> {'jobs to adopt':<32} "
              f"{n}: {', '.join(co['open_branches'][:6])}{' …' if n > 6 else ''}")
    if not any([co["found"], co["git_hooks"], co["homebrew_boards"], co["worktrees"],
                co["open_branches"]]):
        print("  none found — a single-session repo; jobs need no setup until a second session starts")
    homes_line = dict(DOC_HOMES)
    if GENRES is not None:
        homes_line["docs/"] = (
            "the definitions this metarepo holds: docs/<genre>/<name>.md each page, in a genre folder "
            f"({', '.join(GENRES) if GENRES else f'any folder under docs/, until {SYSTEMS} declares genres'}); "
            f"a genre has no page, its term is a ### heading under # {BASIC_TERMS} in {GLOSSARY}, the one file directly in docs/; a page holding "
            "other files moves into docs/<genre>/<name>/<name>.md; decision registers stay where they are")
    print("\nDoc homes: " + "; ".join(f"{k} = {v}" for k, v in homes_line.items()))
    outside = (any(h["kind"] in ("page", "genre") for h in report["homeless"])
               or bool(report["not_docs_hiding"]))
    # On jig, adopt converts the pages outside the docs tree and update fixes a page in place.
    on_jig = (root / CONFIG).exists()
    # A deep page is folded or approved, not edited where it sits, as update leaves it.
    in_place = [e for e in report["page_contract"] if e["path"] not in homes]
    project = (f", and move the project listed above to {ROADMAP} on the owner's word"
               if report["project_in_product"] else "")
    # A finding unanswered, or approved and not yet carried out, still stands: the last line
    # never says there is nothing to do while one does.
    unanswered = len([e for e in finds.values() if e["outcome"] is None])
    approved = len([e for e in finds.values() if e["outcome"] == "approved"])
    remapped, unused = len(report["remap_contradictions"]), len(report["exceptions_unused"])
    # Each count names who acts on it: update records answers and makes the moves it can; an
    # unused exception and a remap row are the owner's edits on trunk; a metarepo's move is a job's.
    def count(n: int, what: str, route: str) -> list[str]:
        return [f"{n} {what.format(s='s' if n != 1 else '')}: {route}"] if n else []
    counts = (count(unanswered, "finding{s} not answered", "run /jig:update to record an answer to each")
              + count(approved, "finding{s} approved and not done", "move each in a job (M4)"
                      if is_meta(root)
                      else "run /jig:update to carry out the moves, and make the edits by hand")
              + count(unused, "exception{s} answering no finding",
                      "drop each on trunk, or record it at the page's new path")
              + count(remapped, "remap row{s} keeping a page survey moves",
                      "move each page in the remap, or record the owner's exception"))
    standing = "; ".join(counts) if counts and on_jig else ""
    verdict = ("Pages outside the docs tree: run /jig:adopt to convert them."
          if outside and on_jig else "Pages off the page contract where they sit: run /jig:update "
          "to review each in place." if in_place and on_jig
          else "On jig already, no page to convert: give each file above its home" + project + "."
          if report["homeless"] and on_jig else f"On jig already{project or ': nothing to do'}."
          if on_jig else "Run /jig:adopt to turn this into a migration plan.")
    # Pages off the contract in place are among the findings not answered: one route says both.
    if standing and verdict.startswith("Pages off the page contract where they sit") and unanswered:
        verdict = "On jig already: nothing to do."
        standing = standing.replace("run /jig:update to record an answer to each",
                                    "run /jig:update to review each in place and record an answer to each", 1)
    if standing:
        verdict = (f"On jig already: {standing}." if verdict.endswith(": nothing to do.")
                   else f"{verdict} {standing[0].upper()}{standing[1:]}.")
    print(verdict)
    return 0


def instruction_files(root: Path, files: list[str]) -> list[str]:
    """The always-loaded agent-instruction files the repo tracks, as COORDINATION names them."""
    paths = next(p for name, _, p in COORDINATION if name == "agent instructions")
    return [f for f in files if any(f == p or f.startswith(p + "/") for p in paths)]
