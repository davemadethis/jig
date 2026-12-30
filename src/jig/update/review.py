"""What update lists for the owner to settle by hand."""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from jig.base.paths import (
    CITES, CONFIG, DECISIONS, DIR, GLOSSARY, HANDOFFS, JOBS, ROADMAP, RULES_DIR, SPECS, STAGING,
    TOOL_FILES, is_record)
from jig.base.git import at_rev, cwd_env, git, git_common, matches, read_raw
from jig.base.files import read_text, shell_word
from jig.base.markdown import squeeze
from jig.board.board import GONE_BOARD_KEYS, Board, config_at, config_here, is_meta
from jig.board.map import SYSTEMS
from jig.family.family import family_record, unmoved_family
from jig.items.items import (
    OLD_ENTRY_IN_JSON, RETIRED_ITEM_KEYS, ULID, body_top, is_item, is_spec, item_header, new_item_id)
from jig.workflows.roles import FLOWS, HUBNODE_STEPS, ROLES, flow_steps, step_owner
from jig.systems.forms import GENRES, folder_page, page_folder
from jig.pages.homes import guide_paths, homes_findings, product_pages
from jig.pages.checks import (
    PROCESS_WHY, doc_homes, form_candidates, misfiled_seams, page_problems, page_shapes,
    process_lines, shape_fix)
from jig.pages.pages import deep_fix, flat_page, flat_spot, named_pages
from jig.pages.levels import level_line, page_levels
from jig.pages.findings import findings_record, home_fix, level_findings, state_tag, stray_fix
from jig.pages.glossary import glossary_problems
from jig.roadmap.plan import NO_PHASE, leftover_roadmap, roadmap_records
from jig.roadmap.states import note_spec
from jig.decisions.records import read_record, record_files_in, record_id, superseded_by
from jig.cites.cites import cites_of, cites_raw
from jig.reviews.checkouts import SCRATCH_PREFIXES, checkout_problem
from jig.hooks.text import project_prose, scope_ids
from jig.survey.survey import COORDINATION, instruction_files, origin_line, origins


def check_levels_review(root: Path) -> list[tuple[str, str]]:
    """A check.sh with one level runs everything on every stop, the complete suite included:
    the repo's to split, since only it knows which of its tests are quick."""
    path = f"{DIR}/process/scripts/check.sh"
    f = root / path
    if not f.is_file() or "--full" in read_text(f, errors="replace"):
        return []
    agents = root / "AGENTS.md"
    test = re.search(r"(?m)^\s*-\s*test:\s*`([^`]+)`", read_text(agents, errors="replace")) \
        if agents.is_file() else None
    # The repo's own test command is a candidate, not the answer: only the repo knows which
    # of its tests are quick, and some run their whole suite on every stop on purpose.
    named = (f"; AGENTS.md's test command, `{test.group(1)}`, is the candidate for the --full part"
             if test and "TODO" not in test.group(1) else "")
    return [(path, "never reads --full: split it into a quick part (lint, type-check, unit "
             "tests: what runs on every stop) and a complete part run only with --full (the "
             "full suite, slow or end-to-end tests: what the gate's check step runs)" + named)]


def tracked_items(root: Path) -> list[str]:
    return [f for f in git("-c", "core.quotePath=false", "ls-files", "--", STAGING, SPECS, cwd=str(root)).splitlines()
            if is_item(f)]


def unconverted_item(root: Path, f: str, tracked: bool) -> bool:
    """Whether the item at F still reads as before ULIDs: a tracked one without one, an untracked
    one with an id of an older form (one a chat wrote has none, given when it is held), a
    `staged:` or `status:` header, or a spec's `Scope:` line."""
    text = read_text(root / f, errors="replace")
    head, body, _ = item_header(text)
    i = head.get("id") or ""
    return (tracked or bool(i)) and not re.fullmatch(ULID, i) or any(k in head for k in RETIRED_ITEM_KEYS) \
        or is_spec(f) and bool(re.search(r"^Scope:", body_top(body), re.M))


def held_closed_specs(root: Path) -> list[str]:
    """Each `spec:<name>` the roadmap holds whose spec has closed, its file gone."""
    raw = read_raw((root / ROADMAP)) if (root / ROADMAP).is_file() else ""
    return sorted({n for k, n in OLD_ENTRY_IN_JSON.findall(raw) if k == "spec" and not (root / f"{SPECS}{n}.md").is_file()})


