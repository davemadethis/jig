"""What waits in the staging folder: checking, resolving, dropping and forwarding it."""
from __future__ import annotations

import posixpath
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from jig.base.paths import (
    CONFIG, DECISIONS, DECISIONS_INDEX, DIR, IDEAS, ROADMAP, RULES_DIR, SPECS, STAGING, TEMPLATES,
    is_idea, is_record)
from jig.base.git import die, git, is_main_worktree, main_root, on_trunk, read_raw
from jig.base.files import read_text, shell_word, write_text
from jig.board.board import Board, dotfolder
from jig.registry.names import REPO_TOKEN, name_in
from jig.registry.registry import (
    load_repos, near_duplicates, repo_entry, repo_matches, repo_path, repos_file, shown_path,
    unknown_repo, unreadable)
from jig.family.family import family_loc, load_meta
from jig.family.ask import ask, hear, is_asked, launcher_of
from jig.family.names import addressed_here, repo_ref, with_names
from jig.items.items import (
    REPO_ITEM, after_names, after_refs, after_repos, after_strays, bare_path, header_list,
    is_spec, item_header, item_id_of, new_item_id, with_item_header)
from jig.items.specs import spec_key
from jig.items.attachments import (
    attachment_links, attachments_clash, attachments_landing, attachments_of, feedback_dir, in_head,
    move_attachments, no_landing, orphan_attachments, read_staged, set_aside, staged_files)
from jig.workflows.roles import role_lines, role_settings
from jig.pages.checks import RULES_NAMES
from jig.roadmap.plan import (
    NO_REF, Snapshot, asked_heads, ensure_roadmap, item_heads, plan_phases, roadmap_dumps,
    roadmap_load, roadmap_records)
from jig.roadmap.states import carried_lines, carrier_of, finished_specs, names_item, note_carrying
from jig.roadmap.held import drop_entry, held_in_roadmap
from jig.decisions.records import (
    IDEA_STATUS, RECORD_HEAD, read_record, record_files_in, record_shape, status_of)
from jig.decisions.numbers import cite_numbers, give_numbers, write_decisions_index
from jig.staging.items import afters_to_follow, follow_afters, refuse_unsaved


def attachment_rules(staged: bool) -> list[str]:
    """A tracked file in a staging folder sits beside a tracked doc of the folder's name: the
    attachments leave with their doc, so a folder without one was left behind."""
    files = git("-c", "core.quotePath=false", "ls-files", *(["--cached"] if staged else []), "--", STAGING).splitlines()
    docs = {f for f in files if posixpath.dirname(f) == STAGING}
    return [f"{f} is tracked in a staging folder with no {STAGING}/{f[len(STAGING) + 1:].split('/')[0]}.md beside it: "
            "attachments are held, landed and dropped with their doc; move it where its work is, or `git rm` it"
            for f in files if posixpath.dirname(f) != STAGING
            and f"{STAGING}/{f[len(STAGING) + 1:].split('/')[0]}.md" not in docs]


def staged_summary(root: Path) -> str:
    files = staged_files(root)
    if not files:
        return ""
    kinds = [read_staged(f)[0].get("kind", "?") for f in files]
    return f"{len(files)} staged in {STAGING}: " + ", ".join(
        f"{kinds.count(k)} {k}" for k in dict.fromkeys(kinds))


def fallback_files() -> list[Path]:
    d = feedback_dir()
    return sorted(d.glob("*.md")) if d.is_dir() else []


def release_waits_for() -> list[Path]:
    """The main checkout's staging, since staged files are never committed, and any report in
    the fallback folder aimed at this repo: it is staged here in all but location."""
    return staged_files(main_root()) + [f for f in fallback_files()
                                        if addressed_here(read_staged(f)[0].get("target", ""), main_root())]


def staged_refusal(what: str) -> list[str]:
    """Release waits while anything is staged. Reading it only refuses more, so a branch can't
    weaken it. A staged doc the roadmap holds doesn't hold it: it is planned work, tracked,
    waiting its turn."""
    files = [f for f in release_waits_for() if not held_in_roadmap(main_root(), f)]
    return [f"{what} waits while {len(files)} file{'s' if len(files) > 1 else ''} sit in "
            f"{STAGING} or {feedback_dir().as_posix()}: {', '.join(f.name for f in files)}. Resolve or "
            f"drop each (`jig staging resolve` / `drop`), or force it"] if files else []


def batch_order(files: list[Path]) -> tuple[list[Path], dict[str, set[str]], set[str]]:
    """Files in an order where each comes after those its `after:` names, name order within a
    level; then, last since no order gets them through, each file in an `after` cycle with the
    cycle's members, and the files that only wait on one."""
    names = {f.name: f for f in files}
    edges = {f.name: {n for n in after_names(read_staged(f)[0]) if n in names and n != f.name}
             for f in files}
    waits = {n: set(w) for n, w in edges.items()}
    out: list[Path] = []
    while waits:
        ready = sorted(n for n, w in waits.items() if not w)
        if not ready:
            break
        for n in ready:
            out.append(names[n])
            del waits[n]
        for w in waits.values():
            w.difference_update(ready)

    def reach(n: str) -> set[str]:
        seen, todo = set(), list(waits.get(n, ()))
        while todo:
            m = todo.pop()
            if m not in seen:
                seen.add(m)
                todo += waits.get(m, ())
        return seen
    reaches = {n: reach(n) for n in waits}
    cycles = {n: {m for m in r if n in reaches[m]} for n, r in reaches.items() if n in r}
    return out + [names[n] for n in sorted(waits)], cycles, set(waits) - set(cycles)


