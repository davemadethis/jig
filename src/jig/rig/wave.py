"""Waves: planning one, and which of its specs have a worker."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from jig.base.paths import CHECK, DIR, SPECS
from jig.base.git import die, git_common, main_root, matches, tracked
from jig.base.files import python, read_text, shell_word, write_text
from jig.board.board import Board, append_globs
from jig.board.map import SYSTEMS
from jig.family.names import with_names
from jig.items.specs import spec_key, spec_name, spec_section, touches_spans
from jig.items.items import item_header, item_id_of
from jig.workflows.roles import ran_as, read_tiers, role_settings, spec_settings, tier_family
from jig.queue.queue import queue_settings
from jig.systems.owners import (
    allow_frozen, frozen_reached, frozen_systems, system_files, systems_of)
from jig.roadmap.plan import item_waits, plan_phases, scopes_holding
from jig.roadmap.states import spec_waits, waiting_specs
from jig.reviews.sync import open_changes
from jig.rig.rig import built_after, rig_state, wave_line

# The sessions a wave starts on the owner's word. The host lets a session start others only on the
# owner's own turn, so a step that waited for its session to start would wait on the owner. Each
# job needs a worker and two reviewers (review-work, then a fresh one for review-change); the wave
# shares a checker for its batch check, an investigator for a job's first Bug, and two spare
# reviewers for reviews past the second. This is the pool of a host with no subagents: with them,
# a worker starts its own reviewers and first investigator.
WAVE_PER_JOB = {"workers": 1, "reviewers": 2}
WAVE_SHARED = {"checker": 1, "investigator": 1, "spare reviewers": 2}


def wave_shared() -> dict[str, int]:
    """WAVE_SHARED, but the checker in a repo with no check to run."""
    return {k: v for k, v in WAVE_SHARED.items() if k != "checker" or (main_root() / CHECK).is_file()}


# The files a build rewrites whole when any dependency changes, by name: two jobs' versions of one
# never merge by hand.
LOCKFILES = {"package-lock.json", "npm-shrinkwrap.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock", "bun.lockb",
             "uv.lock", "poetry.lock", "Pipfile.lock", "Cargo.lock", "go.sum", "Gemfile.lock", "composer.lock",
             "flake.lock", "dependencies.lock"}


def wave_touches(text: str) -> list[str]:
    """The paths and globs of this repo a spec's Touches section names, each once."""
    return list(dict.fromkeys(t.partition(" § ")[0] for t in touches_spans(text) if ":" not in t))


def touches_meet(a: str, b: str, files: list[str]) -> list[str]:
    """What two Touches both name: the narrower of them, or the FILES both globs match."""
    if a == b or matches(a, [b]):
        return [a]
    if matches(b, [a]):
        return [b]
    return [f for f in files if matches(f, [a]) and matches(f, [b])] if "*" in a and "*" in b else []


def shared_touches(specs: dict[str, str], files: list[str]) -> dict[str, list[str]]:
    """{what two or more of SPECS (path to text) would both change: those specs, in order}."""
    touches = {p: wave_touches(t) for p, t in specs.items()}
    met = {x for n, p in enumerate(specs) for q in list(specs)[n + 1:]
           for a in touches[p] for b in touches[q] for x in touches_meet(a, b, files)}
    return {x: [p for p in specs if any(touches_meet(x, t, files) for t in touches[p])] for x in sorted(met)}


def only_gains(text: str, path: str) -> bool:
    """Whether the spec's Touches says it only adds to PATH: `append` or `only gains` on its line."""
    return any(path in touches_spans(f"## Touches\n{l}\n") and re.search(r"\bappend|\bonly (?:gains|adds)\b", l, re.I)
               for l in (spec_section(text, "Touches") or "").splitlines())


