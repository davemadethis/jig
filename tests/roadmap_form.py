"""The roadmap as Markdown, the form smoke's fixtures say a roadmap in. tests/roadmap.py runs this
file inside jig's own namespace, so each name here reads jig's. Nothing in jig reads this form."""

# Unindented, so a nested note under a scope is never a scope; no space or `/` in the name,
# since the id is <phase>/<scope> and is written on one line in specs.
SCOPE_LINE = re.compile(r"- `?([A-Za-z0-9][\w.-]*)`?(?::\s*(.*))?")


# `(after alpha/host, beta)` at the end of a scope: what the scope waits on. A line of its own in a phase's note is
# the phase's, and applies to each of its scopes. A ref is `<phase>/<scope>` or `<phase>`.
AFTER = re.compile(r"\s*\(after(?:\s+([^()]*))?\)\s*$")

# `(needed by App alpha/pairing)` on a scope, or a line of its own in a phase: the waits on
# it this section confirms. Another product's `(after …)` it doesn't confirm is flagged for the
# owner, never blocking: the owner, 2026-11-21, asked jig to flag them for the owner to rule on.
NEEDED = re.compile(r"\s*\(needed by(?:\s+([^()]*))?\)\s*$")

def split_waits(what: str) -> tuple[str, list[str] | None, list[str] | None]:
    """(text, after refs, needed-by refs): the trailing `(after …)` and `(needed by …)`, in any
    order, split off; None for one not written. Peeled in a loop, so neither can hide the other as
    plain text; one written twice is read whole, and repeated_waits names it for the hook to refuse."""
    head, after, needed = what, None, None
    while True:
        if a := AFTER.search(head):
            after, head = refs_of(a.group(1)) + (after or []), head[:a.start()]
        elif n := NEEDED.search(head):
            needed, head = refs_of(n.group(1)) + (needed or []), head[:n.start()]
        else:
            break
    return (what if after is None and needed is None else head.rstrip()), after, needed

def phase_waits(line: str) -> tuple[list[str] | None, list[str] | None] | None:
    """(after refs, needed-by refs) when LINE is nothing but `(after …)` and `(needed by …)`, in
    either order, as a phase writes its own: None for any other line, which is note prose."""
    head, after, needed = split_waits(line.strip())
    return (after, needed) if not head.strip() and (after is not None or needed is not None) else None


# A heading the notation refuses: No phase is the one list for work with no phase.
UP_NEXT = "Up next"


def repeated_waits(what: str) -> list[str]:
    """Each of `(after …)` and `(needed by …)` that WHAT's tail writes twice: one names all it
    holds, so a second is refused rather than half-read."""
    head, seen, out = what, set(), []
    while True:
        kind = ""
        for k, rx in (("after", AFTER), ("needed by", NEEDED)):
            if m := rx.search(head):
                kind, head = k, head[:m.start()]
                break
        if not kind:
            return out
        if kind in seen and kind not in out:
            out.append(kind)
        seen.add(kind)


def parse_no_phase(text: str, problems: list[str] | None = None) -> list[dict]:
    """The one list's items, each {id, sid, what, after, line}, in file order: WHAT
    without its waits, and SID its `<list>/<id>` key."""
    return parse_section(text, NO_PHASE, problems)