def items_by_hand(root: Path, para: bool = False) -> list[tuple[str, str]]:
    """`jig update`'s dry run, under Repo files to review: each item still in the forms before ids,
    each roadmap entry or `after` naming a file, and each note completing a spec the roadmap holds
    that carries no `Id:`, with its hand step. The update converts none of them: the migration is
    by hand, by the release notes' steps, and this list is its check. In a pararepo, whose staged
    docs the metarepo's roadmap holds, the hook here refuses a tracked doc it doesn't hold, so the
    metarepo's trunk takes the new id first."""
    out: list[tuple[str, str]] = []
    tracked = set(tracked_items(root))
    for d in (STAGING, SPECS.rstrip("/")):
        for p in sorted((root / d).glob("*.md")) if (root / d).is_dir() else []:
            f = p.relative_to(root).as_posix()
            if not is_item(f) or not unconverted_item(root, f, f in tracked):
                continue
            text = read_text(p, errors="replace")
            head, body, _ = item_header(text)
            i = head.get("id") or ""
            if not re.fullmatch(ULID, i) and (f in tracked or i):
                # Ended items keep their old ids, which history names; a live one is given a ULID.
                cites = [c for c in git("grep", "-lF", "-e", i, "--", ".", cwd=str(root)).splitlines()
                         if c != f] if i else []
                out.append((f, (f"id {i}" if i else "no id") + ": delete its `id:` line, run "
                               f"`jig item id {f}`, and put the new id in place of the old"
                               + (f" in {', '.join(cites)}" if cites else "") + ", all in one trunk commit"
                               + (" after the metarepo's trunk commit putting it in the old one's place in its "
                                  "roadmap" if para and i else "")))
            for k in RETIRED_ITEM_KEYS:
                if k in head:
                    out.append((f, f"its header says `{k}:`: an item's folder is its state; delete the line"))
            if is_spec(f) and (sc := spec_scopes(body_top(body))):
                out.append((f, f"a `Scope:` line ({', '.join(sc)}): delete it; the scope holds the spec's "
                               f"id (`jig roadmap hold <scope> {f}` once it has its ULID)"))
    # A closed spec is one item however many notes name it: one id for all of them, the one a
    # note already carries, else one new.
    notes = [p for p in sorted((root / HANDOFFS).glob("*.md"))] if (root / HANDOFFS).is_dir() else []
    naming: dict[str, list[tuple[str, str]]] = {}
    for n in held_closed_specs(root):
        for note in notes:
            text = read_text(note, errors="replace")
            m = re.search(r"^Spec: (\S+)", text, re.M)
            if m and Path(note_spec(m.group(1))).name == f"{n}.md":
                naming.setdefault(n, []).append((note.relative_to(root).as_posix(), text))
    ids = {n: next((m.group(1) for _, t in ns if (m := re.search(r"^Id: (\S+)", t, re.M))), "") or new_item_id()
           for n, ns in naming.items()}
    raw = read_raw((root / ROADMAP)) if (root / ROADMAP).is_file() else ""
    for k, n in dict.fromkeys(OLD_ENTRY_IN_JSON.findall(raw)):
        f = f"{STAGING}/{n}" if k == "staged" else f"{SPECS}{n}.md"
        out.append((ROADMAP, f"`{k}:{n}` names a file: write its item's id in its place, entry and "
                             "`after` alike (`jig roadmap draft`, then `jig roadmap edit`)"
                    + ("" if (root / f).is_file() else
                       f"; {f} has closed, so its id is {ids[n]}, the one its notes' `Id:` lines carry"
                       if k == "spec" and n in ids else
                       f"; {f} has closed, so its id is the one its note's `Id:` line carries")))
    data = roadmap_records(raw) or {}
    scopes = [s for p in data.get("phases") or [] if isinstance(p, dict)
              for s in p.get("scopes") or [] if isinstance(s, dict)]
    # The hook refuses a roadmap commit that leaves one of these, and a config commit while a scope says
    # `holds`: with keys to remove from the config too, one commit takes them all.
    when = ("in one trunk commit with the config's keys, after the update's" if GONE_BOARD_KEYS.keys() & config_here(root).keys()
            else "in one trunk commit after the update's") + ", and in a family's head once each pararepo has committed its update"
    for k, how in (("holds", "rename it to `entries` in each"), ("touches", "delete it from each"),
                   ("labels", "delete it from each")):
        if n := sum(k in s for s in scopes):
            out.append((ROADMAP, f"`{k}` on {n} scope{'s' if n > 1 else ''}: {how}, {when}"))
    if "ended" in data:
        out.append((ROADMAP, f"`ended`: delete the list, {when}; an item's end is read from its own repo"))
    for n, ns in naming.items():
        for note, text in ns:
            if not re.search(r"^Id: ", text, re.M):
                how = "names" if re.search(r"^Partial: yes", text, re.M) else "completes"
                out.append((note, f"{how} spec `{n}`, which {ROADMAP} holds: add `Id: {ids[n]}` under "
                                  "its `Spec:` line, and hold that id"))
    return out