def preflight(board: "Board", specs: dict[str, str], behind: dict[str, str], files: list[str]) -> list[str]:
    """What would collide or wait if SPECS (path to text) opened as jobs now, a line each. BEHIND is
    the scope's specs that wait on others."""
    out, changes = [], open_changes(board)
    claims = system_files(board.data.get("systems"))
    free = [*(board.data.get("common") or []), *append_globs(board), f"{DIR}/**"]
    for path, text in specs.items():
        name, touches = spec_name(path), wave_touches(text)
        if not touches:
            out.append(f"{name}: its Touches names no path, so its owns and shares can't be worked out")
        for t in touches:
            # A repo whose map names no system claims nothing, so there is nothing to be outside of.
            if claims and not matches(t, free) and not systems_of(board.data, t) and not any(
                    systems_of(board.data, f) for f in files if matches(f, [t])):
                out.append(f"{name}: no system in {SYSTEMS} claims `{t}`")
            for job, j in board.open_jobs().items():
                if any(touches_meet(t, o, files) for o in j.get("owns") or []):
                    out.append(f"{name}: open job {job} owns `{t}`: `jig share {job} {shell_word(t)}` frees it")
                elif any(matches(c, [t]) for c in changes[job]):
                    out.append(f"{name}: open job {job} changed `{t}`: it goes in shares, never owns")
        if reached := frozen_reached(board, touches, allow_frozen(text)):
            out.append(f"{name} reaches the frozen {', '.join(reached)}: its code changes only on the owner's waiver (R9)")
        for system in sorted(allow_frozen(text) - set(frozen_systems(board.data))):
            out.append(f"{name}: its `Allow-Frozen: {system}` names no frozen system of {SYSTEMS}: it opens nothing")
    named = {p: {t for t in wave_touches(text) if Path(t).name in LOCKFILES} for p, text in specs.items()}
    for lock in sorted(set().union(*named.values()) if named else ()):
        by = [spec_name(p) for p in specs if lock in named[p]]
        if len(by) > 1:
            out.append(f"{', '.join(by)} would each change the lockfile `{lock}`: give it to one job")
    every = {**specs, **behind}
    names = {spec_name(p): p for p in every}
    heads = {head["id"]: (p, head) for p, t in every.items() if (head := item_header(t)[0]).get("id")}
    phases = plan_phases(main_root())
    for path, text in every.items():
        on = [spec_name(heads[k][0]) for _, k in item_waits(item_header(text)[0], phases, heads) if k in heads]
        for dep in dict.fromkeys([*built_after(text), *on]):
            q = names.get(dep)
            if q and q != path and all(wave_touches(every[x]) for x in (path, q)) \
                    and not shared_touches({path: text, q: every[q]}, files):
                out.append(f"{spec_name(path)} builds after {dep}, but their Touches don't meet: the wait only serializes them")
    return out


def open_dry_run(root: Path, board: "Board", names: list[str]) -> int:
    """What `jig wave plan` finds, for the specs NAMES, and what `jig open` would refuse each for
    waiting on, with nothing opened."""
    specs = {}
    for n in names:
        key = spec_key(root, n)
        if not (root / key).is_file():
            die(f"--dry-run takes specs: {n} is no file")
        specs[key] = read_text(root / key, errors="replace")
    found = preflight(board, specs, {}, tracked(root))
    found += [f"{spec_name(p)} waits, so `jig open` refuses it: {w}" for p, t in specs.items() for w in spec_waits(board, t)]
    print("\n".join(found) if found else f"nothing would collide: {', '.join(specs)}")
    return 0


def wave_plan(root: Path, board: "Board", wave: dict, tiers: dict) -> dict:
    """How WAVE, `jig rig`'s entry, should run, from the specs as they are now."""
    waiting, files = waiting_specs(root, board), tracked(root)
    specs = {p: waiting[p] for p in wave["specs"]}
    holding = scopes_holding(board)
    behind = {p: t for p, t in waiting.items() if p not in specs and wave["scope"] in holding.get(item_id_of(t), [])}
    roles, _ = role_settings(board.data)
    jobs = []
    for slot, (path, text) in enumerate(specs.items()):
        asked = {r: spec_settings(text, roles)[r] for r in ("worker", "reviewer", "checker")}
        settings = {}
        for role, s in asked.items():
            model, effort = ran_as(s, tiers) if tiers else (None, None)
            settings[role] = {**s, "model": model, "ran_effort": effort, "config": roles[role]}
        fam = [tier_family(tiers, asked[r]["tier"]) for r in ("worker", "reviewer")]
        jobs.append({"spec": path, "slot": slot, "settings": settings,
                     "same_family": fam[0] == fam[1] if all(fam) else None})
    shared = [{"path": x, "order": by,
               "append_only": matches(x, append_globs(board)) or all(only_gains(specs[p], x) for p in by)}
              for x, by in shared_touches(specs, files).items()]
    sessions = {"workers": len(specs), "checker": wave_shared().get("checker", 0)}
    return {"findings": preflight(board, specs, behind, files), "jobs": jobs, "shared": shared,
            "machine_slots": queue_settings()["width"],
            "sessions": {"subagents": dict(sessions, total=sum(sessions.values())), "pool": wave["sessions"]}}


