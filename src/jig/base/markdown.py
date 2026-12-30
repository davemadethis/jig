"""Reading Markdown: sections, headings, links and tables."""
from __future__ import annotations

import os
import posixpath
import re
import urllib.parse


def page_sections(text: str) -> list[tuple[str, list[str]]]:
    """A page's `## ` sections in order, each with its lines; what precedes the first is ''.
    Fenced code is skipped, so a page quoting a heading inside ``` doesn't gain a section."""
    out, fence = [("", [])], False
    for line in text.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        m = None if fence else re.match(r"^ {0,3}##[ \t]+(.*?)[ \t#]*$", line)
        if m:
            out.append((m.group(1).strip(), []))
        else:
            out[-1][1].append(line)
    return out


def wraps(line: str) -> bool:
    """Whether LINE carries on the list item above it: indented, not blank, no fence and no
    nested item. A renderer reads an item's indented lines as the item, so a check reads them
    too; a nested item is its own, so its holder is never the parent's."""
    t = line.lstrip()
    return line[:1] in (" ", "\t") and bool(t) and not t.startswith(("```", "~~~")) \
        and not re.match(r"(?:[-*+]|\d+[.)])(?:[ \t]|$)", t)


def section_items(lines: list[str]) -> list[str]:
    """The top-level list items of a section, each read whole: its marker line without the
    marker, and its indented lines joined to it with one space. A blank line, an unindented line
    or the next item ends one; a fenced block joins nothing."""
    out, fence, open_ = [], False, False
    for l in lines:
        if l.lstrip().startswith(("```", "~~~")):
            fence, open_ = not fence, False
        elif fence:
            continue
        elif re.match(r"^[-*+][ \t]+\S", l):
            out.append(re.sub(r"^[-*+][ \t]+", "", l).strip())
            open_ = True
        elif open_ and wraps(l):
            out[-1] += " " + l.strip()
        else:
            open_ = False
    return out


CLIP = 60


def clip(text: str) -> str:
    return text if len(text) <= CLIP else text[:CLIP].rstrip() + "…"


def unfenced(lines: list[str]) -> list[bool]:
    """For each line, whether it is outside fenced code: an example quoting a term states nothing."""
    out, fence = [], ""
    for line in lines:
        mark = re.match(r"[ \t]*(`{3,}|~{3,})", line)
        if mark and not fence:
            fence = mark.group(1)
            out.append(False)
        elif fence:
            # Only a run of the opening fence's own character, as long, closes it.
            if mark and mark.group(1)[0] == fence[0] and len(mark.group(1)) >= len(fence) \
                    and not line.strip()[len(mark.group(1)):].strip():
                fence = ""
            out.append(False)
        else:
            out.append(True)
    return out


LINK_STOP = re.compile(r"[)\s]")


def link_spans(line: str, blank_ends: bool = True) -> list[tuple[int, int, int, int, str]]:
    r"""(start, end, text start, text end, target) of each Markdown link in LINE, in order: the
    matches re.finditer(r"\[([^\]]*)\]\(([^)\s]*)\)") gives, or without BLANK_ENDS, the target
    `[^)]*`, found in one pass. That regex retries every `[` and rescans to the next `]` or `)`
    from each, so a minified line of brackets takes it minutes. A try from a `[` is settled by
    the first `]` after it, so every `[` before that `]` settles the same way and only the first
    needs trying; and the first stop after a `](` is shared by every later `](` before it."""
    out = []
    stop_from, stop = -1, None
    p = line.find("[")
    while p != -1:
        q = line.find("]", p + 1)
        if q == -1:
            break
        if line[q + 1:q + 2] == "(":
            s = q + 2
            if stop_from < 0 or s < stop_from or (stop is not None and s > stop):
                if blank_ends:
                    m = LINK_STOP.search(line, s)
                    found = m.start() if m else -1
                else:
                    found = line.find(")", s)
                stop_from, stop = s, (found if found != -1 else None)
            if stop is not None and line[stop] == ")":
                out.append((p, stop + 1, p + 1, q, line[s:stop]))
                p = line.find("[", stop + 1)
                continue
        p = line.find("[", q + 1)
    return out


