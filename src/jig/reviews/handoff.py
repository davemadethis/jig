"""Writing the handoff note, and closing the specs it finishes."""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from jig.base.paths import (
    CHANGELOG, CONFIG, DECISIONS_INDEX, DEFERRED_DIR, DIR, HANDOFFS, JOBS, PAGE_TEMPLATE, TEMPLATES,
    is_idea, is_record)
from jig.base.git import die, git, main_root, read_raw, write_raw
from jig.base.files import file_safe, python, read_text, write_text
from jig.board.board import Board
from jig.board.map import SYSTEMS
from jig.family.family import load_meta
from jig.items.items import is_item_id, is_spec, item_id_of
from jig.workflows.roles import STRIKES
from jig.systems.owners import (
    code_endings, doc_owners, ending_of, is_code, listing_ending, unanswered_ending)
from jig.pages.homes import guides_drawing_on, is_entry
from jig.pages.pages import page_in
from jig.pages.findings import findings_record
from jig.roadmap.plan import Snapshot, ensure_roadmap
from jig.roadmap.states import carried_lines, note_head
from jig.decisions.records import (
    REC, changed_decisions, entries_at, file_cite, id_number, log_entries)
from jig.reviews.sync import changed_since
from jig.reviews.steps import bug_stop, builder, job_chain, last_review, review_kind, review_marker
from jig.reviews.gate import pair_lines


def handoff_notes(branch: str, name: str) -> list[str]:
    """The notes a job has filed, read from its branch, oldest first: the record of a handoff
    is the note."""
    # The names `jig handoff` writes: <job>-<date>.md, then -2, -3 the same day. By name alone
    # "-" sorts before ".", putting the day's first note last; and job X-y's notes start "X-".
    note = re.compile(rf"{re.escape(file_safe(name))}-(\d{{4}}-\d{{2}}-\d{{2}})(?:-(\d+))?\.md")
    listing = git("ls-tree", "--name-only", branch, "--", f"{DIR}/process/handoffs/")
    found = [(m.group(1), int(m.group(2) or 1), n) for n in listing.splitlines()
             if (m := note.fullmatch(Path(n).name))
             and git("show", f"{branch}:{n}").split("\n", 1)[0] == f"# Handoff: {name}"]
    return [n for *_, n in sorted(found)]


NOTE = """# Handoff: {job}

Commit: {head}
Date: {today}
Spec: {spec}
{item}{partial}{replaces}Deferred: {deferred}
{ran}
## Built
<!-- what this delivers, in a few lines -->

## Done-when evidence
<!-- one line per spec item: the command run and what it printed. One more line names the
     test sections run, or says the change's touched set can't be named (a move or rename
     across the tree). Then one line for each existing test or check the branch changes, a line
     added inside a case or its setup included; a test it adds needs none:
     `<file> § <case or section>: <what changed> ← <source>`. A count names its command. -->

## Review
<!-- findings from the adversarial review, and what you did about each. One line per round:
     `Round N, <review> <range>: B blocking … taken: N should-fix, M optional; deferred: K`.
     Every finding not taken is a row of the Deferred file above, with its round, rank, where
     and reason [seen/assumed]; with none, delete that file and write `Deferred: none`. -->

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
{foldin}

## Shared files changed
<!-- each shared/common file, and why this job had to touch it -->

## Test by hand
<!-- what a person should click or watch -->

## Left
<!-- what remains on this job -->
"""