def family_by_hand(root: Path, trunk: str) -> list[tuple[str, str]]:
    """`jig update`'s list of what an older jig kept to tie one repo to another, each with its hand
    step: a folder of claims, a copy of another repo's docs, a branch opened to change its text, a
    citation the cites list doesn't hold. The config's keys are listed with its other gone ones."""
    out: list[tuple[str, str]] = []
    claims = root / f"{DIR}/project/buffer"
    if claims.is_dir():
        held = sorted(p.name for p in claims.glob("*.md") if p.name != "README.md")
        out.append((claims.relative_to(root).as_posix() + "/", "for each claim here still open"
                    + (f" ({', '.join(held)})" if held else "") + ", stage a request to the repo it asks, or settle it as "
                    f"nothing ({RULES_DIR}/rules-staging.md); then delete the folder"))
    copy = root / DIR / "process" / "meta-cache"
    if copy.is_dir():
        out.append((copy.relative_to(root).as_posix() + "/", "delete the folder, and its line in .gitignore if it has "
                    "one: another repo's docs are read in its own checkout"))
    for b in git("for-each-ref", "--format=%(refname:short)", "refs/heads/propose/", cwd=str(root)).splitlines():
        out.append((f"branch {b}", f"another repo's change to this one's text: merge it in a job "
                    f"(`jig open <job> --branch {shell_word(b)}`), or delete it (`git branch -D {shell_word(b)}`)"))
    if left := leftover_roadmap(root, trunk):
        out.append((ROADMAP, left))
    agents = root / "AGENTS.md"
    if agents.is_file() and "<!-- jig:meta" in read_text(agents, errors="replace"):
        out.append(("AGENTS.md", "delete the block between the `<!-- jig:meta` lines, those lines too: jig writes none now"))
    rec = family_record(root, config_at(trunk))
    tops = {f.partition("/")[0].casefold() for f in git("ls-files", cwd=str(root)).splitlines() if "/" in f}
    names = {n for n in ({rec.head, *rec.members, *rec.repos} - {"", rec.me})}
    if not names:
        return out
    listed = {c["cite"].partition("#")[0].casefold() for c in cites_of(cites_raw(root))}
    # A repo named like a folder here (`docs`) is meant only by `docs:<path>`.
    cite = re.compile(r"(?<![\w./:-])(?:" + "|".join(
        re.escape(n) + ("[:]" if n.casefold() in tops else "[/:]") for n in sorted(names, key=len, reverse=True))
        + r")(?:[\w.-]+/)*[\w.-]*\.\w+", re.I)
    for f in git("ls-files", "--", "docs/*.md", f"{SPECS}*.md", cwd=str(root)).splitlines():
        text = read_text(root / f, errors="replace") if (root / f).is_file() else ""
        found = dict.fromkeys(c for m in cite.finditer(text)
                              if (c := m.group(0).replace(":", "/", 1)).casefold() not in listed)
        if found:
            out.append((f, f"cites {', '.join(found)}, which {CITES} has no row for: add one and stamp it "
                           f"({RULES_DIR}/rules-docs.md, Cites), or take the citation out"))
        if is_spec(f) and (m := re.search(r"(?m)^- meta: .*$", text)):
            out.append((f, f"`{m.group(0)}`: delete the line; what it asks of the other repo is staged there"))
    return out


# The forms before items had ids, read only by the update's steps and its hand list: a spec's `Scope:` line
# (and a closed spec's, kept on its note), and the `staged:<file>` and `spec:<name>` entries.
def spec_scopes(text: str) -> list[str]:
    """The scopes a spec's `Scope:` line takes, in its order."""
    m = re.search(r"^Scope:[ \t]*(.*)$", text, re.M)
    return [s.strip().strip("`") for s in m.group(1).split(",") if s.strip()] if m else []


def glossary_out_of_form(root: Path) -> list[str]:
    """The problems ROOT's glossary has in the one form: reported, never re-formed, since its
    rebuild is the owner's. Not judged while the config holds a removed family key: which form is the
    repo's, a metarepo's or not, is settled by the commit that takes the key out."""
    if not (root / GLOSSARY).is_file() or unmoved_family(config_here(root)):
        return []
    return [p for _, p in glossary_problems(read_raw(root / GLOSSARY), is_meta(root))]


def superseded_kept(root: Path) -> list[tuple[str, str]]:
    """Each record still on disk whose status says it is superseded: from when superseded records
    stayed, and now deleted, as M2 accepts once its status names its successor, a successor
    already deleted included."""
    recs = {p: read_record(p, t) for p, t in record_files_in(root).items() if is_record(p)}
    return [(p, f"{record_id(p)} is superseded by {by}: remove it; git keeps it")
            for p, r in recs.items() if (by := superseded_by(r))]


# The words that run one of jig's steps: a node or role skill, a command that records a step,
# a tier or effort number. A line is matched on these, never on words like gate or merge,
# which a product uses for its own things.
STEP_SKILL = re.compile(r"/jig:(hubnode|subnode|drafter|investigator|worker|reviewer|checker)(?![\w-])")
STEP_COMMAND = re.compile(r"\bjig(?:\.py)?\s+(reviewed|handoff|gate|checked|mark|merge|release)\b")
# A setting as jig writes it: the pair, or a lower-case tier or effort number on a line that
# names a role, step or node. The bare phrase, "Tier 1 suppliers" or "effort: 3 days", is a
# product's; a line that also says work or check is still listed, and a listing edits nothing.
# Anchored at the line's start, so the lookahead runs once per line, not once per character.
STEP_SETTING = re.compile(r"\btier \d+, effort \d+\b|(?m:^)(?=.*\b(?:tier|effort):? \d)"
                          r".*\b(?i:drafter|investigator|worker|reviewer|checker"
                          r"|hubnode|subnode)s?\b")
COMMAND_STEP = {"reviewed": "review-work", "handoff": "handoff", "gate": "gate", "checked": "check",
                "mark": "gate", "merge": "merge", "release": "release"}
ROLES_SAID = f"`roles` in {CONFIG} ({RULES_DIR}/rules-workflow.md § Workflow)"


def owner_said(owner: str) -> str:
    if owner == "reviewer":
        return "/jig:reviewer (a fresh context, once per handoff)"
    return f"/jig:{owner}" if owner else ""


def step_hits(text: str) -> str:
    """What owns each step TEXT runs, as `<owner> (<what named it>)` joined, or ""."""
    owners: dict[str, list[str]] = {}
    for m in STEP_SKILL.finditer(text):
        owners.setdefault(owner_said(m.group(1)), []).append(m.group(0))
    for m in STEP_COMMAND.finditer(text):
        owners.setdefault(owner_said(step_owner(COMMAND_STEP[m.group(1)])), []).append(f"jig {m.group(1)}")
    if STEP_SETTING.search(text):
        owners.setdefault(ROLES_SAID, []).append("a tier or effort")
    return "; ".join(f"{o} ({', '.join(dict.fromkeys(w))})" for o, w in owners.items())


