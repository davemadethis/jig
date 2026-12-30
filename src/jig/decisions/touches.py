"""Which decisions touch a page, and which pairs a reader must see together."""
from __future__ import annotations

import re
from pathlib import Path

from jig.base.paths import DECISIONS, GLOSSARY, IDEAS, RULES_DIR
from jig.base.git import body_now, die, main_root
from jig.board.board import Board, config_at, trunk_show
from jig.family.family import (
    FamilyRecord, family_record, kind_of, links_of, load_meta, load_para, meta_checkout, meta_trunk)
from jig.family.names import this_repo_names
from jig.systems.forms import page_folder, page_forms, reference_file, same_page
from jig.pages.glossary import BASIC_TERMS, glossary_terms
from jig.decisions.records import (
    decision_id, entries_at, holds_now, log_entries, norm_id, read_entries_text, record_text,
    removed_entry, status_parts)

# Two entries that rule on one situation differently contradict each other, and only a reader
# can tell. jig.py picks the pairs a reader must see side by side: entries whose Touches lines
# name the same page, or a page and one below it. It never judges a pair.

SELF = "."     # this repo, in a page key
META_KEY = "meta"   # a pararepo's metarepo, in a page key

# `Touches: none — <reason>`: an entry that rules on no page or term, such as a rule for the whole
# repo. The whole line, so a reason may hold commas; it peers with nothing. A line that starts
# with the word none in any other shape is an attempt at it, refused with this form.
NONE_ATTEMPT = re.compile(r"`?none\b", re.I)
TOUCHES_NONE = re.compile(r"none (?:—|-) (\S.*)$")
NONE_FORM = "`- **Touches:** none — <reason>`"


def touches_line(block: str) -> str | None:
    """The text after `Touches:` on the line right under an entry's status line; None when it
    has no such line."""
    lines = [l.strip() for l in block.splitlines()[1:] if l.strip()]
    m = re.match(r"Touches:(.*)$", lines[1]) if len(lines) > 1 else None
    return m.group(1).strip() if m else None


def touches_none(block: str) -> str | None:
    """An entry's reason when its Touches line starts with the word none: the reason of
    `none — <reason>`, or empty when the line has any other shape. None for any other line."""
    line = touches_line(block)
    if line is None or not NONE_ATTEMPT.match(line):
        return None
    m = TOUCHES_NONE.match(line)
    return m.group(1).strip().rstrip(".").strip() if m else ""


def pointer_shaped(piece: str) -> bool:
    """Whether a comma-separated piece of a Touches line is a pointer: a path, no blank in it,
    ending .md, then perhaps ` § <term>`."""
    page, _ = pointer_term(piece.strip().strip("`").strip())
    return bool(page) and " " not in page and page.endswith(".md")


def decisions_on_page(root: Path, page: str) -> int:
    """`jig decision --page PAGE`: each record in force whose Touches names PAGE, or a term on it
    (`PAGE § <term>`), whole, in number order: what rules on the page, asked of jig rather than
    read record by record."""
    page = page.strip().removeprefix("./")
    entries = [e for e in live_entries(read_entries_text(root)) if e["section"] != IDEAS]
    hits = [e for e in entries if any(pointer_term(t)[0] == page for t in entry_touches(e["block"]) or [])]
    if not hits:
        print(f"no decision record in force names {page} in its Touches")
        return 0
    print("\n\n".join(record_text(root, e) for e in hits))
    return 0


def entry_touches(block: str) -> list[str] | None:
    """The pointers on an entry's `Touches:` line, the line right under its status line; None
    when it has no such line, and none for a line starting with the word none. A term may hold
    a comma: a piece after a term's that is no pointer joins it. A term's pointer is written
    `<page> § <term>`, the form a pair line names it in."""
    line = touches_line(block)
    if line is None:
        return None
    if touches_none(block) is not None:
        return []
    out: list[str] = []
    for x in line.split(","):
        x = x.strip().strip("`").strip()
        if out and "§" in out[-1] and x and not pointer_shaped(x) and not NONE_ATTEMPT.match(x):
            out[-1] += ", " + x
        else:
            out.append(x)
    out = [p.rstrip(".").strip() for p in out if p]
    return [f"{pg} § {t}" if "§" in p else p for p in out for pg, t in [pointer_term(p)]]


