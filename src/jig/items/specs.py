"""Reading a spec: its sections, its Touches and its name."""
from __future__ import annotations

import posixpath
import re
from pathlib import Path

from jig.base.markdown import unfenced


def spec_section(text: str, *names: str) -> str | None:
    """The body of a spec's first section named one of NAMES, or None. The one reader of a
    spec section: an investigator's spec nests the template's sections under its own steps (`## 5. Spec`
    / `### Touches`), so any level from `##` down counts, and the body runs to the next
    heading at that level or higher. Never `# `: that is the spec's title."""
    alt = "|".join(re.escape(n) for n in names)
    m = re.search(rf"^(#{{2,}}) (?:{alt})[ \t]*\n", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    # From `##`: a `# ` line inside a section is a fenced shell comment, never its end.
    end = re.search(rf"^#{{2,{len(m.group(1))}}} ", rest, re.M)
    return rest[:end.start()] if end else rest


def path_spans(text: str) -> list[str]:
    """The backticked paths in TEXT, a `<page> § <term>` kept whole. A span with neither a slash
    nor an extension is a function or a flag, not a path; one with a space, or a skill's /name,
    is a command."""
    return [span for span in re.findall(r"`([^`\n]+)`", text)
            if (page := span.split("§")[0].strip()) and not page.startswith("/")
            and not re.search(r"\s", page) and ("/" in page or re.search(r"\.\w+$", page))]


def touches_spans(text: str) -> list[str]:
    """The backticked paths in a spec's Touches section."""
    out = []
    for span in path_spans(spec_section(text, "Touches") or ""):
        page, sep, term = span.partition("§")
        page = page.strip()
        # A folder is everything under it.
        page = page + "**" if page.endswith("/") else page
        out.append(f"{page} § {term.strip()}" if sep else page)
    return out


def spec_key(root: Path, spec: str) -> str:
    """One spelling per spec: `./.jig/project/specs/a.md`, an absolute path and `.jig/project/specs/a.md` are one."""
    p = Path(spec)
    if p.is_absolute() and p.is_relative_to(root):
        p = p.relative_to(root)
    # posixpath, not os.path: on Windows os.path.normpath writes the path with backslashes,
    # and a board's spec never matches the folder's .jig/project/specs/<name>.md again.
    return posixpath.normpath(p.as_posix())


def spec_name(spec: str) -> str:
    """One key per spec, however a record names it: its path, its file name and its bare name.
    Only the folder and a trailing `.md` go: `Path.stem` cuts a bare dotted name
    (`app-1.2-fixes`) at its last dot, so it would match no spec."""
    return Path(spec).name.removesuffix(".md")


def bug_for(text: str) -> str:
    """The job a spec names itself the bug spec for, or "": `Bug-for: <job>` on a line of its
    own, outside fenced code. The one reader of the line, so a spec quoting it in an example,
    or a template's `<job>` placeholder, is no bug spec anywhere."""
    lines = text.splitlines()
    for line, out in zip(lines, unfenced(lines)):
        if out and (b := re.fullmatch(r"Bug-for:[ \t]*([^<>\s]+)[ \t]*", line)):
            return b.group(1)
    return ""


def bug_go(text: str) -> bool:
    """Whether a bug spec quotes the owner's go for it: `Bug-go: <date> "<their words>"` on a line
    of its own outside fenced code. A job's second Bug starts on it, so a stop is the owner's to end."""
    lines = text.splitlines()
    return any(out and re.fullmatch(r'Bug-go:[ \t]*\d{4}-\d{2}-\d{2}[ \t]+["“](?!<[^>]*>["”])[^"“”]*[^"“”\s][^"“”]*["”][ \t]*', line)
               for line, out in zip(lines, unfenced(lines)))