def stuck_note(name: str, cycles: dict[str, set[str]], blocked: set[str]) -> str:
    if name in cycles:
        return f"after: in a cycle with {', '.join(sorted(cycles[name] - {name}))}"
    return "after: waits on a cycle" if name in blocked else ""


def escapes(dest: str) -> bool:
    """A destination is relative to the target's root and stays under it: no absolute path,
    no home folder, no drive, no `..` climbing out. `resolve` and `check` judge it alike."""
    return (dest.startswith(("/", "~", "\\")) or bool(re.match(r"[A-Za-z]:", dest))
            or posixpath.normpath(dest).split("/")[0] == "..")


def fill_roles(root: Path, text: str) -> tuple[str, str]:
    """A spec staged from a chat can't run `jig roles` against this repo's config, so its
    `## Roles` arrives empty: resolve writes the lines /jig:drafter would, or refuses as it does.
    A section that holds anything but comments is the author's, and stays."""
    head = re.search(r"^##[ \t]+roles\b.*$", text, re.I | re.M)
    nxt = re.search(r"^## ", text[head.end():], re.M) if head else None
    body = text[head.end():head.end() + nxt.start()] if nxt else text[head.end():] if head else ""
    if head and re.sub(r"<!--.*?-->", "", body, flags=re.S).strip():
        return text, ""
    roles, bad = role_settings(Board.load(root, working_tree=True).data)
    if bad:
        die("\n  ".join(["the spec's ## Roles is empty, and `jig roles` refuses:", *bad,
                         f"fix {CONFIG}, then resolve again"]), 1)
    lines = role_lines(roles)
    if not head:
        return text.rstrip("\n") + f"\n\n## Roles\n{lines}\n", "; ## Roles added"
    kept = body.strip("\n")
    rest = text[head.end() + nxt.start():] if nxt else ""
    return (text[:head.end()] + "\n" + (f"{kept}\n" if kept else "") + f"{lines}\n"
            + (f"\n{rest}" if rest else "")), "; ## Roles filled"


def as_spec(root: Path, text: str, stem: str) -> tuple[str, str]:
    """A staged item's TEXT as a spec: a title, then every section the spec template has that it
    lacks, as the template has it, for the drafter to fill; `## Roles` as `jig roles` prints it.
    What it said already stays first, under its own headings. Returns the text and what was added."""
    body = item_header(text)[1]
    top, body = text.removesuffix(body), body.strip("\n")
    if not re.match(r"# ", body):
        body = f"# {stem}\n\n{body}" if body else f"# {stem}"
    tpl = root / TEMPLATES / "spec.md"
    tpl = tpl if tpl.is_file() else main_root() / TEMPLATES / "spec.md"
    have = {m.group(1).strip().lower() for m in re.finditer(r"^## (.+)$", body, re.M)}
    # `## Roles (from the repo)` or `## roles` is its Roles.
    if any(re.match(r"roles\b", h) for h in have):
        have.add("roles")
    added = []
    for m in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", read_text(tpl) if tpl.is_file() else "", re.M | re.S):
        if m.group(1).strip().lower() not in have:
            body += f"\n\n## {m.group(1).strip()}\n" + m.group(2).rstrip("\n")
            added.append(m.group(1).strip())
    out, roles = fill_roles(root, top + body.rstrip("\n") + "\n")
    return out, (f"; sections added: {', '.join(added)}" if added else "") + roles


def sender_half(head: dict, receiver: Path) -> tuple[str, str]:
    """What a staged file with `moved-from:` lacks at its other end, as (refusal, warning): the
    sender holds an item, on its trunk or not committed yet, whose `after:` waits on this file's
    id in RECEIVER, so nothing leaves there before it is done here."""
    sender, iid = head["moved-from"], head["id"]
    loc = family_loc(sender)
    if loc is None:
        return "", (f"moved-from: {sender} is not reached, as `jig repos` lists no checkout of it here, "
                    "so whether it holds a spec waiting on this one wasn't checked")
    if is_asked(loc):
        heads = [h for _, h in asked_heads(loc, ask(loc)).values()]
    else:
        heads = [h for _, h in item_heads(Snapshot(Board.trunk_name(loc), cwd=loc)).values()]
        heads += [item_header(read_text(f, errors="replace"))[0]
                  for d in (STAGING, SPECS) for f in sorted((loc / d).glob("*.md"))]
    for repo, item in (REPO_ITEM.fullmatch(n).groups() for h in heads for n in after_repos(h)):
        if item == iid and (at := repo_path(repo)) and at.resolve() == receiver.resolve():
            return "", ""
    if is_asked(loc) and (why := ask(loc).why):
        return "", f"moved-from: {sender} is not reached, so whether it holds a spec waiting on this one wasn't checked: {why}"
    return (f"moved-from: {sender} holds no spec waiting on this one: its spec for deleting what moved "
            f"needs `after: {repo_ref(head['target'], loc)}:{iid}`"), ""


