"""Smoke's roadmap fixtures. A fixture says its phases as Markdown (tests/roadmap_form.py), and
this writes them as roadmap.json: a notation of the tests', which jig itself never reads.

    python3 tests/roadmap.py json   .jig/roadmap.md becomes .jig/project/roadmap.json,
                                    products placed as Family places them (a metarepo's glossary,
                                    none elsewhere), the .md removed
    python3 tests/roadmap.py open   .jig/project/roadmap.json drawn as .jig/roadmap.md, for an edit in that form
    python3 tests/roadmap.py md [FILE]  FILE (or stdin), a roadmap.json, drawn in that form on stdout
    python3 tests/roadmap.py edit FILE CODE  FILE, a roadmap JSON draft, edited in that form: CODE
                                    runs on its text as `s`, and the result is converted back
    python3 tests/roadmap.py loads ARGS…  runs `jig ARGS…` in-process and prints the most times
                                    any one roadmap file was parsed: 1 when every reader shared it
    python3 tests/roadmap.py values  adds to .jig/project/roadmap.json a Widget phase per VALUES entry, its
                                    note, exit text and scope text that value
    python3 tests/roadmap.py checkvalues  reads `jig roadmap --json --product Widget` on stdin: each
                                    value comes back as written, with nothing read from it
"""
from __future__ import annotations

import json
import re
import subprocess
import importlib.util
import sys
from pathlib import Path

# A __pycache__ beside plugin/templates/jig/jig.py would be copied into every .jig/ smoke makes.
sys.dont_write_bytecode = True

spec = importlib.util.spec_from_file_location(
    "jig", Path(__file__).resolve().parent.parent / "plugin" / "templates" / "jig" / "jig.py")
jig = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jig)
# The fixtures' notation, run in jig's namespace so it reads jig's own names.
exec(compile((Path(__file__).resolve().parent / "roadmap_form.py").read_text(), "roadmap_form.py", "exec"), vars(jig))

MD, JSON, GLOSSARY = Path(".jig/roadmap.md"), Path(".jig/project/roadmap.json"), Path("docs/glossary.md")
# What the old form read as syntax, each to be a JSON text, note and exit text as it is.
VALUES = ["x (after y)", "x (touches docs/a.md)", "x (labels ui)", "a\nb", "  lead",
          "x; stops at y; parked 2026-01-01", "## h", "Exit when:", "- `z`: w", "\u0002"]

def owners() -> dict:
    """Family's owners: the glossary's in a metarepo, none elsewhere."""
    return jig.term_owners(GLOSSARY.read_text()) if jig.is_meta(Path(".")) and GLOSSARY.is_file() else {}


def held(data: dict, old: dict) -> None:
    """DATA as roadmap.json holds work: the old form draws no `holds` and no No phase entry, so
    BEFORE's are carried through an edit made in it, and each item the old form writes becomes
    a staged doc No phase holds, tracked."""
    holds = {f"{jig.phase_key(p)}/{s.get('id')}": s["holds"] for p in old.get("phases") or []
             for s in p.get("scopes") or [] if isinstance(s, dict) and s.get("holds")}
    for p in data["phases"]:
        for s in p.get("scopes") or []:
            if f"{jig.phase_key(p)}/{s.get('id')}" in holds:
                s["holds"] = holds[f"{jig.phase_key(p)}/{s.get('id')}"]
    rows = [r for r in old.get("no_phase") or [] if isinstance(r, dict) and "entry" in r]
    for i in data["no_phase"]:
        at = jig.list_key(str(i.get("product") or ""))
        name = f"roadmap-{jig.move_slug(at)}-{jig.move_slug(str(i['id']))}.md"
        doc = Path(jig.STAGING) / name
        doc.parent.mkdir(parents=True, exist_ok=True)
        if not doc.is_file():
            doc.write_text(f"---\nid: {jig.new_item_id()}\ntarget: this\nkind: feature-request\nchange: new\n"
                           f"destination: {jig.SPECS}{i['id']}.md\nsource: smoke, {at}/{i['id']}\n"
                           f"---\n{jig.work_said(i)}")
        subprocess.run(["git", "add", "-f", "--", str(doc)], check=True)
        iid = jig.item_id_of(doc.read_text())
        e = {"entry": iid, **({"product": i["product"]} if i.get("product") else {})}
        if e not in rows:
            rows.append(e)
    data["no_phase"] = rows
    # The recorded ends are no section the old form draws: they stay as they were.
    if old.get("ended"):
        data["ended"] = old["ended"]


def convert(md: str, before: str = "") -> str:
    """MD converted as jig's conversion does. A fixture editing a roadmap.json (BEFORE) keeps its
    products: their headings are placed under them, and its `products` list stays."""
    kept = (jig.roadmap_load(before) or {}).get("products") or [] if before else []
    placed = {**owners(), **{p: "" for p in kept}}
    data = jig.roadmap_data(md, placed)
    held(data, jig.roadmap_load(before) or {} if before else {})
    # A kept product no record names and the glossary no longer holds is a rename's old name.
    used = {r.get("product") for r in data["phases"] + data["no_phase"]}
    data["products"] = [p for p in dict.fromkeys(kept + data["products"]) if p in used or p in owners()]
    return jig.roadmap_dumps(data)


what = sys.argv[1] if len(sys.argv) > 1 else ""
if what == "json":
    JSON.parent.mkdir(parents=True, exist_ok=True)
    JSON.write_text(convert(MD.read_text(), JSON.read_text() if JSON.is_file() else ""))
    MD.unlink()
elif what == "open":
    if not MD.exists():
        MD.write_text(jig.roadmap_md(jig.roadmap_load(JSON.read_text()) if JSON.is_file() else jig.ROADMAP_SEED_DATA))
elif what == "md":
    raw = Path(sys.argv[2]).read_text() if len(sys.argv) > 2 else sys.stdin.read()
    sys.stdout.write(jig.roadmap_md(jig.roadmap_load(raw) or jig.ROADMAP_SEED_DATA))
elif what == "edit":
    path = Path(sys.argv[2])
    before = path.read_text()
    s = jig.roadmap_md(jig.roadmap_load(before) or jig.ROADMAP_SEED_DATA)
    exec(sys.argv[3])
    path.write_text(convert(s, before))
elif what == "loads":
    counts: dict[str, int] = {}
    parse = jig.roadmap_parse

    def counted(raw: str):
        counts[raw] = counts.get(raw, 0) + 1
        return parse(raw)
    jig.roadmap_parse = counted
    try:
        jig.main(sys.argv[2:])
    except SystemExit:
        pass
    sys.stdout.flush()
    print(f"most parses of one roadmap: {max(counts.values(), default=0)}", file=sys.stderr)
elif what == "values":
    d = json.loads(JSON.read_text())
    d["phases"] += [{"product": "Widget", "name": f"v{n}", "note": v, "exit": [{"text": v, "done": False}],
                     "scopes": [{"id": "s", "text": v}]} for n, v in enumerate(VALUES)]
    JSON.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
elif what == "checkvalues":
    d = json.load(sys.stdin)
    got = {p["key"]: p for p in d["phases"]}
    for n, v in enumerate(VALUES):
        p = got[f"Widget v{n}"]
        rec = p["scopes"][0]["record"]
        assert p["record"]["note"] == v and p["record"]["exit"][0]["text"] == v and rec["text"] == v, (n, p)
        assert not {"after", "labels", "needed_by", "touches"} & set(rec) and not p["scopes"][0]["state"] == "blocked", p