def parse_section(text: str, section: str, problems: list[str] | None = None) -> list[dict]:
    """An old roadmap.md's reserved section's items, its waits split off,
    each with the heading of its LIST, which is its id's first part. The conversion's alone."""
    problems = [] if problems is None else problems
    shape = "<what it is>"
    items: list[dict] = []
    inside, fence, at = False, False, section
    last = None     # the item an indented line hangs under: one of this list, or none yet
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw.rstrip()
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        if m := re.match(r"##\s+(.+?)$", line):
            inside = is_list_heading(m.group(1), section)
            at = m.group(1).strip()
            last = None
            continue
        if inside and line.strip() and line[0] in " \t":
            # Lines nested under an item (fold_up_next kept them) are its text. One before its
            # list's first item hangs under nothing: the conversion's check names it.
            if last is not None:
                last["more"].append(line)
            continue
        if not inside or not line.strip() or line[0] in " \t":
            continue
        m = SCOPE_LINE.fullmatch(line)
        if not m and re.fullmatch(r"(?i)(exit when|scopes):", line.strip()):
            # A phase already called this reads as the reserved section, so say why it changed.
            problems.append(f"line {n}: ## {at} is a reserved section, not a phase: rename "
                            f"the phase to keep its {line.strip()}")
            continue
        if not m:
            problems.append(f"line {n}: not a {at} item (- `<id>`: {shape}, "
                            f"unindented): {line.strip()}")
            continue
        what, refs, needed = split_waits((m.group(2) or "").strip())
        for kind in repeated_waits((m.group(2) or "").strip()):
            problems.append(f"line {n}: {at} item {m.group(1)} has a second ({kind} …): one names all it holds")
        if any(i["sid"] == f"{at}/{m.group(1)}" for i in items):
            problems.append(f"line {n}: {at} item {m.group(1)} appears twice")
        if refs == []:
            problems.append(f"line {n}: {at} item {m.group(1)} has (after …) naming nothing")
        items.append({"id": m.group(1), "sid": f"{at}/{m.group(1)}", "what": what,
                      "after": refs or [], "needed": needed or [], "line": n, "list": at,
                      "more": []})
        last = items[-1]
    return items