def foldin_lines(root: Path, board: Board, branch: str) -> str:
    """One line per documentation page covering the code this branch changed."""
    trunk = board.trunk
    base = trunk if branch and branch != trunk else "HEAD~1"
    rng = f"{trunk}...HEAD" if base == trunk else "HEAD~1..HEAD"
    # Both sides of a rename: the page that covered the old path describes it there.
    changed = [f for f in git("-c", "core.quotePath=false", "diff", "--name-only", "--no-renames",
                              rng).splitlines()
               if f and not f.startswith((".", f"{DIR}/"))]
    at_head = set(git("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", "HEAD").splitlines())
    # A file a system's code names is asked about whatever its type (sdkconfig, a devicetree
    # overlay); only product code is flagged when no page covers it.
    pages, unowned, endings = {}, [], {}
    ends, rec = code_endings(board.data), findings_record(board.data)
    mapped = bool(board.data.get("systems"))
    for f in changed:
        owners = [page_in(p, at_head) for p in doc_owners(board, f)]
        for page in owners:
            pages.setdefault(page, []).append(f)
        if not owners and is_code(f, ends) and f in at_head:
            unowned.append(f)
        # An ending no one has called code or not is asked while its file is written.
        elif not owners and mapped and f in at_head and unanswered_ending(f, ends, rec):
            endings.setdefault(ending_of(f), []).append(f)
    cited = decision_citers(root, trunk, rng)
    pairs = pair_lines(root, trunk, rng)
    if not pages and not unowned and not endings and not cited and not pairs:
        return "- [ ] no code changed — nothing to fold in"
    out = []
    for page in sorted(set(pages) | set(cited)):
        fs, ids = pages.get(page, []), cited.get(page, [])
        why = ([f"{len(fs)} file{'s' if len(fs) > 1 else ''}"] if fs else []) + ids
        out.append(f"- [ ] {page} — updated / no change because ___   ({', '.join(why)})")
    # A guide drawing on a page the change reached asks whether it is still true, as a page's line.
    for g, srcs in sorted(guides_drawing_on(root, sorted(pages)).items()):
        out.append(f"- [ ] {g} — guide, still true? updated / no change because ___   (draws on {', '.join(srcs)})")
    out += [f"- [ ] UNOWNED {f} — add to a system in {SYSTEMS} (a new system's page starts from {PAGE_TEMPLATE}), "
            "or no page needed because ___"
            for f in sorted(unowned)]
    out += [f"- [ ] ENDING {e} ({', '.join(fs[:3])}{' …' if len(fs) > 3 else ''}) — code ({listing_ending(e, board.data)}, "
            f'and give each file a system) or not code ("ending:{e}": "exception: <the owner\'s reason>" in {CONFIG} '
            "findings), answered on trunk by the hubnode: ___"
            for e, fs in sorted(endings.items())]
    return "\n".join(out + pairs)