def procedure_lines(root: Path, files: list[str], template: Path | None) -> list[tuple[str, str]]:
    """Lines of the always-loaded instruction files that run a step in the repo's own words,
    each with what owns that step now. Listed, never edited: such a line often carries a rule
    of the repo's beside the step. jig's own lines are the template's."""
    tpl = {squeeze(l) for l in read_text(template).splitlines()} if template and template.exists() else set()
    out = []
    for f in instruction_files(root, files):
        try:
            lines = read_text(root / f, errors="replace").splitlines()
        except OSError:
            continue
        for i in range(len(lines)):
            text = lines[i]
            if squeeze(text) in tpl:
                continue
            hits = step_hits(text)
            if hits:
                out.append((f"{f}:{i + 1}", f"runs a step in the repo's own words; what owns it "
                            f"now: {hits}. Kept as it is: the owner rewords or removes it"))
    return out


# The names a skill takes when it does one of jig's steps: a node's, a role's, a step's or a
# workflow's.
def step_names() -> dict[str, str]:
    names = {"hubnode": "/jig:hubnode", "subnode": "/jig:subnode"}
    for flow in FLOWS:
        names[flow.lower()] = f"the {flow} workflow (`jig flows`)"
        for _, part in flow_steps(flow):
            for step in re.split(r" \+ | \| ", part):
                if step_owner(step):
                    names[step] = owner_said(step_owner(step))
    for role, r in ROLES.items():
        for step in r["steps"]:
            names[step] = owner_said(role)
        names[role] = owner_said(role)
    for step in HUBNODE_STEPS:
        names[step] = "/jig:hubnode"
    return names


SKILL_DIRS = (*next(p for name, _, p in COORDINATION if name == "skills directory"),
              ".claude/commands", ".claude/agents")


def overlapping_skills(root: Path, files: list[str]) -> list[tuple[str, str]]:
    """The repo's skills, commands and agents that do one of jig's steps, by their name or by
    what their text runs, each with the standard skill that owns that step. Only the folders at
    the repo's root: a skill another product ships (a plugin's own skills/) is that product's.
    Never edited or deleted: a custom skill is the repo's, and the owner decides."""
    names = step_names()
    items: dict[str, list[str]] = {}
    for f in files:
        d = next((d for d in SKILL_DIRS if f.startswith(d + "/")), None)
        if d is None or not f.endswith(".md"):
            continue
        rest = f[len(d) + 1:]
        key = f"{d}/{rest.split('/')[0]}" + ("/" if "/" in rest else "")
        if key.rstrip("/").endswith("_skill-template"):
            continue
        items.setdefault(key, []).append(f)
    out = []
    for key, members in sorted(items.items()):
        text = "\n".join(read_text(root / m, errors="replace") for m in members if (root / m).is_file())
        name = re.search(r"(?m)^name:\s*([\w-]+)", text)
        own = {(name.group(1) if name else ""), Path(key.rstrip("/")).stem}
        by_name = [names[n] for n in own if n in names]
        hits = step_hits(text)
        if not (by_name or hits):
            continue
        what = "; ".join(x for x in [f"{', '.join(dict.fromkeys(by_name))} (its name)" if by_name else "",
                                     hits] if x)
        out.append((key, f"a skill of the repo's that does a step of jig's; what owns it now: "
                    f"{what}. Never edited or deleted by jig: the owner keeps, changes or retires it"))
    return out


def agents_lines(root: Path, template: Path | None) -> list[tuple[str, str]]:
    """The lines of AGENTS.md that jig's template still needs there, each proposed by itself.
    The rest of the file is the repo's to word: jig keeps no copy of its own to diff it with."""
    mine = root / "AGENTS.md"
    # In the repo that ships the template, it is the product, not a default for that repo.
    if (not (template and template.exists() and mine.exists())
            or root.resolve() in template.resolve().parents):
        return []
    tpl = read_text(template).splitlines()
    text = read_text(mine, errors="replace")
    lines = text.splitlines()
    rulebook = next((l for l in tpl if l.startswith("- Rulebook ")), "")
    # A citation of one ruleset, `.jig/process/rules/rules-docs.md` (Documentation), doesn't load the
    # rulebook; the folder itself, `.jig/process/rules/` (the rulebook), does.
    out = []
    if rulebook and not re.search(r"\.jig/process/rules(?!/[\w-]+\.md)", text):
        out.append(("AGENTS.md", f"names no `{RULES_DIR}/`: add under ## Workflow `{rulebook}`"))
    in_commands = False
    for line in tpl:
        if line.startswith("## "):
            in_commands = line.strip() == "## Commands"
            continue
        for script in re.findall(r"\.jig/process/scripts/[\w.-]+", line) if in_commands else []:
            if (root / script).exists() and script not in text:
                out.append(("AGENTS.md", f"names no `{script}`: add under ## Commands `{line.strip()}`"))
    return out