def staging_of(target: str) -> tuple[Path | None, str]:
    """The staging folder of the registered repo TARGET, in whichever flavor's folder it has, or None
    and why a file can't go there. It is never made here: that repo's own init or update does."""
    there, fix = repo_path(target), f"`jig repos add {shell_word(target)} <path>`"
    if there is None:
        return None, unknown_repo(target) + ("" if repo_matches(target) else f": {fix}")
    listed = repo_entry(target)["path"]
    if not there.is_dir():
        return None, f"{target} is listed, but {unreadable(listed)}; if it moved, {fix}"
    dot, two = dotfolder(there)
    if not dot:
        return None, f"{target} is listed at {shown_path(listed)}, but " + (
            two or f"that isn't a jig repo (no .jig, .cjig or .fjig with process/config.json): fix it with {fix}")
    d = there / dot / "project" / "staging"
    return (d, "") if d.is_dir() else (
        None, f"{target}, at {shown_path(listed)}, has no {dot}/project/staging/: run its flavor's update there")


def item_problems(f: Path, batch: set[str]) -> tuple[list[str], list[str]]:
    """What is wrong with the staged file F, and what is only worth a look; BATCH are the names staged with it."""
    head, body, problems = read_staged(f)
    notes = []
    if head.get("kind") == "decisions":
        # A warning only: resolve writes a record in force as decided, and a chat can write
        # one for what was only discussed; the owner says which.
        for _, r in staged_records(body):
            if status_of(r).strip() == "in force":
                notes.append(f"`{r['title']}` is in force ({r['fields'].get('Date', 'no date')}): "
                             f"resolve writes it as decided; confirm it was, else stage it as an idea "
                             f"(`- **Status:** proposed`)")
    dest = head.get("destination", "")
    if dest and escapes(dest):
        problems.append(f"destination {dest!r} is outside the target: give a path relative "
                        "to its root")
    target = head.get("target", "")
    there, inbox = (repo_path(target) if target and target != "this" else None), None
    if target and target != "this":
        inbox, why = staging_of(target)
        problems += [f"target {why}"] if why else []
    # A warning only: the owner may keep both names on purpose.
    for a, b in near_duplicates(load_repos()):
        if name_in(target, {a, b}):
            notes.append(f"target {target!r}: {a} and {b} are both in the repos list; "
                         "make sure it is the one you mean")
    have = batch | ({p.name for p in inbox.glob("*.md")} if inbox else set())
    home = there or (main_root() if git("rev-parse", "--git-dir") else None)
    phases = plan_phases(Path(home)) if home and header_list(head.get("after")) else set()
    problems += [f"after {n}: not in this batch or the target's staging"
                 for n in after_names(head, phases) if n not in have]
    problems += [f"after {n}, which {NO_REF}" for n in after_strays(head, phases)]
    if head.get("moved-from") and head.get("id") and there:
        refused, unread = sender_half(head, there)
        problems += [refused] if refused else []
        notes += [unread] if unread else []
    return problems, notes


def cmd_staging_check(args) -> int:
    """Headers only, from the plugin's copy outside any repo: a chat writes a batch from
    outside the target and can't run `jig staging` there."""
    files = [Path(f).expanduser() for f in args.file]
    if not files:
        die("which files? jig staging check <file>…", 2)
    batch = {f.name for f in files}
    _, cycles, blocked = batch_order([f for f in files if f.is_file()])
    bad = False
    for f in files:
        if not f.is_file():
            print(f"{f}: no such file")
            bad = True
            continue
        problems, notes = item_problems(f, batch)
        if stuck := stuck_note(f.name, cycles, blocked):
            problems.append(f"{stuck}: no order resolves it; fix one header's after:")
        print(f"{f.name}: {'ok' if not problems else ''}".rstrip())
        for p in problems:
            print(f"    {p}")
        for n in notes:
            print(f"    warning: {n}")
        bad |= bool(problems)
    return 1 if bad else 0