def parse_roadmap(text: str, problems: list[str] | None = None) -> list[dict]:
    """An old roadmap.md's phases in file order, each {name, exit: [(ticked, text)], scopes:
    [(id, what)]}, for the conversion alone: roadmap.json is read by roadmap_phases.
    Anything it can't read is added to PROBLEMS by line, never dropped quietly: a scope lost
    to a typo would read as a phase with less work in it. Fenced code is skipped, so a roadmap
    that quotes an example doesn't grow phases. `## No phase` is no phase: parse_no_phase
    reads it; an old `## Up next` is reported, for `jig update` to fold. A phase's note is the
    prose before its first list or box, fences kept: a box there stays unparsed, as before notes, so it never shows under a done phase.
    PRE holds every line above `Exit when:` and `Scopes:`, each with whether a fence holds it:
    the note the conversion carries whole."""
    problems = [] if problems is None else problems
    phases: list[dict] = []
    part, fence, ids, skip = "", False, set(), False
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw.rstrip()
        in_pre = phases and not skip and not part
        in_note = in_pre and phases[-1]["noting"]
        if line.lstrip().startswith("```"):
            fence = not fence
            if in_note:
                phases[-1]["note"].append(line)
            if in_pre:
                phases[-1]["pre"].append((line, True))
            continue
        if fence:
            if in_note:
                phases[-1]["note"].append(line)
            if in_pre:
                phases[-1]["pre"].append((line, True))
            continue
        if in_pre and not re.match(r"##\s+", line) and not re.fullmatch(r"(?i)(exit when|scopes):", line.strip()):
            # Every line above Exit when: and Scopes:, list or not: an old roadmap.md's note whole.
            phases[-1]["pre"].append((line, False))
        if m := re.match(r"##\s+(.+?)$", line):
            skip = m.group(1).strip().lower() in RESERVED or is_list_heading(m.group(1))
            if m.group(1).strip().lower() == UP_NEXT.lower():
                problems.append(f"line {n}: ## {UP_NEXT} is folded into ## {NO_PHASE}, the one list "
                                f"for work with no phase: move its items there")
            if skip:
                continue
            if any(p["name"] == m.group(1) for p in phases):
                problems.append(f"line {n}: phase {m.group(1)} appears twice")
            phases.append({"name": m.group(1), "exit": [], "scopes": [], "line": n, "headed": False,
                           "note": [], "noting": True, "pre": [], "after": [], "after_line": 0, "after_of": {},
                           "needed": [], "needed_of": {}})
            part = ""
        elif skip or not phases:
            continue
        elif part != "scopes" and (w := phase_waits(line)):
            # The phase's waits, read wherever they sit outside Scopes:, `(after …)` and
            # `(needed by …)` on one line or two, so none is ever dropped as note prose and its
            # scopes offered as free work.
            after, needed = w
            name = phases[-1]["name"]
            if in_note:
                phases[-1]["note"].append(line)
            for kind in repeated_waits(line.strip()):
                problems.append(f"line {n}: phase {name} has a second ({kind} …): one names all it holds")
            if after is not None:
                if phases[-1]["after_line"]:
                    problems.append(f"line {n}: phase {name} has a second (after …) line: one line names "
                                    "all it waits on")
                phases[-1]["after"], phases[-1]["after_line"] = after, n
                if not after:
                    problems.append(f"line {n}: phase {name} has (after …) naming nothing")
            if needed is not None:
                if phases[-1].get("needed_line"):
                    problems.append(f"line {n}: phase {name} has a second (needed by …) line: one line "
                                    "names all that waits on it")
                phases[-1]["needed"], phases[-1]["needed_line"] = needed, n
        elif not part and re.match(r"\s*[-*+] ", line):
            phases[-1]["noting"] = False
        elif not part and phases[-1]["noting"] and not re.fullmatch(r"(?i)(exit when|scopes):", line.strip()):
            phases[-1]["note"].append(line)
        elif re.fullmatch(r"(?i)exit when:", line.strip()):
            part, phases[-1]["headed"], phases[-1]["has_exit"] = "exit", True, True
        elif re.fullmatch(r"(?i)scopes:", line.strip()):
            part, phases[-1]["headed"] = "scopes", True
        elif part == "exit" and (m := re.match(r"\s*- \[([ xX])\]\s*(.*)", line)):
            phases[-1]["exit"].append((m.group(1) != " ", m.group(2).strip()))
        elif part == "scopes" and line.strip():
            m = SCOPE_LINE.fullmatch(line)
            if not m:
                problems.append(f"line {n}: not a scope (- `<scope>`: <what it is>, unindented, "
                                f"its name with no space or /): {line.strip()}")
                continue
            sid = f"{phases[-1]['name']}/{m.group(1)}"
            if sid in ids:
                problems.append(f"line {n}: scope {sid} appears twice")
            ids.add(sid)
            what, refs, needed = split_waits((m.group(2) or "").strip())
            for kind in repeated_waits((m.group(2) or "").strip()):
                problems.append(f"line {n}: scope {sid} has a second ({kind} …): one names all it holds")
            if refs is not None:
                phases[-1]["after_of"][sid] = (refs, n)
                if not refs:
                    problems.append(f"line {n}: scope {sid} has (after …) naming nothing")
            if needed:
                phases[-1]["needed_of"][sid] = needed
            phases[-1]["scopes"].append((sid, what))
    for p in phases:
        del p["noting"]
        p["note"] = "\n".join(p["note"]).strip("\n").splitlines()
        if not p["headed"]:
            problems.append(f"line {p['line']}: phase {p['name']} has neither `Exit when:` nor "
                            f"`Scopes:` (every `## ` heading but ## {NO_PHASE} is a phase)")
    return phases


def item_said(i: dict) -> str:
    """An item's text with where it stopped and when, as rig, the reading list and a person read it."""
    return "; ".join([str(i.get("text") or "")] + [x for x in (
        f"stops at {i['stopped_at']}" if i.get("stopped_at") else "",
        f"parked {i['parked']}" if i.get("parked") else "") if x])


def waits_said(rec: dict) -> str:
    return " ".join(f"({kind} {', '.join(rec[key])})" for kind, key in
                    (("after", "after"), ("needed by", "needed_by"))
                    if rec.get(key))


def record_line(rec: dict, text: str) -> str:
    body = " ".join(x for x in (text, waits_said(rec)) if x)
    return f"- `{rec.get('id', '')}`" + (f": {body}" if body else "")