def reforms(was: list[str], files: list[str], touched: list[str]) -> list[tuple[str, str]]:
    """The moves that put each page whose folder TOUCHED fills or empties back in its form, on
    the tree FILES from the tree WAS: a folder page left alone goes flat, a flat page given
    company goes in. A move or a fold that leaves them is refused by the hook, so its lines
    carry them. A page whose company the moves don't change is no part of them: its form is
    its own finding, with its own answer."""
    have, before, out = set(files), set(was), []

    def company(p: str, tree: set[str]) -> bool:
        return any(f.startswith(f"{page_folder(p)}/") and f != p for f in tree)
    for p in sorted(form_candidates(touched) & have & before):
        d = page_folder(p)
        if company(p, have) == company(p, before):
            continue
        company_now = company(p, have)
        if folder_page(p) and not company_now and flat_spot(f"{d}.md", have) \
                and f"{d}.md" not in have:
            out.append((p, f"{d}.md"))
        elif not folder_page(p) and flat_spot(p, have) and company_now and f"{d}/{Path(p).stem}.md" not in have:
            out.append((p, f"{d}/{Path(p).stem}.md"))
    return out


def stale_references(root: Path, moves: dict[str, str], emptied: list[str],
                     after: list[str]) -> dict[str, list[tuple[int, str]]]:
    """Lines in the repo's own files that still name a page MOVES takes away or a folder it
    EMPTIES, keyed by where each file is after the moves. Matched at a path boundary:
    example.com/specs/ is not one. A glob (or a `<placeholder>` path) is stale when a file that
    moved matches it; a file or a bare folder when it no longer exists after the moves."""
    olds = sorted({*moves, *emptied}, key=len, reverse=True)
    if not olds:
        return {}
    # `]` and `#` end a path, so a Markdown link's text and anchor are not part of it. A
    # path may start `/` (a .gitignore anchor) or `../` after a folder, as in
    # `$(dirname "$0")/../specs/x.md`; after `example.com/` it is a URL, not a path.
    pat = re.compile(r"(?:(?<![\w/.-])(?:\./|/)?|(?<![\w.-])(?:\.\./)+)((?:"
                     + "|".join(re.escape(o) for o in olds) + r")[^\s'\"`()|,;:\]#]*)")
    there = set(after)

    def stale(ref: str) -> bool:
        ref = re.sub(r"<[^<>/]*>", "*", ref).split(">")[0].split("<")[0].rstrip(".")
        if re.search(r"[*?]", ref):
            return any(matches(o, [ref]) for o in moves)
        if ref in there:
            return False
        inside = ref if ref.endswith("/") else ref + "/"
        return not any(f.startswith(inside) for f in there)
    back = {n: o for o, n in moves.items()}
    skip = {CONFIG, SYSTEMS, JOBS, *TOOL_FILES}
    out: dict[str, list[tuple[int, str]]] = {}
    for f in after:
        # Handoff notes anywhere, jig's or another tool's, record what was true then.
        if f in skip or "/handoffs/" in f"/{f}":
            continue
        try:
            text = read_text(root / back.get(f, f))
        except (OSError, UnicodeDecodeError):
            continue
        hits = [(i, line.strip()) for i, line in enumerate(text.splitlines(), 1)
                if any(stale(m) for m in pat.findall(line))]
        if hits:
            out[f] = hits
    return out


def move_lines(root: Path, board: dict, after: list[str], folder: str, group: list[dict], rec: dict) -> list[str]:
    """Every line moving GROUP out of FOLDER touches, for one commit, judged on AFTER."""
    moves = {h["path"]: h["to"] for h in group}
    folded = {h["path"] for h in group if h["fold"]}
    left = [moves.get(f, f) for f in after if f not in folded]
    emptied = [] if any(f.startswith(folder) for f in left) else [folder]
    lines = [(f"fold {h['path']} into {h['to']}" if h["fold"] else f"git mv {shell_word(h['path'])} {shell_word(h['to'])}")
             + state_tag(h, rec) for h in group]
    lines += [f"git mv {shell_word(p)} {shell_word(to)}" for p, to in reforms(after, left, [x for h in group for x in (h["path"], h["to"])])]
    lines += [f"{SYSTEMS} page: {o}" for o in moves if o in (board.get("docmap") or {})]
    stale = stale_references(root, moves, emptied, left)
    lines += [f"{f}:{i}: {line}" for f, hits in stale.items() if f != CONFIG for i, line in hits]
    return lines