def pointer_term(path: str) -> tuple[str, str]:
    """(page, term) for a pointer's path: `docs/glossary.md § products` names one glossary term,
    the shared vocabulary an entry about naming or a genre rules on. Term empty for a page."""
    page, _, term = path.partition("§")
    return page.strip(), term.strip()


def rule_sentence(block: str) -> str:
    """A record's first sentence under Decision, or an idea's under Question: what it rules or
    asks; else an entry's first body sentence, after its status and Touches lines."""
    lines = [l.strip() for l in block.splitlines()[1:] if l.strip()]
    for head in ("#### Decision", "#### Question"):
        if head in lines:
            lines = lines[lines.index(head) + 1:]
            lines = lines[:next((i for i, l in enumerate(lines) if l.startswith("#### ")), len(lines))]
            break
    else:
        lines = lines[2:] if entry_touches(block) is not None else lines[1:]
    body = lines
    text = " ".join(body)
    m = re.match(r"(.+?[.!?])(?=\s|$)", text)
    return (m.group(1) if m else text)[:240]


def page_key(path: str) -> str:
    """A page by what it stands for, so its flat and folder forms are one: docs/a/b for
    docs/a/b.md and docs/a/b/b.md alike."""
    if path.startswith("docs/") and path.endswith(".md") and not reference_file(path):
        return page_folder(path)
    return path


def touched_repo(ptr: str, names: dict[str, str]) -> tuple[str, str]:
    """(repo key, path) for a pointer, in the forms rules-decisions.md gives a Touches line: `<repo>:<path>`,
    `<repo>/<path>`, or a path of the writer's own (key ''). `docs/…` is always a path: a repo
    named docs is reached as `docs:<path>`. A `<repo>:` NAMES doesn't know keys as `?<repo>`."""
    m = re.match(r"([\w.-]+):(.+)$", ptr)
    if m:
        return names.get(m.group(1).casefold(), f"?{m.group(1)}"), m.group(2)
    head, _, rest = ptr.partition("/")
    if rest and head != "docs" and head.casefold() in names:
        return names[head.casefold()], rest
    return "", ptr


def touch_key(ptr: str, writer: str, names: dict[str, str]) -> tuple[str, str]:
    """(repo, page key) for a pointer written in WRITER's log. A glossary term keys as a page
    below the glossary, so two entries meet on one term, and a pointer to the whole glossary
    meets every term; a term never meets the pages of its genre (owner, bug-touches-abstract)."""
    repo, path = touched_repo(ptr, names)
    page, term = pointer_term(path)
    key = page_key(page)
    if term:
        key += "/§" + " ".join(term.casefold().replace("/", " ").split())
    return repo or writer, key


def keys_meet(a: tuple[str, str], b: tuple[str, str]) -> bool:
    """One page, or one page above the other: a page's folder holds the pages below it, as
    pages_above climbs."""
    return a[0] == b[0] and (a[1] == b[1] or a[1].startswith(b[1] + "/") or b[1].startswith(a[1] + "/"))


def superseded_ids(entry: dict) -> set[str]:
    return set((status_parts(entry["status"]) or ("", "", "", []))[3])


def live_entries(text: str) -> list[dict]:
    """The log's entries no other entry in it supersedes: a superseded one rules nothing now."""
    entries = log_entries(text)
    gone = {s for e in entries for s in superseded_ids(e)}
    return [e for e in entries if e["id"] not in gone]


def touch_names(root: Path, trunk: str) -> dict[str, str]:
    """The repo names a pointer may carry, each to its key: this repo's own, a pararepo's
    metarepo, a metarepo's registered pararepos."""
    names = {n.casefold(): SELF for n in this_repo_names(root) - {"this"}}
    conf = config_at(trunk)
    kind = kind_of(conf)
    if kind == "ortho":
        return names
    rec = family_record(main_root(), conf)
    if kind == "para":
        # As its config spells it too: the config travels, and this machine's name for it may differ.
        names.update({n.casefold(): META_KEY for n in (rec.head, links_of(conf).head)})
    for p in rec.members if rec.head == rec.me else ():
        names.setdefault(p.casefold(), p)
    return names


