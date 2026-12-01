"""ulog's writer: a change line into CHANGELOG.md, or entries in the single log's old shape as
decision records and ideas, so a case written against the log reads the same against records."""
from __future__ import annotations

import os
import re
import sys

text, section = sys.argv[1], sys.argv[2]
DEC, IDEAS, CL = ".jig/product/decisions", ".jig/product/ideas", "CHANGELOG.md"
HEAD = re.compile(r"^### ([A-Za-z][\w]*-(?:\d+|\?[a-z0-9-]+))(?:[ \t]+(.*?))?[ \t]*$")
STATUS = re.compile(r"^(Accepted|Open|Proposed) \((?:(.+), )?(\d{4}-\d{2}-\d{2})\)\.(?: Supersedes (.*)\.)?$")


def slug(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:40].strip("-") or "x"


def record_file(folder: str, ident: str, title: str, width: int) -> str:
    num = ident.split("-", 1)[1]
    if num.startswith("?"):
        return f"{folder}/?-{num[1:]}.md"
    return f"{folder}/{int(num):0{width}d}-{slug(title)}.md"


def find(folder: str, ident: str) -> str | None:
    num = ident.split("-", 1)[1]
    if not os.path.isdir(folder):
        return None
    for f in sorted(os.listdir(folder)):
        head = f.split("-", 1)[0]
        if num.startswith("?") and f == f"?-{num[1:]}.md":
            return f"{folder}/{f}"
        if not num.startswith("?") and head.isdigit() and int(head) == int(num):
            return f"{folder}/{f}"
    return None


lines = text.split("\n")
if not any(HEAD.match(l) for l in lines):
    s = open(CL).read() if os.path.exists(CL) else "# Changelog\n\n## Unreleased\n"
    h = f"## {section}\n"
    assert h in s, h
    open(CL, "w").write(s.replace(h, h + "\n" + text + "\n", 1))
    sys.exit(0)
starts = [i for i, l in enumerate(lines) if HEAD.match(l)]
for a, b in zip(starts, starts[1:] + [len(lines)]):
    block = lines[a:b]
    ident, title = HEAD.match(block[0]).groups()
    title = title or "x"
    rest = [l for l in block[1:]]
    status = next((l.strip() for l in rest if l.strip()), "")
    m = STATUS.match(status)
    word, date, sup = (m.group(1), m.group(3), m.group(4) or "") if m else ("Accepted", "2026-11-01", "")
    if m:
        rest.remove(next(l for l in rest if l.strip() == status))
    touches = next((l for l in rest if l.startswith("Touches:")), None)
    if touches is not None:
        rest.remove(touches)
    labels = next((l for l in rest if re.match(r"^\(labels? .*\)$", l.strip())), None)
    if labels is not None:
        rest.remove(labels)
    body = "\n".join(rest).strip() or "x"
    idea = word in ("Open", "Proposed")
    folder = IDEAS if idea else DEC
    path = record_file(folder, ident, title, 2 if idea else 4)
    num = path.rsplit("/", 1)[1].split("-", 1)[0]
    os.makedirs(folder, exist_ok=True)
    fields = [f"- **Date:** {date}", f"- **Status:** {'proposed' if word == 'Proposed' else 'open' if idea else 'in force'}"]
    if touches is not None:
        fields.append(f"- **Touches:** {touches[len('Touches:'):].strip()}")
    if num != "?":
        # A numbered entry stands for one the conversion turned into a file: it names its old id.
        fields.append(f"- **Formerly:** {ident}")
    if labels is not None:
        fields.append(f"- **Labels:** {(labels.strip()[1:-1].split(' ', 1) + [''])[1]}".rstrip())
    replaced = []
    for old in re.findall(r"[A-Za-z][\w]*-(?:\d+|\?[a-z0-9-]+)", sup):
        f = find(DEC, old)
        if f:
            onum = f.rsplit("/", 1)[1].split("-", 1)[0]
            replaced.append(onum if onum != "?" else f.rsplit("/", 1)[1][:-3])
            t = open(f).read()
            mine = num if num != "?" else path.rsplit("/", 1)[1][:-3]
            open(f, "w").write(re.sub(r"(?m)^- \*\*Status:\*\* .*$", f"- **Status:** superseded by {mine}", t, count=1))
        else:
            replaced.append(old.split("-", 1)[1].zfill(4) if old.split("-", 1)[1].isdigit() else old)
    if idea:
        out = [f"# {num}. {title}", "", *fields, "", "## Question", "", body, "", "## What leans on it", "", "x",
               "", "## How it's settled", "", "x", ""]
    else:
        out = [f"# {num}. {title}", "", *fields, "", "## Context", "", "x", "", "## Decision", "", body, "",
               "## Consequences", "", "x", "", "## Replaces", "", ", ".join(replaced) or "nothing", ""]
    open(path, "w").write("\n".join(out))