def home_findings(root: Path, after: list[str], board: dict, reviewed: list[str]) -> list[tuple[str, str]]:
    """Survey's home findings for the repo's files AFTER, each with the edit proposed. Pages
    are proposed by folder, with everything a move would touch named. REVIEWED are files
    another row already proposes for."""
    def read(f: str) -> str:
        p = root / f
        return read_text(p, errors="replace") if p.is_file() else ""
    docmap = named_pages(board)
    homeless = doc_homes(root, after, board.get("not_docs") or [], read,
                         board.get("deep_subsystems"), docmap)
    homes = [h for h in homeless if h["path"] not in reviewed]
    rec = findings_record(board)
    out = [(h["path"], home_fix(h) + state_tag(h, rec)) for h in homes if h["kind"] in ("rules", "copy", "reserved")]
    # A metarepo page with no genre in its path has no move to propose: the remap places it.
    pages = [h for h in homes if h["kind"] == "page" and h["to"]]
    out += [(h["path"], f"a metarepo page in no genre folder ({RULES_DIR}/rules-docs.md, Genre folders)"
             ": /jig:adopt places it under docs/<genre>/")
            for h in homes if h["kind"] == "genre" or (h["kind"] == "page" and not h["to"])]
    found = sorted({f.split("/")[1] for f in after if f.startswith("docs/") and f.count("/") > 1})
    if GENRES == () and found:
        out.append((SYSTEMS, f"declare its genres, the folders under docs/ it has: "
                    f'"genres": {json.dumps(found)}'))
    deep = board.get("deep_subsystems") if isinstance(board.get("deep_subsystems"), dict) else {}

    def commit_lines(folder: str, group: list[dict]) -> list[str]:
        return move_lines(root, board, after, folder, group, rec)

    # A root file has no folder to empty: its group is the root's pages, under their own names.
    for folder in dict.fromkeys((os.path.dirname(h["path"]) + "/").lstrip("/") for h in pages):
        group = [h for h in pages if h["path"].startswith(folder) and "/" not in h["path"][len(folder):]]
        lines = commit_lines(folder, group)
        out.append((folder or ", ".join(h["path"] for h in group), f"{len(group)} page{'s' if len(group) > 1 else ''} outside the docs "
                    f"tree ({RULES_DIR}/rules-docs.md, Documentation). Ask whether each is a subsystem to "
                    "nest; then, in one commit:" + "".join(f"\n      {l}" for l in lines)))
    levels = page_levels(root, after, board, read)
    by_page = {e["path"]: e for e in levels}
    for h in (h for h in homes if h["kind"] == "deep"):
        lv = by_page.get(h["path"])
        fix = f"below a subsystem ({RULES_DIR}/rules-docs.md, Documentation): {deep_fix(h, deep, lv)}"
        # An unmapped page names its files first, and a shared one's answer is another page:
        # neither is the fold into the subsystem's page, so none is drafted.
        if lv and lv["level"] in ("unmapped", "shared"):
            out.append((h["path"], fix))
            continue
        lines = commit_lines(os.path.dirname(h["path"]) + "/", [h])
        out.append((h["path"], f"{fix}. To fold it, in one commit:" + "".join(f"\n      {l}" for l in lines)))
    homeless_at = {h["path"] for h in homeless}
    for e in level_findings(levels, homeless_at, {m["path"] for m in misfiled_seams(after, board)}):
        if e["path"] in reviewed:
            continue
        tag = state_tag(e, rec)
        if e["level"] == "section" and e["into"]:
            lines = commit_lines(os.path.dirname(e["path"]) + "/", [{"path": e["path"], "to": e["into"], "fold": True}])
            out.append((e["path"], f"covers no file ({RULES_DIR}/rules-docs.md, Documentation: a subsystem has files of "
                        f"its own): a section of {e['into']}{tag}. On the owner's yes, fold it in, in one commit:"
                        + "".join(f"\n      {l}" for l in lines)))
        else:
            # An unmapped page's files are unknown, and a shared page's answer is another page: no fold is drafted.
            out.append((e["path"], f"{level_line(e)} ({RULES_DIR}/rules-docs.md, Documentation: a subsystem has files "
                        f"of its own){tag}"))
    sections = frozenset(e["path"] for e in levels if e["level"] == "section")
    for e in page_shapes(root, after, board.get("not_docs") or [], docmap, homeless_at, read, sections):
        if e["path"] in reviewed:
            continue
        # docmap and boards name a page in either form, so the move needs no config edit.
        lines = [l for l in commit_lines(os.path.dirname(e["path"]) + "/", [e])
                 if not l.startswith(f"{SYSTEMS} page:")]
        out.append((e["path"], f"{shape_fix(e)} ({RULES_DIR}/rules-docs.md, Documentation). "
                    "On the owner's yes, in one commit:" + "".join(f"\n      {l}" for l in lines)))
    # A page at home but off the contract is fixed where it sits; adopt only converts.
    flats = {f for f in after if flat_page(f, set(after), docmap, read) and f not in guide_paths(root)}
    deep_at = {h["path"] for h in homeless if h["kind"] == "deep"}
    for f in after:
        # A deep page is still a page: survey reads it against the contract, so update asks too.
        if ((folder_page(f) or f in flats) and (f not in homeless_at or f in deep_at) and f not in reviewed
                and not matches(f, board.get("not_docs") or [])):
            probs = page_problems(read(f))
            if probs:
                out.append((f, f"off the page contract ({RULES_DIR}/rules-docs.md, Documentation): "
                            + "; ".join(probs) + ". On the owner's yes, edit it where it sits"
                            + state_tag({"kind": "contract", "path": f, "problems": probs}, rec)))
    origin = origins(root, [h["path"] for h in homes if h["kind"] == "stray"], after)
    out += [(h["path"], f"no home: it goes to {h['to']}, {stray_fix(h['to'])}\n      {origin_line(origin[h['path']])}")
            for h in homes if h["kind"] == "stray" and h["to"] and h["to"] != GLOSSARY]
    out += [(f, fix) for f, fix in homes_findings(root, after, board, read)
            if f not in reviewed]
    strays = [h["path"] for h in homes if h["kind"] == "stray" and not (h["to"] and h["to"] != GLOSSARY)]
    if strays:
        out.append((f"{len(strays)} document{'s have' if len(strays) > 1 else ' has'} no home", "`/jig:survey`"
                    + "".join(f"\n      {f}: {origin_line(origin[f])}" for f in strays)))
    return out