def roadmap_md(data: dict) -> str:
    """DATA in the old roadmap.md's form, for the conversion's own check alone: a phase per
    heading, `<product> <name>` where it has a product, its note, its waits, `Exit when:` and
    `Scopes:`, then each list. A text's lines after its first follow its line, as an old item's
    nested lines did. Never read back: the file is JSON."""
    out = ["# Roadmap"]

    def lines_of(rec: dict, first: str, text: str) -> list[str]:
        rest = text.split("\n")[1:]
        return [record_line(rec, first)] + rest
    for p in data.get("phases") or []:
        if not isinstance(p, dict):
            continue
        out += ["", f"## {phase_key(p)}"]
        if p.get("note"):
            out += ["", *str(p["note"]).split("\n")]
        out += [f"({k} {', '.join(p[key])})" for k, key in (("after", "after"), ("needed by", "needed_by"))
                if p.get(key)]
        if "exit" in p:
            out += ["", "Exit when:"] + [f"- [{'x' if e.get('done') else ' '}] {e.get('text', '')}"
                                         for e in p["exit"] if isinstance(e, dict)]
        if "scopes" in p:
            out += ["", "Scopes:"]
            for s in p.get("scopes") or []:
                if isinstance(s, dict):
                    text = str(s.get("text") or "")
                    out += lines_of(s, text.split("\n")[0], text)
    lists: dict[str, list[str]] = {"": []}
    for i in data.get("no_phase") or []:
        # An entry has no line in the old form: it names a staged doc or a spec, not work.
        if not isinstance(i, dict) or "id" not in i:
            continue
        text = str(i.get("text") or "")
        lists.setdefault(str(i.get("product") or ""), []).extend(
            lines_of(i, item_said({**i, "text": text.split("\n")[0]}), text))
    for prod, lines in lists.items():
        out += ["", f"## {list_key(prod)}", *([""] + lines if lines else [])]
    return "\n".join(out) + "\n"


def roadmap_data(md: str, owners: dict[str, str]) -> dict:
    """The old roadmap MD as roadmap.json's records: every phase, scope, item, suffix, note and
    exit check with its text unchanged, each phase under the product of OWNERS its leading words
    name, as the glossary's products placed it (Family's owners: a metarepo's glossary, none elsewhere).
    What it can't carry, uncarried names; the conversion waits on it."""
    md = fold_up_next(md) if up_next_heading(md) else md
    out: dict = {"products": [], "phases": [], "no_phase": []}

    def add(prod: str) -> None:
        if prod and prod not in out["products"]:
            out["products"].append(prod)

    def rec(base: dict, text: str, after, needed) -> dict:
        for key, v in (("text", text), ("after", after), ("needed_by", needed)):
            if v:
                base[key] = v
        return base
    for p in parse_roadmap(md):
        prod = product_of(p["name"], owners)
        add(prod)
        phase = {"product": prod} if prod else {}
        phase["name"] = p["name"][len(prod):].strip() if prod else p["name"]
        # Every line above Exit when: and Scopes: is the note, fences whole: only an unfenced
        # wait line is the phase's wait, as old jig read it.
        note = "\n".join(l for l, fenced in p["pre"] if fenced or phase_waits(l) is None)
        if note.strip("\n"):
            phase["note"] = note.strip("\n")
        if p["exit"] or p.get("has_exit"):
            phase["exit"] = [{"text": t, "done": d} for d, t in p["exit"]]
        if p["after"]:
            phase["after"] = p["after"]
        if p.get("needed"):
            phase["needed_by"] = p["needed"]
        phase["scopes"] = []
        for sid, what in p["scopes"]:
            phase["scopes"].append(rec({"id": sid.split("/", 1)[1]}, what,
                                       p["after_of"].get(sid, ([],))[0], p["needed_of"].get(sid)))
        out["phases"].append(phase)
    for i in parse_no_phase(md):
        prod = "" if i["list"] == NO_PHASE else i["list"][:-len(NO_PHASE)].strip()
        add(prod)
        item = {"id": i["id"]}
        what, stopped, parked = i["what"], "", ""
        # rules-roadmap.md's parked form, `<what>; stops at <where>; parked <YYYY-MM-DD>`: anything else is text.
        if m := re.fullmatch(r"(.*?); stops at (.+?)(?:; parked (\d{4}-\d{2}-\d{2}))?", what):
            what, stopped, parked = m.group(1), m.group(2), m.group(3) or ""
        elif m := re.fullmatch(r"(.*?); parked (\d{4}-\d{2}-\d{2})", what):
            what, parked = m.group(1), m.group(2)
        # Nested lines join the item's text after its waits are split from its own line.
        what += "".join("\n" + l for l in i["more"])
        rec(item, what, i["after"], i["needed"])
        if prod:
            item["product"] = prod
        if stopped:
            item["stopped_at"] = stopped
        if parked:
            item["parked"] = parked
        out["no_phase"].append(item)
    return out