def heading_slug(title: str) -> str:
    """A heading's anchor, as the common Markdown hosts make it."""
    t = re.sub(r"[^\w\- ]", "", title.strip().lower())
    return t.replace(" ", "-")


def md_section(text: str, name: str) -> str | None:
    """The text under heading NAME (any level) up to the next heading of that level or above, or None."""
    lines, out, level = text.splitlines(), None, 0
    for line in lines:
        m = re.match(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t#]*$", line)
        if m and out is not None and len(m.group(1)) <= level:
            break
        if out is not None:
            out.append(line)
        elif m and m.group(2).strip().lower() == name.lower():
            out, level = [], len(m.group(1))
    return None if out is None else "\n".join(out)


def sentences(text: str) -> set[str]:
    """Prose sentences long enough that a match is a copy, not a common phrase."""
    flat = re.sub(r"\s+", " ", text)
    return {s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`*-])", flat) if len(s.strip()) > 25}


# Markdown link targets: inline `[t](target "title")` and reference definitions `[d]: target`.
# A target may sit in <...> so it can hold spaces; a bare one with a space is accepted too,
# because a board page is read by people, and a link that renders for them counts.
# A bare target may hold one level of balanced parentheses, as CommonMark allows: a vendor's
# `qx-20(rev1).pdf` is one file, not `qx-20(rev1`.
MD_INLINE = re.compile(r"""\]\(\s*(<[^>]*>|(?:[^()\n]|\([^()\n]*\))*?)(?:\s+"[^"]*"|\s+'[^']*')?\s*\)""")
MD_REFDEF = re.compile(r"""^ {0,3}\[[^\]]+\]:\s*(<[^>]*>|.*?)(?:\s+"[^"]*"|\s+'[^']*')?\s*$""", re.M)


def link_targets(page: str, text: str) -> list[str]:
    """Every local link in a page, as a repo-relative path. A leading / is the repo root."""
    out = []
    for raw in MD_INLINE.findall(text) + MD_REFDEF.findall(text):
        target = urllib.parse.unquote(raw.strip().strip("<>").split("#")[0])
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        base = "" if target.startswith("/") else os.path.dirname(page)
        out.append(posixpath.normpath(posixpath.join(base, target.lstrip("/"))))
    return out


def trimmed(lines: list[str]) -> list[str]:
    while lines and not lines[0].strip():
        lines = lines[1:]
    while lines and not lines[-1].strip():
        lines = lines[:-1]
    return lines


HEADING = re.compile(r"^ {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$", re.M)


def plain(text: str) -> str:
    """Heading text as read: code backticks and emphasis marks dropped, `_` inside a word kept."""
    return re.sub(r"`|\*+|(?<!\w)_+|_+(?!\w)", "", text).strip()


def refs_of(text: str | None) -> list[str]:
    return [r.strip().strip("`").strip() for r in (text or "").split(",") if r.strip().strip("`").strip()]


MD_LINK = re.compile(r"\]\((?P<target>[^)\s]+)")


def heading_lines(text: str) -> dict[str, list[tuple[int, str]]]:
    """Each address `§` can name in TEXT, keyed as `§` compares it (plain, case kept), with the
    (line number, text) of every copy: a heading at any level. Fenced code is skipped: a heading
    quoted in an example is no address. A glossary's terms are its headings: a table row is none."""
    out: dict[str, list[tuple[int, str]]] = {}
    lines = text.splitlines()
    for n, (line, prose) in enumerate(zip(lines, unfenced(lines)), 1):
        if prose and (m := HEADING.match(line)) and (shown := plain(m.group(1))):
            out.setdefault(shown, []).append((n, shown))
    return out


SEPARATOR = re.compile(r"^\|\s*:?-")      # |---|, | --- |, |:--|


def table_cells(line: str) -> list[str]:
    """A GFM table row's cells, as GitHub reads them: `\\|` is a literal pipe, and a `|` in
    backticks still splits."""
    s = line.strip()
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if s.endswith("|") and not s.endswith("\\|") else s
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def squeeze(line: str) -> str:
    return " ".join(line.split())