def cmd_staging(root: Path, args) -> int:
    ensure_roadmap(root)
    if args.action not in ("resolve", "drop"):
        # Staged files are never committed, so a detached worktree (a drafter's or investigator's)
        # lists the primary checkout's, as resolve and drop already read them.
        root = main_root()
        files, cycles, blocked = batch_order(staged_files(root))
        waiting = fallback_files()
        orphans = orphan_attachments(root)
        if not files and not waiting and not orphans:
            print(f"nothing staged in {STAGING}")
            return 0
        if files:
            print(staged_summary(root))
        if waiting:
            why = "" if repo_path("jig") else " (the jig repo isn't in repos.json)"
            print(f"{len(waiting)} waiting in {feedback_dir().as_posix()}{why}:")
        bad = False
        for f in files + waiting:
            head, _, problems = read_staged(f)
            origin = f", from {head['from']}" if head.get("from") else ""
            on = header_list(head.get("after")) and after_names(head, ph := plan_phases(root)) + after_refs(head, ph) + after_repos(head)
            waits = f", after {', '.join(on)}" if on else ""
            att = attachments_of(f) if f.parent == root / STAGING else None
            with_att = f", with {att.name}/" if att else ""
            print(with_names(f"  {f.name}: {head.get('change', '?')} {head.get('kind', '?')} for "
                             f"{head.get('target', '?')} → {head.get('destination', '?')}{origin}{waits}{with_att}"))
            # A source that names a repo by its token is read with the repo beside it, here only.
            if REPO_TOKEN.search(head.get("source") or ""):
                print(f"      source: {with_names(head['source'])}")
            for p in problems:
                print(f"      {p}")
                bad = True
            # `check`, which sees the batch before it is staged, catches a misspelt name.
            if stuck := stuck_note(f.name, cycles, blocked):
                print(f"      {stuck}")
                bad = True
        for d in orphans:
            print(f"  {d.name}/: attachments with no {d.name}.md beside them; move them where their work is, or delete the folder")
            bad = True
        return 1 if bad else 0

    if not args.file:
        die(f"which file? jig staging {args.action} <file>", 2)
    # Staged files live in the main checkout only: they are never committed into a job. A
    # report whose jig repo wasn't registered waits in the fallback folder instead.
    name = Path(args.file).name
    path = main_root() / STAGING / name
    if not path.exists():
        path = feedback_dir() / name
    if not path.exists():
        die(f"no {args.file} in {STAGING} or {feedback_dir().as_posix()}", 2)
    # A file a roadmap entry holds is tracked: it leaves in one commit with its entry, which
    # follows it to its spec or goes with it.
    held = held_in_roadmap(root, path)
    if held:
        held_ready(root)
    iid = item_id_of(read_text(path, errors="replace"))
    if args.action == "drop":
        if held:
            reason = (getattr(args, "reason", "") or "").strip()
            if not reason:
                die(f"{path.name} is held by {', '.join(held)}: drop it with --reason \"<the owner's words>\", "
                    "which its commit carries", 2)
            return finish_held(root, path, held, f"drop {path.name}: {reason} ({iid})", drop=True)
        # A staged file was never committed, so a record of dropping it would point at nothing.
        path.unlink()
        if att := attachments_of(path):
            shutil.rmtree(att)
        print(f"dropped {path.name}" + (f" and {att.name}/" if att else ""))
        return 0
    if getattr(args, "reason", ""):
        die("--reason goes with drop", 2)
    trunk_name, linked = Board.trunk_name(main_root()), not is_main_worktree(root)
    was = item_header(read_text(path, errors="replace"))[0]
    if linked and was.get("kind") == "spec" and was.get("change") == "new" and addressed_here(was.get("target", ""), root) \
            and bare_path(to := was.get("destination", "")) and to.startswith(SPECS) and Path(to).name != path.name:
        # Trunk may gain an item waiting on the name while this job is open, and its merge would
        # leave that wait on nothing.
        die(f"{path.name} would land as {Path(to).name}, and a job's worktree changes no name, since an item on "
            f"{trunk_name} may wait on it: write `destination: {SPECS}{path.name}` in its header and resolve it here "
            f"again, or resolve it now in the {trunk_name} checkout, commit it there and run `jig sync` here", 1)
    if not iid:
        # Staged where jig couldn't run, it has no id: it gets one as it is first tracked.
        iid = new_item_id()
        write_text(path, with_item_header(read_text(path), {"id": iid}))
    head, body, problems = read_staged(path)
    if problems:
        die(f"{path.name}: {'; '.join(problems)}", 2)
    phases = plan_phases(main_root()) if head.get("after") else set()
    if bad := after_strays(head, phases):
        die(f"{path.name}: after {', '.join(bad)}, which {NO_REF}", 2)
    still = [n for n in after_names(head, phases)
             if n != path.name and ((main_root() / STAGING / n).exists() or (feedback_dir() / n).exists())]
    if still:
        _, cycles, blocked = batch_order(staged_files(main_root()) + fallback_files())
        stuck = stuck_note(path.name, cycles, blocked)
        die(f"{path.name} waits for {', '.join(still)}, still staged: "
            + (f"{stuck}, so no order resolves it; fix one header's after:" if stuck else
               f"resolve or drop {'it' if len(still) == 1 else 'them'} first"), 1)
    kind, change, dest = (head.get(k, "") for k in ("kind", "change", "destination"))

    target = head["target"]
    # The one lookup `staging check` and `jig inbox` use, so resolve never lands a file the
    # check read as another repo's.
    if not addressed_here(target, root):
        return forward(root, path, head, args.finds, held, iid)
    att = attachments_of(path) if path.parent == main_root() / STAGING else None
    if att and (kind in ("decisions", "roadmap") or change == "update" or dest in RULES_NAMES):
        die(no_landing(path), 1)

    def done(msg: str, to: str = "", beside: str = "", extra: "list[str] | None" = None) -> int:
        """Resolved: moved TO the specs folder, the same item, or ended here, the commit naming its
        id so the roadmap reads it done. A held file leaves by a trunk commit, with the EXTRA
        files the resolve wrote; an unheld one was never committed. Its attachments land beside the
        doc landed at BESIDE (TO, for a spec)."""
        beside = beside or to
        if att and not beside:
            die(no_landing(path), 1)
        if held:
            return finish_held(root, path, held, f"resolve {path.name}: {msg}" + ("" if to else f" ({iid})"), to=to,
                               beside=beside, extra=extra or [])
        if to:
            inside(to).parent.mkdir(parents=True, exist_ok=True)
            write_text(inside(to), read_text(path))
            if linked:
                # What waits on the file reads it here until the merge, from what the branch added.
                git("add", "--", to, cwd=str(root), check=True)
        path.unlink()
        if att:
            move_attachments(root, att, attachments_landing(beside))
        print(f"resolved {path.name}: {msg}" + (f", {att.name}/ to {attachments_landing(beside)}/" if att else ""))
        return 0

    def follow(to: str, new: str, carried: "dict | None" = None) -> list[str]:
        """What waits on this file made to wait on the item at TO, whose id is NEW. A held file's
        resolve commits what this wrote, so it refuses first where that would take another edit."""
        changes, wrote = afters_to_follow([(iid, f"{STAGING}/{path.name}")], [to], [new], carried), []
        if held:
            refuse_unsaved(changes)
        for line in follow_afters(changes, wrote):
            print(line)
        return wrote

    def carried(by: str) -> int:
        """Ended here, its work BY's: a spec that took it in is what each wait names next; a landed
        note's work is done, and so is the wait, in any checkout."""
        if linked and is_spec(by):
            die(f"{by} carries {path.name}, and a job's worktree ends no name, since an item on {trunk_name} may wait "
                f"on it: once this job has merged, run `jig staging resolve {shell_word(path.name)}` in the "
                f"{trunk_name} checkout", 1)
        if att:
            die(no_landing(path), 1)
        if not is_spec(by):
            return done(f"carried by {by}")
        # The spec waits on what the file did, but one built or under way: a wait there stops nothing.
        # A draft job builds nothing, so its spec still waits.
        board = Board.load(root, working_tree=True)
        busy = {spec_key(root, j["spec"]) for j in board.open_jobs().values()
                if j.get("spec") and not j.get("draft")} \
            | {x["spec"] for x in finished_specs(Snapshot(board.trunk), board)}
        extra = follow(by, item_id_of(read_text(inside(by))) or Path(by).name, carried={} if by in busy else head)
        return done(f"carried by {by}", extra=extra)

    def with_links(text: str, to: str) -> str:
        """TEXT, landing at TO, its links into the attachments pointing where they land."""
        if not att:
            return text
        if clash := attachments_clash(root, att, attachments_landing(to)):
            die(f"{clash} exists: {att.name}/ lands beside {to}, at {attachments_landing(to)}/; rename the file "
                "in one of them, then resolve again", 1)
        return attachment_links(text, att.name, attachments_landing(to), to)

    def inside(rel: str) -> Path:
        """A destination stays inside the repo: no absolute path, no climbing out with .."""
        out = (root / rel).resolve()
        if escapes(rel) or not out.is_relative_to(root.resolve()):
            die(f"destination {rel!r} is outside this repo: give a path relative to its root", 2)
        return out

    def names_it(rel: str) -> bool:
        """REL, a spec, names the item's id on a `Source:` line: the lines its landed note keeps."""
        f = inside(rel)
        return f.is_file() and any(names_item(l, iid) for l in carried_lines(read_text(f, errors="replace")))

    def logged(rel: str) -> bool:
        """A commit on trunk that changed REL names the id: a page, the roadmap or a rules file
        carries no id, so the commit that changed it says what it resolved. --full-history sees a
        job's own commits under its merge, the usual way the file arrives."""
        trunk = Board.load(root, working_tree=True).trunk
        return bool(git("log", trunk, "--full-history", "-F", f"--grep={iid}", "--format=%h", "--", rel))

    if kind == "roadmap":
        # The roadmap carries no provenance lines, so the owner reads it as the plan; the
        # commit that applied the change on trunk carries the mark in its message instead.
        trunk = Board.load(root, working_tree=True).trunk
        if not logged(ROADMAP):
            die(f"a roadmap change lands on {trunk}: write it with `jig roadmap draft`, show the owner "
                f"the diff, `jig roadmap edit` on a yes, and commit {ROADMAP} with {iid} in the "
                "message, then resolve again", 1)
        return done(f"applied to {ROADMAP} on {trunk}")
    if kind in ("feature-request", "user-story", "spec") and change == "update" and bare_path(dest):
        # The header names the spec it changes: the spec takes it in, naming its id.
        # Once that spec is gone, what names the id is its job's landed note, or a spec it was split into.
        if not (by := dest if names_it(dest) else "" if inside(dest).is_file() else carrier_of(root, iid)):
            die(f"{'a spec update' if kind == 'spec' else 'a ' + kind.replace('feature-', '')} resolves into the spec it names: "
                f"amend {dest} from it, naming {iid} in its `Source:` line, then resolve again", 1)
        return carried(by)
    if kind in ("user-story", "feature-request", "feedback") and (by := carrier_of(root, iid)):
        # A spec took it in, naming its id on a `Source:` line (one spec for several inputs, the
        # drafter's merge or `/jig:fix`'s group): it ends there, carried.
        return carried(by)
    if kind in ("user-story", "feature-request", "feedback", "spec"):
        # The same file becomes the spec: its id, and every wait on it, carry on.
        to = dest if kind == "spec" and bare_path(dest) and dest.startswith(SPECS) else f"{SPECS}{path.stem}.md"
        if inside(to).exists():
            die(f"{to} exists: name the staged file for its own spec, or stage it as `change: update` "
                "to the spec it changes", 1)
        text, filled = as_spec(root, with_item_header(read_text(path), {"id": iid, "destination": to}), path.stem)
        text = with_links(text, to)
        # The same item under another name: what waits on it by its file's name follows.
        extra = follow(to, iid) if Path(to).name != path.name else []
        write_text(path, text)
        return done(f"moved to {to}, {iid} specced{filled}", to, extra=extra)
    if kind in ("spec", "doc") and not bare_path(dest) or kind == "decisions" and re.search(r"[\s:,;]|^$", dest):
        die(f"destination {dest!r} isn't a path yet: find the page, put its path in the header, "
            "then resolve again", 1)
    if kind == "decisions" and dest.rstrip("/") not in (DECISIONS, IDEAS) and not (is_record(dest) or is_idea(dest)):
        # Records land in the decisions folder, ideas in the ideas folder: nowhere else.
        die(f"`destination:` is {dest}, not {DECISIONS}/: decisions land as records there (ideas in "
            f"{IDEAS}/); fix the header, then resolve again", 1)
    if kind == "decisions":
        recs = staged_records(body)
        first = next((i for i, l in enumerate(body.splitlines()) if RECORD_HEAD.match(l)), None)
        rest = [l for l in body.splitlines()[:first] if l.strip() and not l.lstrip().startswith("<!--")]
        if rest or not recs:
            die(f"{path.name} holds {'no decision records' if not recs else 'lines before its first record'}: "
                f"each is a record as {TEMPLATES}/decision.md has it, `# ?. <title>` first "
                f"(an idea as {TEMPLATES}/idea.md has it)", 1)
    if dest in RULES_NAMES:
        # A root rules file is loaded on every agent turn, so a provenance line there costs
        # every load: like the roadmap, the trunk commit that changed it carries the mark.
        # --full-history sees a mark on a job's merge commit, the usual way the file arrives.
        trunk = Board.load(root, working_tree=True).trunk
        if logged(dest):
            return done(f"applied to {dest} on {trunk}")
        if change == "new" and not inside(dest).exists():
            write_text(inside(dest), body.lstrip("\n"))
            step = f"wrote {dest}: commit it"
        else:
            step = f"needs judgment: edit {dest} with this file's content and commit the edit"
        die(f"{step}, on {trunk} or in a job merged to {trunk}, with {iid} in the commit "
            "message, then resolve again", 1)
    if change == "update":
        if kind == "decisions":
            # A record is never edited: an update is a new record whose Replaces names the old
            # one, so the staged records are confirmed once the folder holds them by title.
            have = {read_record(f, t)["title"] for f, t in record_files_in(root).items()}
            missing = [r["title"] for _, r in recs if r["title"] not in have]
            if missing:
                die(f"write {', '.join(missing)} as new records in {DECISIONS}/ (a record is never edited: a "
                    f"new one names what it replaces), then resolve again", 1)
            return done(f"records confirmed in {DECISIONS}/")
        if not logged(dest):
            trunk = Board.load(root, working_tree=True).trunk
            die(f"needs judgment: edit {dest} with this file's content and commit the edit on {trunk}, "
                f"with {iid} in the commit message, then resolve again", 1)
        return done(f"{dest} carries it")
    if kind == "decisions":
        written, problems = [], []
        for text, r in recs:
            idea = IDEA_STATUS.fullmatch(status_of(r).strip()) is not None
            slug = re.sub(r"[^a-z0-9]+", "-", r["title"].lower()).strip("-")[:48].strip("-") or "record"
            rel = f"{IDEAS if idea else DECISIONS}/new-{slug}.md"
            problems += [p for p in record_shape(rel, text, True) if "superseded" not in p]
            if inside(rel).exists() or rel in written:
                problems.append(f"{rel} exists: give the record another title")
            written.append(rel)
        if problems:
            die("\n  ".join([f"{path.name} isn't ready to land:", *problems]), 1)
        texts = {rel: text.rstrip("\n") + "\n" for rel, (text, _) in zip(written, recs)}
        given, extra = [], []
        trunk = Board.load(root, working_tree=True).trunk
        here_trunk = on_trunk(trunk, git("branch", "--show-current"))
        if here_trunk and load_meta(trunk) is not None:
            # A metarepo's trunk takes records only by a job's merge (M4), and holds numbers only
            # (M2): records written here could be committed nowhere.
            die(f"a metarepo's {trunk} takes records only by a job's merge: resolve {path.name} in a job's "
                f"worktree, which writes `new-<slug>.md` for its `jig merge` to number", 1)
        if here_trunk:
            # Trunk holds numbers only (M2), so a resolve there numbers its records as
            # `jig merge` would, in the staged file's order: a record replacing one before it is
            # the later. In a job's worktree they stay `new-` for its merge to number.
            given = give_numbers(written, ["HEAD"], root)
            texts = {f"{folder}/{num}-{slug}.md": texts[p] for folder, slug, num, _, p in given}
            texts.update(cite_numbers(given, texts))
            written = list(texts)
        for rel, text in texts.items():
            inside(rel).parent.mkdir(parents=True, exist_ok=True)
            write_text(inside(rel), text)
        if given:
            extra = list(written)
            if any(is_record(p) for p in written) and write_decisions_index(root):
                extra.append(DECISIONS_INDEX)
            # Staged together, so the README (staged as `jig merge` stages it) is judged with its records.
            git("add", "--", *extra, check=True)
        numbered = f" ({', '.join(f'{prefix}?{slug} → {prefix}{num}' for _, slug, num, prefix, _ in given)})" if given else ""
        return done(", ".join(written) + " written" + numbered
                    + ("" if held or not given else f"; staged: commit them on {trunk}"), extra=extra)
    out = inside(dest)
    if out.exists():
        die(f"{dest} exists: stage it as `change: update`, or pick another path", 1)
    body = with_links(body, dest)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_text(out, body.strip("\n") + "\n")
    return done(f"written to {dest}", beside=dest)


