"""bclaim's writer: each buffer row on stdin, `| B1 | claim | now | decided | State |`, as a
claim file in .jig/project/buffer/, so a case written against the single buffer ledger reads the
same against claims. A Closed row has no file: the metarepo took it."""
from __future__ import annotations

import os
import re
import sys

D = ".jig/project/buffer"
for line in sys.stdin.read().splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
    if len(cells) < 5 or not re.fullmatch(r"B\d+", cells[0]) or not cells[-1].startswith("Open"):
        continue
    num = int(cells[0][1:])
    slug = re.sub(r"[^a-z0-9]+", "-", cells[1].rsplit(": ", 1)[-1].lower()).strip("-")[:40].strip("-") or "claim"
    os.makedirs(D, exist_ok=True)
    for f in os.listdir(D):
        if f.startswith(f"B-{num:02d}-"):
            os.remove(os.path.join(D, f))
    with open(f"{D}/B-{num:02d}-{slug}.md", "w") as out:
        out.write(f"# B-{num:02d}. {cells[1][:80]}\n\n- **Date:** 2026-11-02\n- **Status:** open\n\n"
                  f"## Metarepo claim\n\n{cells[1]}\n\n## This repo now\n\n{cells[2]}\n\n## Decided\n\n{cells[3]}\n")