def peer_logs(root: Path, trunk: str) -> tuple[list[tuple[str, str, str]], list[str]]:
    """Every other repo's log whose entries can be peers, as (key of the repo that wrote it, how
    a line names it, its text): a pararepo's metarepo's, a metarepo's registered pararepos', each on
    its trunk. And one line per log that could not be read."""
    logs, unread = [], []
    para, meta = load_para(trunk), load_meta(trunk)
    if para:
        loc = meta_checkout(root, para)
        if loc and (text := entries_at(meta_trunk(loc), loc)):
            logs.append((META_KEY, f"{para['metarepo']}/{DECISIONS}", text))
        else:
            unread.append(f"{para['metarepo']}, which " + ("has no log in .jig on its trunk" if loc else "can't be reached here (`jig repos`)"))
    rec = family_record(main_root(), config_at(trunk)) if meta else FamilyRecord("")
    for p in rec.members:
        loc = rec.repos[p]
        text = entries_at(Board.trunk_name(loc), str(loc))
        if text:
            logs.append((p, f"{p}/{DECISIONS}", text))
    return logs, unread


def touching_entries(text: str, writer: str, label: str,
                     names: dict[str, str]) -> list[dict]:
    """A log's live entries, each with its pointers and page keys. An idea is labelled with the
    ideas folder, so a reader sees it is not decided."""
    out = []
    for e in live_entries(text):
        ptrs = entry_touches(e["block"]) or []
        here = label[:-len(DECISIONS)] + IDEAS if e["section"] == IDEAS and label.endswith(DECISIONS) else label
        out.append({**e, "label": here, "writer": writer, "pointers": ptrs,
                    "keys": [touch_key(p, writer, names) for p in ptrs]})
    return out


def touching(root: Path, trunk: str, own: str) -> tuple[list[dict], list[str]]:
    """Every live entry in this repo's log OWN and in every peer log, and the logs not read."""
    names = touch_names(root, trunk)
    logs, unread = peer_logs(root, trunk)
    out = touching_entries(own, SELF, DECISIONS, names)
    for writer, label, text in logs:
        out += touching_entries(text, writer, label, names)
    return out, unread


def peers_of(entry: dict, every: list[dict]) -> list[tuple[dict, str]]:
    """ENTRY's peers, each with the pointer of ENTRY's they meet on. Not itself, nor what it
    supersedes or what supersedes it: a chain is one decision over time."""
    out = []
    for o in every:
        if o["writer"] == entry["writer"] and (o["id"] == entry["id"] or o["id"] in superseded_ids(entry)
                                               or entry["id"] in superseded_ids(o)):
            continue
        hit = next((p for p, k in zip(entry["pointers"], entry["keys"])
                    if any(keys_meet(k, ok) for ok in o["keys"])), None)
        if hit:
            out.append((o, hit))
    return out


def pair_line(entry: str, label: str, ids: list[str], ptr: str, answer: str = "___") -> str:
    return f"- [ ] {entry} vs {label} § {', '.join(ids)} ({ptr}): {answer}"


def touched_term(path: str, term: str, repo: str, meta_loc: Path | None, staged: bool) -> str:
    """Why a `§` pointer on a Touches line isn't one glossary term, or ''. Only the glossary:
    a § on another page would break when an ordinary heading is renamed. The term is matched
    whole, so two entries spelling it alike meet as peers."""
    if repo.startswith("?"):
        return f"names {repo[1:]}, which is no repo jig knows here"
    if path != GLOSSARY or not term:
        return f"is no glossary term: § names a term of {GLOSSARY}, `{GLOSSARY} § <term>`"
    if "(" in term or ")" in term:
        # A pair line names the pointer in parentheses: a term holding one can't be read back.
        return "is a term with a parenthesis, which a pointer can't name: name the page"
    if repo == META_KEY:
        if meta_loc is None:
            return ""
        text = trunk_show(meta_loc, GLOSSARY) or ""
        where = "the metarepo's glossary"
    elif repo not in ("", SELF):
        return "is a pararepo's page: a metarepo names only its own"
    else:
        text, where = body_now(GLOSSARY, staged) or "", GLOSSARY
    have = {t.casefold() for t in glossary_terms(text)}
    return "" if term.casefold() in have else f"is no term in {where}: add `### {term}` under `# {BASIC_TERMS}` there, or name a term it has"