def cmd_handoff(root: Path, args) -> int:
    board = Board.load(root)
    # A job's worktree: it says where the roadmap is written, and writes nothing.
    ensure_roadmap(root, board.trunk, write=False)
    branch = git("branch", "--show-current")
    name, job = board.job_for_branch(branch)
    if not name:
        name = branch or "work"          # solo: no job, the branch is the unit
    if (job or {}).get("draft"):
        die(f"{name} is a draft job: no handoff note. Its read is recorded with `jig reviewed`, then "
            f"the hubnode merges it")
    # The trunk checkout's jobs too: a gated state there can be uncommitted (`jig mark`'s own
    # commit refused, or a hand edit), and a note filed then would merge on the older note's
    # check. A copy that doesn't parse may hold just that edit, mid-write: wait for it.
    marked = None
    if job is not None:
        try:
            marked = (json.loads(read_text(main_root() / JOBS)).get(name) or {}).get("state")
        except FileNotFoundError:
            pass
        except (OSError, ValueError, AttributeError):
            die(f"the trunk checkout's {JOBS} doesn't parse: hand off once the hubnode's edit is done")
    if job is not None and "gated" in (job.get("state"), marked):
        # Gated covers the note it was gated on; a newer note would merge on that gate's check.
        die(f"{name} is gated on {board.trunk}: the hubnode marks it back (`jig mark {name} ready`) "
            "before a new handoff, which is gated again")
    if git("status", "--porcelain"):
        die("commit everything first: a handoff names one commit")
    head = git("rev-parse", "HEAD")
    # The review needn't be HEAD itself: a clean `jig sync` merge of a reviewed commit, or the
    # bookkeeping after it, adds nothing of the job's that a reviewer didn't see.
    chain = job_chain(head, board)
    found = last_review(chain)
    since = changed_since(found[0], head, board, review=True) if found else []
    # On a job the verdict is its reviewer's: the way on is a new reviewer, never a record made here.
    review = (f"`{python()} {DIR}/jig.py checkout review {name}`, and give what it prints to a new reviewer, which records it"
              if job is not None else "")
    if not found or since:
        if found:
            die(f"{', '.join(since[:5])} changed since the review of {found[0][:12]}: a fix or a "
                f"hand-resolved sync gets a review-change. Review `git diff {found[0][:12]}..HEAD` "
                f"(a sync: `git show --remerge-diff <merge>` and what follows it), then: "
                + (review or f"{python()} {DIR}/jig.py reviewed --change --tier N --effort N (the reviewer's)"))
        die("no adversarial review on record for this commit.\n"
            + (f"  {review}" if review else f"  Review {head[:12]}, then: {python()} {DIR}/jig.py reviewed"))
    reviewed, ran = found
    if isinstance(ran.get("blocking"), int) and ran["blocking"] > 0:
        held = builder(name, chain)
        if held.strikes >= STRIKES:
            die(f"the review of {reviewed[:12]} is strike {held.strikes}: {bug_stop(name, held)}")
        fixer = f"A new session, `{name} work {held.n}`," if held.handed else f"The {held.role}'s session"
        die(f"the review of {reviewed[:12]} recorded {ran['blocking']} blocking finding"
            f"{'s' if ran['blocking'] != 1 else ''}: Fix first. {fixer} fixes them, then "
            "a review-change records what is left: "
            + (review or f"{python()} {DIR}/jig.py reviewed --change --blocking <N> --tier N --effort N"))
    if not ran:
        # A record written before the log carried data: the marker holds what it ran at.
        marker = review_marker(root)
        lines = read_text(marker).splitlines() if marker.exists() else []
        if lines and lines[0].strip() == reviewed and len(lines) > 1 and lines[1].strip():
            ran = json.loads(lines[1])
    change = ran if review_kind(ran) == "change" else None
    if change:
        full = last_review(chain[chain.index(reviewed):], "full")
        ran = full[1] if full else {}
    (root / HANDOFFS).mkdir(parents=True, exist_ok=True)
    # handoff_notes reads these names back in order; a change here changes its pattern.
    path = root / HANDOFFS / f"{file_safe(name)}-{date.today().isoformat()}.md"
    i = 2
    while path.exists():
        path = root / HANDOFFS / f"{file_safe(name)}-{date.today().isoformat()}-{i}.md"
        i += 1
    # The roadmap matches a note to its spec by path from the repo root, so that is what is
    # written; a job's spec on the board stands in for a bare `jig handoff`.
    spec = args.spec or (job or {}).get("spec") or ""
    if spec:
        at = (Path.cwd() / spec).resolve()
        if not at.is_relative_to(root.resolve()):
            die(f"--spec {spec} is outside this repo: give the spec's path in it")
        spec = at.relative_to(root.resolve()).as_posix()
    # jig gate reads the Review lines back against the spec's Roles section.
    ran_lines = (f"Review: tier {ran['tier']}, effort {ran['effort']}\n" if "tier" in ran
                 else "Review: tier and effort not recorded\n")
    if ran.get("ran"):
        ran_lines += f"Ran: {ran['ran']}\n"
    if change:
        ran_lines += (f"Review-change: tier {change['tier']}, effort {change['effort']}\n"
                      if "tier" in change else "Review-change: tier and effort not recorded\n")
        if change.get("ran"):
            ran_lines += f"Review-change ran: {change['ran']}\n"
    # The job's untaken findings wait in a file of their own for the release's retro: the note
    # is a log, never edited, while that file is deleted once the retro settles it.
    deferred = root / DEFERRED_DIR / f"{file_safe(name)}.md"
    if not deferred.exists():
        deferred.parent.mkdir(parents=True, exist_ok=True)
        template = root / TEMPLATES / "deferred.md"
        text = read_text(template) if template.exists() else "# Deferred: <job>\n"
        write_text(deferred, text.replace("<job>", name, 1))
    earlier = handoff_notes("HEAD", name)
    # The spec's id: the roadmap reads its item done once a landed note that isn't partial names
    # it.
    iid = item_id_of(read_text(root / spec, errors="replace")) if spec and is_spec(spec) and (root / spec).is_file() else ""
    write_text(path, NOTE.format(job=name, head=head, today=date.today().isoformat(),
                                spec=spec or "(none)", ran=ran_lines, item=f"Id: {iid}\n" if iid else "",
                                deferred=deferred.relative_to(root).as_posix(),
                                replaces=f"Replaces: {earlier[-1]}\n" if earlier else "",
                                partial="Partial: yes\n" if args.partial else "",
                                foldin=foldin_lines(root, board, branch)))
    print(f"wrote {path.relative_to(root).as_posix()} and {deferred.relative_to(root).as_posix()}")
    if job is not None:
        print("Fill every heading, commit it, then tell the hubnode the job and the commit.")
    else:
        print(f"Fill every heading, commit it, then: {python()} {DIR}/jig.py gate")
    return 0