def staged_records(body: str) -> list[tuple[str, dict]]:
    """Each record or idea in a staged decisions file, as (its text, its parts): one per
    `# ?. <title>` heading, to the next."""
    lines = body.splitlines()
    starts = [i for i, l in enumerate(lines) if RECORD_HEAD.match(l)]
    out = []
    for a, b in zip(starts, starts[1:] + [len(lines)]):
        text = "\n".join(lines[a:b]).strip("\n") + "\n"
        out.append((text, read_record("", text)))
    return out


def held_ready(root: Path) -> None:
    """A held file resolves or drops by a trunk commit: in the trunk checkout, on trunk, with
    its roadmap as trunk has it, so the commit carries this change alone."""
    trunk = Board.trunk_name(main_root())
    here = Path(git("rev-parse", "--show-toplevel") or ".")
    if git("branch", "--show-current") != trunk or not is_main_worktree(here):
        die(f"a held file leaves by a commit on {trunk}: run this in the {trunk} checkout", 1)
    if git("status", "--porcelain", "--", ROADMAP):
        die(f"{ROADMAP} has uncommitted changes: commit or discard them first, so this commit "
            "carries this file's change alone", 1)


def finish_held(root: Path, path: Path, holders: list[str], message: str, *, to: str = "",
                drop: bool = False, beside: str = "", extra: "list[str] | None" = None) -> int:
    """A held staged file leaves in one trunk commit, its entry never rewritten: moved to TO in
    the specs folder (`git mv`, the same item), or removed (`git rm`), its work ended, resolved or
    DROPped. A drop takes the entry and each wait on it too: the work is cancelled."""
    mr = main_root()
    i = item_id_of(read_text(path, errors="replace"))
    paths = [f"{STAGING}/{path.name}"]
    # A pararepo keeps no roadmap: its metarepo reads the end from this trunk.
    own = (mr / ROADMAP).is_file() and roadmap_records(read_raw(mr / ROADMAP))
    if drop and own:
        data = roadmap_load(read_raw(mr / ROADMAP))
        drop_entry(data, i)
        write_text(mr / ROADMAP, roadmap_dumps(data))
        paths.append(ROADMAP)
    att = attachments_of(path)
    if to:
        (mr / to).parent.mkdir(parents=True, exist_ok=True)
        git("mv", "-f", "--", f"{STAGING}/{path.name}", to, check=True)
        paths.append(to)
    else:
        git("rm", "-q", "-f", "--", f"{STAGING}/{path.name}", check=True)
    if att:
        # The attachments leave with their doc: into the spec's folder in the same commit, or,
        # beside a doc written for a job to commit, untracked with it; or gone, on a drop.
        # A folder filled after its doc was held is in no commit yet: the commit names it only
        # where the last one has it, or git refuses the path.
        rel = f"{STAGING}/{path.stem}"
        if git("ls-files", "--", rel):
            git("rm", "-r", "-q", "--cached", "--", rel, check=True)
        if in_head(rel):
            paths.append(rel)
        if to:
            landing = attachments_landing(to)
            move_attachments(mr, att, landing)
            git("add", "--", landing, check=True)
            paths.append(landing)
    # What the resolve itself wrote (a decisions file's numbered records) lands in the same commit.
    paths += extra or []
    # A commit naming a path takes its working-tree copy, so a leaving folder waits outside the
    # tree while the commit runs, and comes back if it is refused: no file is lost either way.
    leaving = f"{STAGING}/{path.stem}"
    git("add", "--", *[x for x in paths if (mr / x).exists() and x != leaving], check=True)
    aside = set_aside(att) if att and not to else None
    p = subprocess.run(["git", "commit", "-q", "-m", message, "--", *paths], capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        if aside:
            shutil.move(str(aside), att)
        die(f"the commit was refused, and is left staged for you to fix:\n{p.stderr.strip() or p.stdout.strip()}", 1)
    if aside:
        if beside:
            move_attachments(mr, aside, attachments_landing(beside))
        shutil.rmtree(aside.parent, ignore_errors=True)
    verb = "dropped" if drop else "resolved"
    print(f"{verb} {path.name} ({i}): {message.split(': ', 1)[1]}; "
          + (f"{', '.join(holders)} no longer hold{'s' if len(holders) == 1 else ''} it" if drop and own else
             f"{', '.join(holders)} hold{'s' if len(holders) == 1 else ''} it, read as cancelled, until its owner takes it out there" if drop else
             f"{', '.join(holders)} hold{'s' if len(holders) == 1 else ''} it still")
          + f", committed as {git('rev-parse', '--short', 'HEAD')}")
    return 0


def send(path: Path, target: str, finds, changes: dict | None = None) -> Path:
    """PATH, its header changed by CHANGES, and its attachments copied into TARGET's staging folder;
    the copy there. A repo on another flavor takes them in through its launcher, whose refusal
    stands; a folder is written to only where no launcher can be reached. FINDS is the privacy
    search, which main hands over: its system is above this one."""
    inbox, why = staging_of(target)
    if inbox is None:
        die(f"refused: {why}", 2)
    there, att = repo_path(target), attachments_of(path)
    dot = inbox.relative_to(there).parts[0]
    for p in [inbox / path.name] + ([inbox / att.name] if att else []):
        if p.exists():
            die(f"{target} already has {p.relative_to(there).as_posix()}", 2)
    text, fresh, changes = read_text(path), changes is not None, dict(changes or {})
    if dot != DIR and (to := item_header(text)[0].get("destination", "")).startswith(f"{DIR}/"):
        changes["destination"] = dot + to[len(DIR):]
    with tempfile.TemporaryDirectory() as tmp:
        draft = Path(tmp) / path.name
        write_text(draft, with_item_header(text, changes) if changes else text)
        if att:
            shutil.copytree(att, draft.parent / att.name)
        # A forwarded file was checked by the resolve that forwards it, and what it waits for may have landed there.
        if fresh and (wrong := item_problems(draft, {path.name})[0]):
            die(f"refused: {path.name}: {'; '.join(wrong)}", 2)
        if found := finds(there, draft.parent):
            die(f"refused: anyone can read {target}, and this holds what may not be named there, at "
                f"{'; '.join(found)}", 1)
        launcher = launcher_of(there)[0] if dot != DIR else ""
        if launcher:
            try:
                code, _, last = hear(there, launcher, ["staging", "intake", str(draft)])
            except subprocess.TimeoutExpired:
                die(f"{target}'s launcher gave no answer in time: see whether {path.name} is in its staging folder", 1)
            if code or not (inbox / path.name).is_file():
                die(f"refused by {target}'s launcher, `staging intake {path.name}` (exit {code}): {last}", 1)
        else:
            write_text(inbox / path.name, read_text(draft))
            if att:
                shutil.copytree(att, inbox / att.name)
    return inbox / path.name


def cmd_stage(args) -> int:
    """A copy of a file written outside any staging folder, in the staging folder of the repo it is for.
    The file stays: a folder that shares its name may hold more than attachments."""
    path = Path(args.file).expanduser().resolve()
    if not path.is_file():
        die(f"no file {args.file}", 2)
    if path.parent.parts[-2:] == ("project", "staging"):
        die(f"{path.name} is staged already: `jig staging resolve {shell_word(path.name)}` in that repo sends it to its target", 2)
    name = repo_matches(args.to)[0] if repo_entry(args.to) else args.to
    att, given = attachments_of(path), item_id_of(read_text(path, errors="replace"))
    dest = send(path, name, args.finds, {"target": name, "id": given or new_item_id()})
    print(f"staged {path.name}" + (f" and {att.name}/" if att else "") + f" in {dest.parent.as_posix()}/; resolve it in a session there.")
    return 0


def forward(root: Path, path: Path, head: dict, finds, held: list[str] | None = None, iid: str = "") -> int:
    """A staged file is resolved in its target. From here it moves into the target's own
    staging, the one place jig writes in another repo, after checking both sides agree."""
    target, att = head["target"], attachments_of(path)
    dest = send(path, target, finds)
    inbox = dest.parent.relative_to(repo_path(target)).as_posix()
    if held:
        # A held item leaves this trunk in one commit whose message is no end: it lives on in
        # TARGET, under its own id, and the roadmap here keeps holding it, read there.
        # Sent there first, so the text is always in one repo or the other.
        f = f"{STAGING}/{path.name}"
        git("rm", "-q", "-f", "--", f, check=True)
        fs = [f]
        if att:
            # Removed here only once the commit holds the forward; the commit names the folder only
            # where the last one has it.
            rel = f"{STAGING}/{att.name}"
            if git("ls-files", "--", rel):
                git("rm", "-r", "-q", "--cached", "--", rel, check=True)
            if in_head(rel):
                fs.append(rel)
        aside = set_aside(att) if att else None
        p = subprocess.run(["git", "commit", "-q", "-m", f"forward {path.name} to {repo_ref(target)} ({iid})", "--", *fs],
                           capture_output=True, text=True, encoding="utf-8")
        if p.returncode:
            dest.unlink()
            if att:
                shutil.rmtree(dest.parent / att.name)
                shutil.move(str(aside), att)
            die(f"the commit was refused, and is left staged for you to fix; {target}'s copy is taken back:\n"
                f"{p.stderr.strip() or p.stdout.strip()}", 1)
        if aside:
            shutil.rmtree(aside.parent)
        print(f"forwarded {path.name} ({iid}) to {target}'s {inbox}/, committed as "
              f"{git('rev-parse', '--short', 'HEAD')}; {', '.join(held)} hold{'s' if len(held) == 1 else ''} it "
              f"still, read in {target}. Resolve it in a session there.")
    else:
        path.unlink()
        if att:
            shutil.rmtree(att)
        print(f"forwarded {path.name}" + (f" and {att.name}/" if att else "") + f" to {target}'s {inbox}/; resolve it in a session there.")
    return 0


def built_by(root: Path, board: "Board", iid: str, finished: list[dict] | None = None) -> str:
    """What built a staged file, by what the tree holds now: a finished spec still in it (its close
    pending, or kept) naming its id IID on a `Source:` line, or a closed spec's note. "" for
    anything else."""
    for x in finished if finished is not None else finished_specs(Snapshot(board.trunk), board):
        text = read_text(root / x["spec"], errors="replace") if (root / x["spec"]).is_file() else ""
        if any(names_item(l, iid) for l in carried_lines(text)):
            return x["spec"]
    return note_carrying(Snapshot(board.trunk), iid)


def quiet_resolve(root: Path, f: Path, carrier: str) -> bool:
    """Whether `resolve` lands a staged file CARRIER built writing nothing: a story, request or
    report, which its spec carried. A decisions
    file never is: whether its job logged its entries
    is the hubnode's to read (the owner, 2026-11-18), so it stays, noted, for the hubnode."""
    head, _, problems = read_staged(f)
    if not carrier or problems or not addressed_here(head.get("target", ""), root):
        return False
    return head.get("kind") in ("user-story", "feature-request", "feedback")


def ensure_staging(root: Path) -> None:
    """.jig/project/staging/ always exists, so a chat has one folder to be granted; it holds only its
    .gitignore when empty."""
    ignore = (root / STAGING) / ".gitignore"
    if not ignore.exists():
        ignore.parent.mkdir(parents=True, exist_ok=True)
        write_text(ignore, f"# Staged files are never committed: see {RULES_DIR}/rules-staging.md.\n*\n!.gitignore\n")