def touches_problems(old: str, new: str, trunk: str, staged: bool) -> list[str]:
    """M2: a record or idea added or changed names the pages it touches, and each is a docs
    page. One as trunk has it is left alone until it changes."""
    root = Path.cwd()
    names = touch_names(root, trunk)
    para, meta = load_para(trunk), load_meta(trunk)
    meta_loc = meta_checkout(root, para) if para else None
    docmap = list((Board.load(root).data.get("docmap") or {})) if not meta else []
    # Judged on what the record says, not on the status the log's reader renders from others.
    said = lambda e: (e["file"], entry_touches(e["block"]), touches_none(e["block"]))
    was = {e["id"]: said(e) for e in log_entries(old)}
    out = []
    for e in log_entries(new):
        if was.get(e["id"]) == said(e):
            continue
        at = e["file"]
        ptrs = entry_touches(e["block"])
        reason = touches_none(e["block"])
        if reason is not None:
            if not re.search(r"\w", reason):
                out.append(f"M2 {at} touches none in no shape jig reads: write it {NONE_FORM}, "
                           f"an em dash or ` - ` before the reason ({RULES_DIR}/rules-decisions.md, Decision records)")
            elif any(pointer_shaped(x) for x in reason.split(",")):
                out.append(f"M2 {at} mixes none with pages: {NONE_FORM} is the whole line, "
                           f"or name only the pages")
            continue
        if not ptrs:
            shared = f"`{para['metarepo']}/docs/<genre>/<page>.md` for what it shares, " if para else ""
            out.append(f"M2 {at} names no page it touches: `- **Touches:** "
                       f"{shared}docs/<page>.md`, a term as `{GLOSSARY} § <term>`, or `none — <reason>` "
                       f"({RULES_DIR}/rules-decisions.md, Decision records)")
            continue
        for p in ptrs:
            repo, path = touched_repo(p, names)
            path, term = pointer_term(path)
            docs = path.startswith("docs/") and path.endswith(".md")
            if NONE_ATTEMPT.match(p) and not docs:
                why = f"is no docs page: {NONE_FORM} is the whole line, never one of its pointers"
            elif term or "§" in p:
                why = touched_term(path, term, repo, meta_loc, staged)
            elif repo.startswith("?"):
                why = f"names {repo[1:]}, which is no repo jig knows here"
            elif repo == META_KEY:
                # With the metarepo out of reach, only its shape.
                why = ("" if docs and (meta_loc is None or any(trunk_show(meta_loc, f) for f in page_forms(path)))
                       else "is no page in the metarepo")
            elif repo not in ("", SELF):
                why = "is a pararepo's page: a metarepo names only its own"
            elif not (docs or any(same_page(k, path) for k in docmap)):
                why = "is no docs page: a page under docs/" + ("" if meta else " or a system's page")
            else:
                why = "" if any(body_now(f, staged) for f in page_forms(path)) else "is no page here"
            if why:
                out.append(f"M2 {at} touches {p}, which {why}" if why.startswith("is")
                           else f"M2 {at} touches {p}: it {why}")
    return out