def decision_citers(root: Path, trunk: str, rng: str) -> dict[str, list[str]]:
    """Each page whose text cites a decision whose record RNG changed, with those ids: a
    metarepo's entry pages, or the docmap's pages anywhere else. An entry and the pages citing
    it are one home, and an entry is no file docmap can map. A passing mention is asked too:
    "no change because" answers it. The pages are trunk's, so a branch can't narrow them to
    escape the question."""
    meta = load_meta(trunk)
    changed = changed_decisions(root, rng)
    if not changed:
        return {}
    files = {e["id"]: e["file"] for e in log_entries(entries_at("HEAD", root))}
    head = git("-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", "HEAD", cwd=str(root))
    docmap = set((Board.load(root).data.get("docmap") or {})) if not meta else set()
    out: dict[str, list[str]] = {}
    for page in head.splitlines():
        if page == CHANGELOG or is_record(page) or is_idea(page) or page == DECISIONS_INDEX \
                or not (is_entry(page) if meta else page in docmap):
            continue
        text = git("show", f"HEAD:{page}", cwd=str(root))
        # A page cites a record by its file; whole ids too, by number: D-7 is not D-70, nor XD-7.
        hit = [d for d in sorted(changed) if (d in files and re.search(file_cite(files[d], page), text))
               or ((n := id_number(d)) is not None and re.search(rf"(?<![\w-]){re.escape(REC)}0*{n}(?![\w?-])", text))]
        if hit:
            out[page] = hit
    return out


def close_specs(finished: list[dict], snap: Snapshot) -> list[str]:
    """Remove each finished spec, its note naming its id in its header (`Id:`, after `Spec:`),
    which is how the roadmap reads it done: a job's bug spec closes onto its job's note, which
    gains its id. Staging itself is untouched: a staged file leaves only by `resolve` or `drop`.
    Stages the changes in the trunk checkout; returns what it did, a line each."""
    root, out = main_root(), []
    for x in finished:
        f, note = x["spec"], x["note"]
        text = snap.show(f)
        iid = item_id_of(text)
        carry = x.get("carry", note)
        if carry:
            body = read_raw(root / carry)
            head = note_head(body)
            add = [f"Id: {iid}"] if is_item_id(iid) and iid not in re.findall(r"^Id: (\S+)", head, re.M) else []
            # Each staged file the spec carried, by its `Source:` line naming the file's id: the
            # note keeps the line, where `resolve` then finds it.
            add += [l for l in carried_lines(text, iid) if l not in head.splitlines()]
            if add:
                # After the Spec: line and any Id: lines already under it, a note's header order.
                body = re.sub(r"^(Spec: .*\n(?:Id: .*\n)*)", lambda m: m.group(1) + "".join(f"{l}\n" for l in add),
                              body, count=1, flags=re.M)
                write_raw(root / carry, body)
                git("add", "--", carry, check=True, cwd=str(root))
        # -f: mid-merge the spec is staged from the job, as a new file.
        git("rm", "-q", "-f", "--", f, check=True, cwd=str(root))
        out.append(f"closed {f}")
    return out