def plan_text(wave: dict) -> str:
    plan = wave["plan"]
    out = [wave_line(wave), "\nBefore any job opens:"]
    out += [f"  {f}" for f in plan["findings"]] or ["  nothing would collide"]
    out.append("\nJobs:")
    for j in plan["jobs"]:
        out.append(f"  {spec_name(j['spec'])}: slot {j['slot']}"
                   + (", its worker starts by reading" if j["spec"] in wave["reading"] else ""))
        for role, s in j["settings"].items():
            ran = f", {s['model']} at {s['ran_effort']}" if s["model"] else ""
            differs = {k: s[k] for k in ("tier", "effort")} != s["config"]
            out.append(f"    {role}: tier {s['tier']}, effort {s['effort']}{ran}" + (
                f" (the spec's; jig roles: tier {s['config']['tier']}, effort {s['config']['effort']})" if differs else ""))
        if j["same_family"] is not None:
            out.append(f"    review: {'in the worker' if j['same_family'] else 'outside the worker'}'s model family")
    n, m = len(plan["jobs"]), plan["machine_slots"]
    out.append(f"  {n} jobs share the machine's {m} queue slot{'s' if m != 1 else ''}; `jig queue` hands them out as runs arrive")
    out.append("\nShared files, in the order their jobs should merge:")
    out += [f"  {x['path']}: {', '.join(spec_name(p) for p in x['order'])}" + (" (append-only)" if x["append_only"] else "")
            for x in plan["shared"]] or ["  none"]
    s, p = plan["sessions"]["subagents"], plan["sessions"]["pool"]
    out += ["\nSessions:",
            f"  with subagents: {s['total']} ({s['workers']} workers, each starting its own reviews and checks"
            + (", 1 checker)" if s["checker"] else ")"),
            f"  with none: {p['total']}, the pool above"]
    return "\n".join(out)