def start_entry(root: Path, want: str, logs: list[tuple[str, str, str]], every: list[dict],
                names: dict[str, str], unread: list[str]) -> tuple[dict, str]:
    """The entry `--peers` starts from, and a line saying it hopped to a successor or ''.
    `<repo>/<id>` reads that repo's log; a plain id this log first, since review asks about the
    diff's own entries, then the one other log that holds it. LOGS are (writer, label, text),
    this repo's first. Two other logs holding it is a refusal naming each `<repo>/<id>`."""
    head, _, rest = want.rpartition("/")
    if head:
        if head.casefold() not in names:
            die(f"no repo {head} here: a `<repo>/<id>` names this repo, its metarepo or a pararepo `jig repos` lists", 1)
        key = names[head.casefold()]
        logs, want = [lg for lg in logs if lg[0] == key], norm_id(rest)
        if not logs:
            die(f"{head}'s log was not read for peers:" + "".join(f"\nnot read: {u}" for u in unread), 1)
        every = [e for e in every if e["writer"] == key]
    else:
        want = norm_id(want)
    searched = [label for _, label, _ in logs]

    def held(writer: str) -> dict | None:
        es = [e for e in every if e["writer"] == writer]
        return next((e for e in es if e["id"] == want), None) or \
            next((e for e in es if decision_id(e["id"]) == decision_id(want)), None)

    if logs[0][0] == SELF:
        if found := held(SELF):
            return found, ""
        # An id this repo superseded or removed is ours: another log's entry with the same number
        # is a different decision, so it is refused here as `jig decision` reads it.
        if (by := holds_now(want, logs[0][2], "HEAD", str(root))) and "/" in by:
            die(f"{want} moved to {by}: its peers are read there", 1)
        if by:
            die(f"{want} is superseded; what holds now is {by}: `jig decision {by} --peers`", 1)
        if removed_entry(want, cwd=str(root)):
            die(f"{want} was an idea, deleted from {IDEAS}/: `jig decision {want}` reads it", 1)
    others = [lg for lg in logs if lg[0] != SELF]
    hits = [(h, "") for w, _, _ in others if (h := held(w))]
    if not hits:
        # A superseded entry is removed from its log: start from the entry holding in its place.
        for w, label, text in others:
            if (by := holds_now(want, text)) and (h := next((e for e in every if e["writer"] == w and e["id"] == by), None)):
                hits.append((h, f"{label} § {want} is superseded; starting from {by}, which holds now."))
    if len(hits) == 1:
        return hits[0]
    if hits:
        die(f"{want} is in more than one log; name one: "
            + ", ".join(f"{h['label'].removesuffix('/' + DECISIONS).removesuffix('/' + IDEAS)}/{h['id']}" for h, _ in hits), 1)
    die(f"no record in force {want} in " + ", ".join(searched)
        + "".join(f"\nnot read: {u}" for u in unread), 1)


def cmd_peers(root: Path, args) -> int:
    """`jig decision <id> --peers`: the entries a reader should read beside this one."""
    board = Board.load(root)
    names = touch_names(root, board.trunk)
    others, unread = peer_logs(root, board.trunk)
    logs = [(SELF, DECISIONS, read_entries_text(root))] + others
    every = [e for w, label, text in logs
             for e in touching_entries(text, w, label, names)]
    entry, hopped = start_entry(root, args.id, logs, every, names, unread)
    print(f"{entry['id']} {entry['title']}" if entry["writer"] == SELF
          else f"{entry['label']} § {entry['id']} {entry['title']}")
    print(f"  {rule_sentence(entry['block'])}")
    if hopped:
        print(hopped)
    if not entry["pointers"]:
        reason = touches_none(entry["block"])
        print(f"\n{entry['id']} touches no page ({reason}), so it has no peers." if reason
              else f"\n{entry['id']} has no Touches line, so no peers can be found.")
        return 0
    found = peers_of(entry, every)
    print(f"\nPeers ({len(found)}):" if found else "\nNo peers.")
    for o, ptr in found:
        idea = ", an idea" if o["section"] == IDEAS else ""
        print(f"  {o['label']} § {o['id']} {o['title']} ({ptr}{idea})")
        print(f"      {rule_sentence(o['block'])}")
    for u in unread:
        print(f"not read: {u}")
    return 0


def placement_hints(root: Path, trunk: str) -> list[str]:
    """In a metarepo: each of its pages two pararepos' entries touch while none of its own
    does. A ruling two repos share is probably the metarepo's."""
    if not load_meta(trunk):
        return []
    every, _ = touching(root, trunk, read_entries_text(root))
    ours = [k for e in every if e["writer"] == SELF for k in e["keys"]]
    by_page: dict[str, set[str]] = {}
    for e in every:
        for k in e["keys"]:
            if e["writer"] != SELF and k[0] == SELF:
                by_page.setdefault(k[1], set()).add(e["writer"])
    # A term keys as docs/glossary/§<term>: shown as the pointer that names it.
    return [f"{page.replace('/§', '.md § ', 1)}: {', '.join(sorted(ws))} rule on it, and no entry here does"
            for page, ws in sorted(by_page.items())
            if len(ws) > 1 and not any(keys_meet((SELF, page), k) for k in ours)]


def untouched_entries(root: Path, trunk: str) -> list[tuple[str, str]]:
    """`jig update`: each live entry or idea with no Touches line, for the backfill, with the
    file it is in: an idea folded from an old log's ## Open may have none."""
    return [(e["file"], f"{e['id']} {e['title']}") for e in live_entries(read_entries_text(root))
            if entry_touches(e["block"]) is None]