def up_next_heading(text: str) -> bool:
    """Whether TEXT has an `## Up next` heading outside fenced code, as fold_up_next reads it."""
    fence = False
    for l in text.splitlines():
        if l.lstrip().startswith("```"):
            fence = not fence
        elif not fence and re.fullmatch(rf"##\s+{UP_NEXT}\s*", l, re.I):
            return True
    return False


def md_with_list(text: str, items: list[str]) -> str:
    """The old roadmap.md TEXT with ITEMS appended under ## No phase, which is added when it has
    none: the Up next fold's, before the conversion."""
    lines = text.splitlines()
    heads, fence = [], False
    for n, l in enumerate(lines):
        if l.lstrip().startswith("```"):
            fence = not fence
        elif not fence and re.match(r"##\s+(.+?)\s*$", l):
            heads.append(n)
    at = next((n for n in heads if lines[n][2:].strip().lower() == NO_PHASE.lower()), None)
    if at is None:
        return "\n".join(trimmed(lines) + ["", f"## {NO_PHASE}", *items]).lstrip("\n") + "\n"
    end = next((n for n in heads if n > at), len(lines))
    while end > at + 1 and not lines[end - 1].strip():
        end -= 1
    return "\n".join(lines[:end] + items + lines[end:]) + "\n"


def fold_up_next(text: str) -> str:
    """TEXT with every `## Up next` section's lines moved under `## No phase`, ids, text and
    nested lines kept, the heading gone: the one list for work with no phase."""
    lines = text.splitlines()
    heads, fence = [], False
    for n, l in enumerate(lines):
        if l.lstrip().startswith("```"):
            fence = not fence
        elif not fence and re.match(r"##\s+(.+?)\s*$", l):
            heads.append(n)
    moved, keep, at = [], [], None
    for n, l in enumerate(lines):
        if n in heads:
            at = n if l[2:].strip().lower() == UP_NEXT.lower() else None
            if at is not None:
                continue
        (moved if at is not None else keep).append(l)
    items = trimmed(moved)
    return md_with_list("\n".join(keep), items) if items else "\n".join(trimmed(keep)) + "\n"


def work_said(r: dict) -> str:
    """A fixture's No phase item as a staged feature request's prose: its text, then each field
    that said more about it, as sentences."""
    out = [str(r.get("text") or "").strip() or f"(the roadmap said nothing more of {r.get('id')})"]
    said = [(f"It waited on {', '.join(strs(r.get('after')))}." if r.get("after") else ""),
            (f"Needed by {', '.join(strs(r.get('needed_by')))}." if r.get("needed_by") else ""),
            (f"Stopped at: {r['stopped_at']}." if r.get("stopped_at") else ""),
            (f"Parked {r['parked']}." if r.get("parked") else "")]
    return "\n\n".join([out[0]] + [x for x in said if x]) + "\n"