def stray_worktree(path: Path, shown: str, trunk: str) -> str:
    """What the worktree at PATH, no open job's, is, and what is proposed for it: its branch or
    detached commit, whether that is on TRUNK, the commits trunk lacks, the uncommitted and
    untracked files and the ignored ones. Remove is proposed only when every one of those reads
    succeeded and found nothing trunk lacks: a read that fails never counts as none. One git
    can't read at all (outside the repo, whose folder then moved) gets repair alone; one with
    work, or with a read that failed, is kept, naming what it holds and what couldn't be read.
    The owner says yes to it: update runs none of it."""
    def read(*args: str) -> tuple[bool, str]:
        p = subprocess.run(["git", "-c", "core.quotePath=false", *args], cwd=str(path), capture_output=True,
                           text=True, encoding="utf-8", errors="replace", env=cwd_env(str(path)))
        return p.returncode == 0, p.stdout

    ok, top = read("rev-parse", "--show-toplevel")
    if not ok or Path(top.strip()).resolve() != path.resolve():
        return (f"worktree {shown}: git can't read it, as when the repo folder moved: "
                f"`git worktree repair {shell_word(shown)}`, then update again, which says whose it is and what it holds")
    unread: list[str] = []
    ok, head = read("rev-parse", "--short", "HEAD")
    head = head.strip() if ok else ""
    if not head:
        unread.append("its HEAD")
    p = subprocess.run(["git", "symbolic-ref", "-q", "--short", "HEAD"], cwd=str(path), capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=cwd_env(str(path)))
    branch = p.stdout.strip() if p.returncode == 0 else ""
    if p.returncode not in (0, 1):            # 1 is detached; anything else is a failed read
        unread.append("its branch")
    on = None
    if head:
        rc = subprocess.run(["git", "merge-base", "--is-ancestor", "HEAD", trunk], cwd=str(path),
                            capture_output=True, env=cwd_env(str(path))).returncode
        on = True if rc == 0 else False if rc == 1 else None
    ahead: list[str] = []
    if on is None:
        unread.append(f"whether it is on {trunk}")
    elif not on:
        ok, log = read("log", "--format=%h %s", f"{trunk}..HEAD")
        ahead = log.splitlines() if ok else []
        if not ok:
            unread.append(f"the commits {trunk} doesn't have")
    ok, status = read("status", "--porcelain", "--untracked-files=all")
    left = [l[3:] for l in status.splitlines() if l.strip()] if ok else []
    if not ok:
        unread.append("its uncommitted and untracked files")
    # `git worktree remove` deletes ignored files too (a .env, a build), so they are work to keep.
    ok, ign = read("ls-files", "--others", "--ignored", "--exclude-standard", "--directory")
    ignored = ign.splitlines() if ok else []
    if not ok:
        unread.append("its ignored files")

    def some(items: list[str], sep: str = ", ") -> str:
        return sep.join(items[:3]) + (" …" if len(items) > 3 else "")
    what = (f"branch {branch} at {head or '?'}" if branch else f"detached at {head or '?'}")
    what += ("" if on is None else f", on {trunk}" if on else f", not on {trunk}: {len(ahead)} commit(s) {trunk} doesn't have")
    if "its uncommitted and untracked files" not in unread:
        what += f"; uncommitted: {len(left)} file(s), {some(left)}" if left else "; uncommitted: none"
    if "its ignored files" not in unread:
        what += f"; ignored: {len(ignored)} file(s) or folder(s), {some(ignored)}" if ignored else "; ignored: none"
    if unread:
        what += f"; couldn't read {', '.join(unread)}"
    work = ([f"{len(ahead)} commit(s) not on {trunk} ({some(ahead, '; ')})"] if ahead else []) \
        + ([f"{len(left)} uncommitted file(s)"] if left else []) \
        + ([f"{len(ignored)} ignored file(s) or folder(s)"] if ignored else [])
    if unread:
        return (f"worktree {shown}: no open job's; {what}. Keep it: what git couldn't read may be work {trunk} "
                f"doesn't have{', and it holds ' + ' and '.join(work) if work else ''}. Look at it, then "
                f"`git worktree remove {shell_word(shown)}` once nothing in it is needed")
    if work:
        return (f"worktree {shown}: no open job's; {what}. Keep it: it holds work {trunk} doesn't, "
                f"{' and '.join(work)}. Merge or copy that work, then `git worktree remove {shell_word(shown)}`")
    return f"worktree {shown}: no open job's; {what}. Propose: `git worktree remove {shell_word(shown)}`"