def wave_workers() -> dict[str, dict]:
    """Each started wave's specs, by scope: null with no worker recorded, else {"started": date} or
    {"not": reason}. jig can't see sessions, so this is the hubnode's word. A list and not the
    live wave, since a wave leaves the rig as its jobs open."""
    try:
        data = json.loads(read_text(git_common() / "jig" / "wave-workers.json"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def live_waves(root: Path, board: "Board", book: dict[str, dict]) -> dict[str, dict]:
    """BOOK without the specs that have ended: neither waiting nor an open job's."""
    live = set(waiting_specs(root, board)) | {spec_key(root, j["spec"]) for j in board.jobs.values() if j.get("spec")}
    return {s: left for s, specs in book.items() if (left := {p: v for p, v in specs.items() if p in live})}


def save_wave_workers(root: Path, board: "Board", book: dict[str, dict]) -> None:
    """No wave left means no file, so the hooks that look for it run no Python."""
    kept = live_waves(root, board, book)
    path = git_common() / "jig" / "wave-workers.json"
    if kept:
        write_text(path, json.dumps(kept, indent=2, sort_keys=True) + "\n")
    else:
        path.unlink(missing_ok=True)


def enter_wave(root: Path, board: "Board", spec: str, book: dict[str, dict], going: bool = False) -> None:
    """Add to BOOK the wave SPEC is in, when it can start: its first job or first recorded worker
    starts it. GOING says SPEC's job opens or its worker starts: where SPEC had a reason on record,
    that takes a later yes, so the wave starts again and its other reasons go too, or they would
    hide a worker missing from this start. A spec with none, or a worker already recorded, is still
    the first yes at work, and the reasons stand. Called before SPEC's job is on BOARD, or its wave
    is gone."""
    known = {p for specs in book.values() for p in specs}
    text, holding = waiting_specs(root, board), scopes_holding(board)
    scopes = set(holding.get(item_id_of(text.get(spec, "")), []))
    # The rig is slow to work out, and a spec alone in its scope is in no wave.
    again = [specs for specs in book.values() if going and "not" in (specs.get(spec) or {})]
    for specs in again:
        # From the record and not the rig, which offers no wave once nothing left in it can start.
        specs.update({p: None for p, v in specs.items() if "not" in (v or {})})
    if not again and (spec in known or not any(p != spec and scopes & set(holding.get(item_id_of(t), [])) for p, t in text.items())):
        return
    offered = [(w["scope"], p) for w in rig_state(root, board)["waves"] if spec in w["specs"] for p in w["specs"]]
    for scope, p in offered:
        held = next((specs for specs in book.values() if p in specs), None)
        if held is None:
            held = book.setdefault(scope, {})
        held.setdefault(p, None)


def workers_missing(root: Path, board: "Board") -> list[str]:
    """One line for each started wave with a spec whose worker nobody recorded. It opens with whom
    it is for: a worker may run with the trunk checkout as its folder, and would start others."""
    out = []
    for scope, specs in live_waves(root, board, wave_workers()).items():
        if left := [spec_name(p) for p, v in specs.items() if v is None]:
            out.append("for the hubnode only (any other session starts nothing and just ends its turn): "
                       f"wave {scope} has started with no worker recorded for {', '.join(left)}. Start each one's "
                       f"worker, then `{python()} {DIR}/jig.py wave started <spec>…`; or say why not: "
                       f"`{python()} {DIR}/jig.py wave started <spec>… --not \"<reason>\"`.")
    return out


def wave_started(root: Path, board: "Board", names: list[str], why_not: str | None) -> int:
    """`jig wave started`: with specs, record that each one's worker is started, or why not; with
    none, print what is missing, which the plugin's hooks read."""
    if not names:
        if missing := workers_missing(root, board):
            print("\n".join(missing))
        elif not live_waves(root, board, wave_workers()):
            # The last wave has ended: with its file gone the hooks run no Python here.
            save_wave_workers(root, board, {})
        return 0
    if why_not is not None and not why_not.strip():
        die("--not takes the reason the worker isn't started", 2)
    book = wave_workers()
    paths = [spec_key(root, n) if "/" in n else f"{SPECS}{spec_name(n)}.md" for n in names]
    for p in paths:
        enter_wave(root, board, p, book, going=why_not is None)
        scope = next((s for s, specs in book.items() if p in specs), None)
        if scope is None:
            die(f"nothing recorded: {p} is in no started wave, and in none that can start")
        book[scope][p] = {"not": why_not.strip()} if why_not else {"started": date.today().isoformat()}
    save_wave_workers(root, board, book)
    for p in paths:
        print(f"{spec_name(p)}: " + (f"no worker, because {why_not.strip()}" if why_not else "worker started"))
    return 0


def cmd_wave(root: Path, args) -> int:
    """`jig wave plan <phase>/<scope>`: how the wave should run, before the owner's yes. It reads
    the specs, the roadmap and the board, and writes one untracked file: a plan is advice, and
    stale once a spec changes, so it is worked out again rather than kept. `jig wave started`
    records its workers once it has."""
    board = Board.load(root)
    if args.action == "started":
        return wave_started(root, board, args.names, args.why_not)
    if len(args.names) != 1:
        die("wave plan takes one <phase>/<scope>", 2)
    args.scope = args.names[0]
    waves = rig_state(root, board)["waves"]
    wave = next((w for w in waves if w["scope"] == args.scope), None)
    if not wave:
        die(f"{args.scope} has no wave (two or more specs that can start on one yes); "
            + (f"these do: {', '.join(w['scope'] for w in waves)}" if waves else "no scope has one"))
    wave = {**wave, "plan": wave_plan(root, board, wave, read_tiers(args.tiers))}
    text = json.dumps(wave, indent=2, sort_keys=True)
    write_text(git_common() / "jig" / "wave-plan.json", text + "\n")
    print(text if args.json else with_names(plan_text(wave)))
    return 0