def worktree_refusals(root: Path, trunk: str = "main",
                      jobs: frozenset[str] = frozenset()) -> tuple[list[str], list[Path]]:
    """One line per worktree git records that is no open job's, each with the command for its
    case, and jig's scratch checkouts update may remove itself. A worktree with an open job's branch (JOBS) checked out is that job's, and
    meets the new jig at its next commit: it is no refusal. A repo folder renamed under its
    worktrees leaves records whose paths are gone and checkouts that moved with it: `remove` on
    such a record drops it and strands the checkout, so it gets `repair` alone. update runs none
    of the refusals' commands: removal needs the owner's yes, so each line says what the
    worktree holds. A gate's, review's, check's or publish's checkout is jig's scratch, removed
    by the one check (checkout_problem) when nothing in it is anyone's."""
    def shown(p: Path) -> str:
        try:
            return p.relative_to(root).as_posix()
        except ValueError:
            return p.as_posix()

    records: dict[str, Path] = {}
    store = git_common() / "worktrees"
    unreadable: list[str] = []
    for rec in sorted(store.iterdir()) if store.is_dir() else []:
        try:
            records[rec.name] = Path(read_text(rec / "gitdir").strip()).parent
        except OSError:
            # Where its checkout is can't be read, so it is never taken as gone: no prune.
            unreadable.append(rec.name)
    # A checkout's .git file names its record: `gitdir: <common>/worktrees/<id>`. A branch
    # with `/` puts its checkout a level deeper (`feat/x`), so the search goes down until it
    # finds a checkout; reporting `feat` itself would lead someone to delete the checkout.
    folders: dict[Path, str | None] = {}

    def scan(d: Path) -> bool:
        if (d / ".git").exists():
            try:
                line = read_text(d / ".git").strip()
                folders[d] = Path(line[len("gitdir:"):].strip()).name if line.startswith("gitdir:") else None
            except OSError:
                folders[d] = None
            return True
        try:
            subs = [s for s in sorted(d.iterdir()) if s.is_dir() and not s.is_symlink()]
        except OSError:
            return False                  # unreadable: reported as no checkout, to look at
        found = {s: scan(s) for s in subs}
        if not any(found.values()):
            return False
        # Beside a checkout, a folder with none in it is reported by its own name.
        folders.update({s: None for s, f in found.items() if not f})
        return True

    base = git_common() / "jig" / "worktrees"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        if d.is_dir() and not scan(d):
            folders[d] = None
    def moved_within(path: Path, rid: str) -> list[Path]:
        """A gone record's checkout elsewhere in the working tree (`./wt/x`), moved with the repo
        folder: the same path below some old root, found at that path below this one."""
        for a in path.parents:
            here = root / path.relative_to(a)
            if here != root and (here / ".git").is_file():
                line = read_text(here / ".git", errors="replace").strip()
                if line.startswith("gitdir:") and Path(line[len("gitdir:"):].strip()).name == rid:
                    return [here]
        return []

    out = [f"worktree record {shown(store / r)}: its gitdir file can't be read, so where its checkout is "
           "isn't known: look at the record before any `git worktree prune`" for r in unreadable]
    scratch: list[Path] = []
    gates = (git_common() / "jig" / "worktrees").resolve()
    for rid, path in records.items():
        if path.exists():
            # jig's own checkouts are detached; a job's worktree has its branch checked out.
            try:
                detached = not read_text(store / rid / "HEAD").startswith("ref:")
            except OSError:
                detached = False
            if path.resolve().parent == gates and path.name.startswith(SCRATCH_PREFIXES) and detached:
                problem = checkout_problem(path, shown(path))
                if problem:
                    out.append(f"scratch {problem}")
                else:
                    scratch.append(path)
                continue
            if git("symbolic-ref", "-q", "--short", "HEAD", cwd=str(path)) in jobs:
                continue
            out.append(stray_worktree(path, shown(path), trunk))
            continue
        moved = [d for d, i in folders.items() if i == rid] or moved_within(path, rid)
        if moved:
            # Repair alone: it may be an open job's, and what it holds is read only once git
            # finds it again, so the next update says whose it is and what to do with it.
            out.append(f"worktree {shown(moved[0])} moved with the repo (git's record has {path}): "
                       f"`git worktree repair {shell_word(shown(moved[0]))}`, then update again, "
                       "which says whose it is and what it holds")
        else:
            out.append(f"worktree {path} is gone, but git still records it: `git worktree prune`")
    return out, scratch


# Plan and register files a repo kept before jig, by name, and where what each holds goes.
PLAN_FILES = {
    **{n: f"the project's plan: its items go to {ROADMAP}, work with no phase under ## {NO_PHASE}, "
          "parked work naming the pages it touches; remove the file once it is empty"
       for n in ("TODO.md", "BACKLOG.md", "STATUS.md", "PLAN.md", "ROADMAP.md")},
    "FEATURES.md": "the product: each feature goes to its system's page under docs/, and each "
                   f"row's who and why to a decision record in {DECISIONS}/; remove the file once it is empty",
    **{n: f"rules for agents: sort each line by the test in {RULES_DIR}/rules-docs.md (Homes): a rule every "
          f"task needs to AGENTS.md (40 lines at most), the rest of how the repo is worked to "
          f"{DIR}/process/process.md or a skill; remove the file once it is empty"
       for n in ("RULES.md", "CONVENTIONS.md", "CONTRIBUTING.md")},
}


def plan_files(root: Path, files: list[str]) -> list[tuple[str, str]]:
    """The repo's plan and register files, each with where its content goes."""
    try:
        board = Board.load(root).data
    except SystemExit:
        board = {}
    skip = named_pages(board)
    not_docs = board.get("not_docs") or []
    out = []
    for f in files:
        name = Path(f).name.upper()
        what = next((v for k, v in PLAN_FILES.items() if k.upper() == name), None)
        if (what is None or f in skip or matches(f, not_docs)
                or f.startswith((f"{DIR}/", ".claude/"))):
            continue
        out.append((f, what))
    return out


def project_review(root: Path, files: list[str], rec: dict) -> list[tuple[str, str]]:
    """The project in the product, for update's Repo files to review: the paths and quoted scope
    ids the hook refuses, and the repo's plan and register files. Words that may be the
    product's (a heading, "phase 3", "launch") aren't searched for."""
    sids = scope_ids(at_rev(Board.trunk_name(root), ROADMAP))
    out = []
    for f in product_pages(root, files):
        if not (root / f).is_file():
            continue
        text = read_text(root / f, errors="replace")
        out += [(f, p) for p in project_prose(text, sids)]
    out += [(e["path"], f'line {e["line"]}: "{e["names"]}" {PROCESS_WHY}' + state_tag(e, rec))
            for e in process_lines(root, files)]
    return out + plan_files(root, files)
