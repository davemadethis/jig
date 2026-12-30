"""The data ruleset's settings, and the check of a schema against it."""
from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import urllib.parse
from pathlib import Path

from jig.base.paths import CONFIG, DATA_RULES, DIR, RULES_DIR, node_dir
from jig.base.git import matches, tracked
from jig.base.files import read_text, write_text
from jig.board.board import EXPOSURES, HAZARDS, SIGNED_HAZARDS, config_here, config_of
from jig.board.map import SYSTEMS, read_systems_text, walk_systems
from jig.family.family import links_of, listed_config

# The data ruleset's settings (rules-data.md), each with the shape the hook holds it to.
DATA_FIELDS = {
    "schema": "the schema name every table and view lives in (D1)",
    "app_role": "the role the running app connects as (D18)",
    "library_tables": "the tables a library owns, as schema.table or table (D8)",
    "migrations": "globs matching the migration files (D15, D23)",
    "url_env": "the variable holding the development database's URL, DATABASE_URL when unset",
    "restored": "the date, YYYY-MM-DD, the database was last restored from its backup (D24)",
}
# A key an older config holds and nothing reads: passed, and `jig schema check` says it can go.
DATA_UNREAD = "production_host"

# The dataset pair's columns as the database skill creates them, name and type in order (D14).
# A dump writes `timestamp with time zone` in full, and pg_dump keeps the column order.
PAIR_COLUMNS = {
    "dataset_headers": [("dataset_header_id", "bigint"), ("primary_key", "text"), ("group_name", "text"),
                        ("verbose_name", "text"), ("sql", "text")],
    "dataset_rows": [("dataset_row_id", "bigint"), ("dataset_header_id", "bigint"), ("foreign_key", "bigint"),
                     ("group_order", "integer"),
                     *[(f"char{i}", "text") for i in range(1, 6)], *[(f"num{i}", "numeric") for i in range(1, 6)],
                     *[(f"datetime{i}", "timestamp with time zone") for i in range(1, 6)],
                     *[(f"bool{i}", "boolean") for i in range(1, 6)], ("notes", "text")],
}
# D15: the dataset's blank slots, which only a view may name.
SLOT_RE = re.compile(r"\b(?:char|num|datetime|bool)[1-5]\b")
# D18: what the app's role may hold on a table, a sequence and the schema.
APP_GRANTS = {"TABLE": {"SELECT", "INSERT", "UPDATE", "DELETE"}, "SEQUENCE": {"USAGE", "SELECT"},
              "SCHEMA": {"USAGE"}}
# Tier 1 rules: no marker silences them.
DATA_TIER1 = {14}
D23_RE = re.compile(r"^\s*--\s*jig D23:\s*\S.*;\s*restore point\s+\S+", re.I)
# D23's statements: those that drop a table or a column, or delete rows. A schema dropped with
# CASCADE takes its tables with it; a constraint, a default or NOT NULL dropped removes no data.
D23_DESTRUCTIVE = re.compile(
    r"\bdrop\s+table\b|\bdrop\s+schema\b.*\bcascade\b|\btruncate\b|\bdelete\s+from\b"
    r"|\balter\s+table\b.*\bdrop\s+(?:column\b|(?!(?:not|default|constraint|identity|expression)\b)[\w\"]+)",
    re.I | re.S)
# D15's marker on a line of code, in a comment: `jig D15: <reason>`.
D15_LINE_MARK = re.compile(r"\bjig D15:\s*\S")
# D19: the development database's schema carries this comment, a random mark after it, written by
# `jig schema setup` and recorded in the clone; staging and production, built from the migrations,
# never carry it. A PostgreSQL URL with a password in a tracked file is a credential every session reads.
DEV_MARK = "jig development"
DEV_MARK_RE = re.compile(r"\bjig development ([0-9a-f]{16})\b")
DEV_DATABASE = "dev-database"   # in .git/jig/: the mark of the development database this clone set up
# A password starting `$` is a variable's name (`${POSTGRES_PASSWORD}`), as compose and CI files write it: no credential.
PG_PASSWORD_URL = re.compile(r"postgres(?:ql)?://[^\s:/@'\"`]+:[^\s@/'\"`$][^\s@/'\"`]*@", re.I)
D19_LINE_MARK = re.compile(r"\bjig D19:\s*\S")


def data_config_problems(conf: dict) -> list[str]:
    """Why the config's `data`, `hazards`, `hazard_signoffs` or `exposure` can't be committed: an
    unknown key under `data`, a value of another shape, a hazard or an exposure off its list, and in a family's
    member a schema other than its head's."""
    out: list[str] = []
    if "data" in conf:
        d = conf["data"]
        if not isinstance(d, dict):
            return [f"{CONFIG}: `data` must be an object of {', '.join(DATA_FIELDS)}"]
        out += [f"{CONFIG}: `data.{k}` is not a key it holds; it holds only {', '.join(DATA_FIELDS)}"
                for k in d if k not in DATA_FIELDS and k != DATA_UNREAD]
        strs = lambda v: isinstance(v, list) and all(isinstance(x, str) for x in v)
        for k, v in d.items():
            if k in ("library_tables", "migrations"):
                if not strs(v):
                    out.append(f"{CONFIG}: `data.{k}` must be a list of strings: {DATA_FIELDS[k]}")
            elif k == "restored":
                if not (isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)):
                    out.append(f"{CONFIG}: `data.restored` must be a date, YYYY-MM-DD: {DATA_FIELDS[k]}")
            elif k in DATA_FIELDS and not (isinstance(v, str) and v):
                out.append(f"{CONFIG}: `data.{k}` must be a string: {DATA_FIELDS[k]}")
    if "hazards" in conf:
        h = conf["hazards"]
        if not (isinstance(h, list) and all(isinstance(x, str) for x in h)):
            out.append(f"{CONFIG}: `hazards` must be a list, each one of: {', '.join(HAZARDS)}")
        else:
            out += [f"{CONFIG}: hazard {json.dumps(x)} is not on the list ({RULES_DIR}/{DATA_RULES}, Hazards and "
                    f"exposure): {', '.join(HAZARDS)}" for x in h if x not in HAZARDS]
    if "exposure" in conf and conf["exposure"] not in EXPOSURES:
        out.append(f"{CONFIG}: `exposure` must be one of: {', '.join(EXPOSURES)}, not {json.dumps(conf['exposure'])}")
    signed = conf.get("hazard_signoffs", {})
    if not (isinstance(signed, dict) and all(h in SIGNED_HAZARDS and isinstance(d, str)
                                             and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) for h, d in signed.items())):
        out.append(f"{CONFIG}: `hazard_signoffs` must give a date, YYYY-MM-DD, to any of: {', '.join(SIGNED_HAZARDS)}")
    head = links_of(conf).head
    schema = (conf.get("data") or {}).get("schema") if isinstance(conf.get("data"), dict) else None
    if head and schema and (theirs := listed_config(head)) is not None:
        theirs = theirs.get("data")
        want = theirs.get("schema") if isinstance(theirs, dict) else None
        if want != schema:
            out.append(f"{CONFIG}: `data.schema` is {json.dumps(schema)}, and {head}'s on its trunk is "
                       f"{json.dumps(want) if want else 'unset'}: a family shares one schema name, its head's (D1)")
    return out


def d23_problems(path: str, text: str) -> list[str]:
    """D23: each statement in a migration that drops or deletes needs the owner's word and a restore
    point on a `-- jig D23:` line before it in the same file. Read per statement, split at each `;`
    with comments blanked out in place, so an `ALTER TABLE` whose `DROP COLUMN` is on the next line
    counts, and each is named by the line of its first character, whatever blank or comment lines
    come before it."""
    marks = [m.start() for m in re.finditer(r"(?m)^.*$", text) if D23_RE.match(m.group())]
    code = re.sub(r"--[^\n]*", lambda m: " " * len(m.group()), text)
    out, at = [], 0
    for piece in code.split(";"):
        first = len(piece) - len(piece.lstrip())
        start, at = at + first, at + len(piece) + 1
        stmt = " ".join(piece.split())
        if stmt and D23_DESTRUCTIVE.search(stmt) and not any(m < start for m in marks):
            out.append(f"D23 {path}:{text.count(chr(10), 0, start) + 1} drops or deletes ({stmt[:60]}) with no "
                       "line `-- jig D23: <the owner's words, quoted and dated>; restore point <name>` before it: "
                       f"ask the owner, make the restore point, then write the line ({RULES_DIR}/{DATA_RULES})")
    return out


def sql_name(s: str) -> str:
    """An identifier as a dump writes it, its quotes taken off."""
    return s.strip().strip('"')


def split_qualified(name: str) -> tuple[str, str]:
    """`schema.object` as (schema, object); a bare name is in `public`."""
    parts = [sql_name(p) for p in re.findall(r'"[^"]*"|[^.]+', name.strip())]
    return (parts[0], parts[1]) if len(parts) > 1 else ("public", parts[0])


def split_top(body: str) -> list[str]:
    """BODY split at each comma outside parentheses: a table's columns and constraints."""
    out, depth, cur = [], 0, []
    for ch in body:
        if ch == "," and depth == 0:
            out.append("".join(cur))
            cur = []
            continue
        depth += (ch == "(") - (ch == ")")
        cur.append(ch)
    return out + ["".join(cur)]


def parse_dump(text: str) -> dict:
    """The parts of a `pg_dump --schema-only` the data rules read: tables with their columns in
    order, views, constraints, indexes, comments, owners and grants."""
    # Statements end at `;` at a line's end; a view's body or a function's may hold more, so
    # dollar-quoted bodies are skipped whole.
    text = re.sub(r"(?m)^--.*$", "", text)
    stmts, buf, dollar = [], [], None
    for line in text.splitlines():
        buf.append(line)
        for m in re.finditer(r"\$[A-Za-z_]*\$", line):
            dollar = None if dollar == m.group() else (dollar or m.group())
        if dollar is None and line.rstrip().endswith(";"):
            stmts.append("\n".join(buf).strip())
            buf = []
    db = {"tables": {}, "views": set(), "pk": {}, "fks": [], "unique": [], "indexes": [], "comments": {},
          "owners": [], "grants": [], "identity": set(), "schema_comments": {}}
    ident = r'(?:"[^"]+"|[A-Za-z_][\w$]*)'
    qual = rf"{ident}(?:\.{ident})?"
    for st in stmts:
        flat = " ".join(st.split())
        if m := re.match(rf"CREATE (?:UNLOGGED )?TABLE ({qual}) \((.*)\);$", st, re.S | re.I):
            cols = []
            for raw in split_top(m.group(2)):
                raw = " ".join(raw.split())
                if not raw or re.match(r"(CONSTRAINT|PRIMARY KEY|FOREIGN KEY|UNIQUE|CHECK)\b", raw, re.I):
                    if c := re.match(rf"CONSTRAINT ({ident}) (.*)", raw, re.I):
                        flat_c = f"ALTER TABLE {m.group(1)} ADD CONSTRAINT {c.group(1)} {c.group(2)};"
                        stmts.append(flat_c)
                    continue
                cm = re.match(rf"({ident}) (.*)", raw)
                if not cm:
                    continue
                rest = cm.group(2)
                typ = re.split(r"\s+(?:NOT NULL|NULL|DEFAULT|GENERATED|CONSTRAINT|COLLATE|REFERENCES|PRIMARY|UNIQUE|CHECK)\b",
                               rest, maxsplit=1, flags=re.I)[0].strip().lower()
                cols.append({"name": sql_name(cm.group(1)), "type": typ, "not_null": bool(re.search(r"\bNOT NULL\b", rest, re.I)),
                             "auto": bool(re.search(r"\bGENERATED\b.*\bIDENTITY\b|nextval\(", rest, re.I)) or typ in ("serial", "bigserial")})
            db["tables"][split_qualified(m.group(1))] = cols
        elif m := re.match(rf"CREATE (?:OR REPLACE )?(?:MATERIALIZED )?VIEW ({qual})", flat, re.I):
            db["views"].add(split_qualified(m.group(1)))
        elif m := re.match(rf"ALTER TABLE (?:ONLY )?({qual}) ALTER COLUMN ({ident}) (?:ADD GENERATED .*IDENTITY|SET DEFAULT nextval)", flat, re.I):
            db["identity"].add((split_qualified(m.group(1)), sql_name(m.group(2))))
        elif m := re.match(rf"ALTER TABLE (?:ONLY )?({qual}) ADD CONSTRAINT ({ident}) (PRIMARY KEY|UNIQUE|FOREIGN KEY) \(([^)]*)\)(.*);$", flat, re.I):
            t, kind = split_qualified(m.group(1)), m.group(3).upper()
            cols = [sql_name(c) for c in m.group(4).split(",")]
            if kind == "PRIMARY KEY":
                db["pk"][t] = cols
                db["unique"].append((t, cols))
            elif kind == "UNIQUE":
                db["unique"].append((t, cols))
            elif r := re.match(rf"\s*REFERENCES ({qual})\s*\(([^)]*)\)", m.group(5), re.I):
                db["fks"].append({"table": t, "cols": cols, "ref": split_qualified(r.group(1)),
                                  "ref_cols": [sql_name(c) for c in r.group(2).split(",")], "name": sql_name(m.group(2))})
        elif m := re.match(rf"CREATE (UNIQUE )?INDEX (?:CONCURRENTLY )?(?:{ident} )?ON (?:ONLY )?({qual})(?: USING \w+)? \(([^)]*)\)", flat, re.I):
            cols = [sql_name(c.split()[0]) for c in m.group(3).split(",")]
            db["indexes"].append((split_qualified(m.group(2)), cols))
            if m.group(1):
                db["unique"].append((split_qualified(m.group(2)), cols))
        elif m := re.match(rf"COMMENT ON (TABLE|VIEW|MATERIALIZED VIEW|COLUMN) ({qual}(?:\.{ident})?) IS '((?:[^']|'')*)';$", flat, re.I):
            parts = [sql_name(p) for p in re.findall(r'"[^"]*"|[^.]+', m.group(2))]
            key = tuple(parts if m.group(1).upper() == "COLUMN" else split_qualified(m.group(2)))
            if m.group(1).upper() == "COLUMN" and len(parts) == 2:
                key = ("public", *parts)
            db["comments"][key] = m.group(3).replace("''", "'")
        elif m := re.match(rf"COMMENT ON SCHEMA ({ident}) IS '((?:[^']|'')*)';$", flat, re.I):
            db["schema_comments"][sql_name(m.group(1))] = m.group(2).replace("''", "'")
        elif m := re.match(rf"ALTER (TABLE|VIEW|SCHEMA|SEQUENCE|MATERIALIZED VIEW) ({qual}) OWNER TO ({ident});$", flat, re.I):
            db["owners"].append((m.group(1).upper(), m.group(2), sql_name(m.group(3))))
        elif m := re.match(rf"GRANT (.+?) ON (?:(TABLE|SEQUENCE|SCHEMA) )?({qual}) TO ({ident})", flat, re.I):
            privs = {p.strip().upper() for p in m.group(1).split(",")}
            db["grants"].append(((m.group(2) or "TABLE").upper(), m.group(3), sql_name(m.group(4)), privs))
    return db


def plural_of(obj: str, objects: str) -> bool:
    """Whether OBJECTS names more than one OBJ, as English plurals the names use."""
    return objects in (obj, obj + "s", obj + "es") or (obj.endswith("y") and objects == obj[:-1] + "ies")


def schema_findings(db: dict, cfg: dict, systems: dict, files: dict[str, str] | None = None,
                    mark: str | None = None, source: str = "") -> list[tuple[int, str, str]]:
    """Each broken data rule as (rule, object, what), before markers: D1 to D8, D10, D13 to D15,
    D18 and D19. FILES is the tracked code read for D15 and D19; MARK the development database's
    mark this clone records, if any, and SOURCE what D19 names for the database read."""
    data = cfg.get("data") if isinstance(cfg.get("data"), dict) else {}
    schema, app = data.get("schema"), data.get("app_role")
    library = set(data.get("library_tables") or [])
    out: list[tuple[int, str, str]] = []
    names = sorted({n.split("/")[-1] for n, _ in walk_systems(systems)}, key=len, reverse=True)
    listed: dict[str, tuple[str, dict]] = {}
    for full, e in walk_systems(systems):
        for t, v in (e.get("tables") if isinstance(e.get("tables"), dict) else {}).items():
            listed[t.split(".")[-1]] = (full.split("/")[-1], v if isinstance(v, dict) else {})
    if not schema:
        out.append((1, CONFIG, "`data.schema` is not set: name the schema every table lives in"))
    lib = lambda t: f"{t[0]}.{t[1]}" in library or t[1] in library
    # D8: an exemption naming no table the database holds is stale, and would pass a later table
    # by that name unchecked.
    held = {f"{s}.{n}" for s, n in (*db["tables"], *db["views"])} | {n for _, n in (*db["tables"], *db["views"])}
    out += [(8, entry, "is listed in `data.library_tables` and the database holds no such table")
            for entry in sorted(library) if entry not in held]
    pair = lambda t: re.fullmatch(r"\w+?_(dataset_headers|dataset_rows)", t[1])
    for (sch, name), cols in sorted(db["tables"].items()):
        obj = f"{sch}.{name}"
        if lib((sch, name)):
            continue
        if schema and sch != schema:
            out.append((1, obj, f"lives in `{sch}`, not the config's schema `{schema}`"))
        sys_ = next((s for s in names if name.startswith(s + "_")), None)
        if sys_ is None:
            out.append((2, obj, f"is not `<system>_<objects>` for a system in {SYSTEMS}"
                                + (f" ({', '.join(names)})" if names else "")))
        pk = db["pk"].get((sch, name))
        first = cols[0] if cols else None
        auto = first and (first["auto"] or ((sch, name), first["name"]) in db["identity"])
        if not (first and pk == [first["name"]] and first["type"] in ("integer", "bigint", "int", "int4", "int8")
                and first["not_null"] and auto):
            out.append((3, obj, "its first column is not its primary key, an auto-incrementing integer of at least "
                                "32 bits, not null"))
        if pk and len(pk) == 1 and sys_:
            objects = name[len(sys_) + 1:]
            if not (pk[0].endswith("_id") and plural_of(pk[0][:-3], objects)):
                out.append((4, f"{obj}.{pk[0]}", f"the primary key is not `<object>_id` for the objects `{objects}`"))
        fks = [f for f in db["fks"] if f["table"] == (sch, name)]
        fk_cols = [c for f in fks for c in f["cols"]]
        if not pair((sch, name)):
            for c in cols:
                if c["name"].endswith("_id") and c["name"] not in (pk or []) and c["name"] not in fk_cols:
                    out.append((5, f"{obj}.{c['name']}", "ends `_id` and is neither the primary key nor a foreign key"))
            for f in fks:
                if f["cols"] != f["ref_cols"]:
                    out.append((6, f"{obj}.{','.join(f['cols'])}", f"points to {'.'.join(f['ref'])}."
                                f"{','.join(f['ref_cols'])} and does not carry its name"))
            after = [c["name"] for c in cols[1:1 + len(set(fk_cols))]]
            if fk_cols and set(after) != set(fk_cols):
                out.append((6, obj, f"its foreign keys ({', '.join(dict.fromkeys(fk_cols))}) do not sit right after "
                                    "its primary key"))
        indexed = {c[0] for t, c in db["indexes"] + db["unique"] if t == (sch, name) and c}
        for c in cols:
            if c["name"].endswith("_id") and c["name"] not in indexed:
                out.append((7, f"{obj}.{c['name']}", "is not indexed"))
        if pk and not any(t == (sch, name) and cs == pk for t, cs in db["unique"]):
            out.append((7, obj, "its primary key's index is not unique"))
        if name not in listed:
            out.append((10, obj, f"no system in {SYSTEMS} lists it under `tables` with its shape and spec: put its "
                                 "shape to the owner"))
        if m := pair((sch, name)):
            want = PAIR_COLUMNS[m.group(1)]
            have = [(c["name"], c["type"]) for c in cols]
            if have != want:
                out.append((14, obj, "does not hold exactly the database skill's columns: "
                                     + ", ".join(f"{n} {t}" for n, t in want)))
    for (sch, name) in sorted(db["views"]):
        obj = f"{sch}.{name}"
        if lib((sch, name)):
            continue
        if schema and sch != schema:
            out.append((1, obj, f"lives in `{sch}`, not the config's schema `{schema}`"))
        if not any(name.startswith(s + "v_") for s in names):
            out.append((2, obj, "is not `<system>v_<objects>` for a system in " + SYSTEMS))
    for f in db["fks"]:
        if re.fullmatch(r"\w+?_dataset_rows", f["ref"][1]):
            out.append((13, f"{'.'.join(f['table'])}.{','.join(f['cols'])}",
                        "points into the dataset rows: whatever another table points to is a table of its own"))
    views = {n for _, n in db["views"]}
    for t, (sys_, v) in sorted(listed.items()):
        if v.get("shape") == "dataset":
            view = t if t.startswith(sys_ + "v_") else re.sub(rf"^{re.escape(sys_)}_", f"{sys_}v_", t)
            if view not in views:
                out.append((15, t, f"is a dataset with no view `{view}`"))
    for path, text in (files or {}).items():
        for i, line in enumerate(text.splitlines(), 1):
            if SLOT_RE.search(line) and not D15_LINE_MARK.search(line):
                out.append((15, f"{path}:{i}", f"names {SLOT_RE.search(line).group()} outside a view"))
                break
    if not app:
        out.append((18, CONFIG, "`data.app_role` is not set: name the role the running app connects as"))
    else:
        for kind, obj, owner in db["owners"]:
            if owner == app:
                out.append((18, f"{sql_name(obj)}", f"is owned by the app's role `{app}` ({kind.lower()})"))
        for kind, obj, who, privs in db["grants"]:
            extra = privs - APP_GRANTS.get(kind, set())
            if who == app and extra:
                out.append((18, f"{sql_name(obj)}", f"grants the app's role `{app}` {', '.join(sorted(extra))}"))
    if "private data" in (cfg.get("hazards") or []):
        if mark and f"{DEV_MARK} {mark}" not in db["schema_comments"].get(schema or "", ""):
            out.append((19, source, "is not the development database this clone set up"))
        for path, text in (files or {}).items():
            for i, line in enumerate(text.splitlines(), 1):
                if PG_PASSWORD_URL.search(line) and not D19_LINE_MARK.search(line):
                    out.append((19, f"{path}:{i}", "holds a PostgreSQL URL with a password: keep it in the environment"))
    return out


def silenced(db: dict, rule: int, obj: str) -> bool:
    """A tier 2 finding on OBJ is silenced by a `COMMENT ON` it, or on its table, reading `jig D<rule>:`."""
    if rule in DATA_TIER1:
        return False
    parts = tuple(obj.split("."))
    keys = [parts, parts[:2]] if len(parts) >= 2 else [parts]
    return any(re.search(rf"\bjig D{rule}:\s*\S", db["comments"].get(k, "")) for k in keys)


# What PostgreSQL's messages put in quotes, in any language, and any word holding a digit or an inner
# dot or colon: a host or an address is one or the other, whatever the sentence around it says.
PG_NAMED = re.compile(r'["“”„«»「『][^"“”„«»「」『』]*["“”«»」』]'
                      r"|(?<![\w.:%/-])(?!pg_hba\.conf\b)[\w.:%/-]*(?:\d|\w[.:][\w:])[\w.:%/-]*", re.A)


PG_MARKS = '"“”„«»「」『』'


def hide_quoted(text: str, url: str) -> str:
    """TEXT with each quoted piece of URL hidden, its quote marks too. The piece may hold quote marks
    and line breaks of its own, so it runs to the last mark that still leaves a piece."""
    raw = os.fsencode(url)
    # Read as `text=True` read the message: undecodable bytes replaced, each line break a newline.
    urls = [re.sub("\r\n?", "\n", b.decode("utf-8", "replace")) for b in (raw, urllib.parse.unquote_to_bytes(raw))]

    def ours(start: int, end: int) -> bool:
        said = text[start + 1:end]
        if text[start] + text[end] == "«»":  # French pads them with a space
            said = said.removeprefix(" ").removesuffix(" ")
        said = re.sub(r"/\.s\.PGSQL\.\d+\Z", "", said)  # the server's own ending to a socket's folder
        # libpq quotes a URL's hosts, or its ports, as one list, gathered from between other parts.
        return bool(said.strip(",")) and any(all(part in u for part in said.split(",")) for u in urls)
    marks = [i for i, c in enumerate(text) if c in PG_MARKS]
    out, at = "", 0
    for start in marks:
        end = next((e for e in reversed(marks) if e > start and ours(start, e)), None) if start >= at else None
        if end is not None:
            out, at = out + text[at:start] + "<hidden>", end + 1
    return out + text[at:]


def pg_reason(stderr: str, url: str, var: str) -> str:
    """What psql or pg_dump printed, holding neither the URL in `$VAR`, a host nor an address. Every
    line, since the reason can stand on any of them."""
    # A host of one plain word outside quotes only the URL can tell. Found by its place there: a URL
    # libpq refuses is one urlsplit raises on.
    hosts = re.findall(r'(?:@|//(?![^/]*@)|,|\bhost(?:addr)?=)([^\s@/,:?&\[\]"]+)', url)
    known = re.compile(rf"(?<!\w)(?:{'|'.join(map(re.escape, hosts)) or '(?!)'})(?!\w)", re.I)
    # Before the split into lines: a line break in the password would part what the tool quotes.
    lines = [known.sub("<hidden>", PG_NAMED.sub("<hidden>", s.strip().replace(url, f"${var}")))
             for s in hide_quoted(stderr or "", url).splitlines() if s.strip()]
    return "; ".join(lines) or "it printed nothing"


def pg_env() -> dict:
    """The environment psql and pg_dump run in: their own messages in English, since another language
    may print a host, or a password read as one, with no quote marks to find it by."""
    env = {**os.environ, "LC_MESSAGES": "C"}
    if everything := env.pop("LC_ALL", ""):  # it would win over LC_MESSAGES
        env["LC_CTYPE"] = everything
    return env


def run_psql(url: str, sql: str, schema: str) -> subprocess.CompletedProcess:
    """SQL run on the database at URL, on standard input so `:'s'` and `:"s"` quote SCHEMA."""
    return subprocess.run(["psql", "--no-password", "-X", "-q", "-A", "-t", "-F", "|", "-v", "ON_ERROR_STOP=1",
                           "-v", f"s={schema}", url], input=sql, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=pg_env())


def schema_setup(root: Path, data: dict, existing: bool) -> int:
    """`jig schema setup`: create the development database's schema and mark it, or take the mark it
    already carries, and record the mark in the clone. Prints neither the URL, its host nor the
    server's address."""
    var = data.get("url_env") or "DATABASE_URL"
    url, schema = os.environ.get(var, ""), data.get("schema")
    lacks = [w for w, ok in (("`psql` on PATH: install PostgreSQL's client tools", shutil.which("psql")),
                             (f"URL in `${var}`", url), (f"`data.schema` in {CONFIG}", schema)) if not ok]
    if lacks:
        print(f"jig schema setup: no {' and no '.join(lacks)}. Nothing was written")
        return 1

    def failed(r: subprocess.CompletedProcess) -> int:
        print(f"jig schema setup: psql could not reach the database at `${var}`: {pg_reason(r.stderr, url, var)}")
        return 1
    r = run_psql(url, "select (select count(*) from pg_class c join pg_namespace n on n.oid = c.relnamespace "
                      "where n.nspname = :'s' and c.relkind in ('r', 'p', 'v', 'm', 'f')), coalesce(obj_description("
                      "(select oid from pg_namespace where nspname = :'s'), 'pg_namespace'), '');\n", schema)
    if r.returncode != 0:
        return failed(r)
    count, _, comment = r.stdout.rstrip("\n").partition("|")
    record = node_dir() / DEV_DATABASE
    had = read_text(record).strip() if record.is_file() else ""
    found = DEV_MARK_RE.search(comment)
    if not found and (comment.strip() or count.strip() != "0") and not existing:
        print(f"jig schema setup: the schema `{schema}` already holds tables, views or a comment, and jig marks "
              "only a new development database. On the owner's word that this is the development database, "
              "run it again with --existing")
        return 1
    mark = found.group(1) if found else secrets.token_hex(8)
    if had and had != mark:
        print(f"jig schema setup: this clone records another development database: delete {record} first, "
              "if this one replaces it. Nothing was written")
        return 1
    if not found:
        r = run_psql(url, f"create schema if not exists :\"s\";\ncomment on schema :\"s\" is '{DEV_MARK} {mark}';\n", schema)
        if r.returncode != 0:
            return failed(r)
    record.parent.mkdir(parents=True, exist_ok=True)
    write_text(record, mark + "\n")
    print(f"jig schema setup: the schema `{schema}` {'carried' if found else 'now carries'} this clone's "
          f"development mark, recorded in {record}")
    return 0


def cmd_schema(root: Path, args) -> int:
    """`jig schema check`: read a schema-only dump and fail on each broken data rule.
    `jig schema setup`: mark the development database (schema_setup)."""
    cfg = config_here(root)
    if not isinstance(cfg.get("data"), dict):
        print(f"jig schema {args.action}: {CONFIG} sets no `data`: this repo has no database under {DATA_RULES}")
        return 1
    data = cfg["data"]
    if args.action == "setup":
        return schema_setup(root, data, args.existing)
    if DATA_UNREAD in data:
        print(f"jig schema check: `data.{DATA_UNREAD}` in {CONFIG} is no longer read: delete it")
    var = data.get("url_env") or "DATABASE_URL"
    url = os.environ.get(var, "")
    if args.dump:
        p = Path(args.dump)
        if not p.is_file():
            print(f"jig schema check: no dump at {args.dump}")
            return 1
        text = read_text(p, errors="replace")
    else:
        if not shutil.which("pg_dump"):
            print("jig schema check: `pg_dump` is not on PATH: install PostgreSQL's client tools, or pass --dump <file>. "
                  "Nothing was read, so nothing passes")
            return 1
        if not url:
            print(f"jig schema check: `${var}` is not set: it holds the development database's URL ({CONFIG}, "
                  "`data.url_env`). Nothing was read, so nothing passes")
            return 1
        r = subprocess.run(["pg_dump", "--schema-only", "--no-password", url], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=pg_env())
        if r.returncode != 0 or not r.stdout.strip():
            print(f"jig schema check: pg_dump could not read the database at `${var}`: "
                  f"{pg_reason(r.stderr, os.environ.get(var, ''), var)}. Nothing was read, so nothing passes")
            return 1
        text = r.stdout
    db = parse_dump(text)
    if not db["tables"] and not db["views"] and not re.search(r"CREATE SCHEMA", text, re.I):
        print("jig schema check: the dump holds no schema, table or view: nothing to check, so nothing passes")
        return 1
    systems = config_of(read_systems_text(root)).get("systems") or {}
    migrations = data.get("migrations") or []
    own = (f"{DIR}/", ".claude/skills/database/")
    files = {}
    for f in tracked(root):
        if f.startswith(own) or matches(f, migrations):
            continue
        try:
            files[f] = read_text(root / f)
        except (OSError, UnicodeDecodeError, ValueError):
            continue
    record = node_dir() / DEV_DATABASE
    mark = read_text(record).strip() if record.is_file() else None
    if not mark and "private data" in (cfg.get("hazards") or []):
        print("D19: no development database is recorded in this clone (jig schema setup), so the check of "
              "which database this is did not run")
    found = sorted(((r, o, w) for r, o, w in schema_findings(db, cfg, systems, files, mark,
                                                             args.dump or f"${var}") if not silenced(db, r, o)),
                   key=lambda f: f[0])
    for r, o, w in found:
        print(f"D{r} {o}: {w}")
    if found:
        print(f"jig schema check: {len(found)} broken ({RULES_DIR}/{DATA_RULES}). A tier 2 rule on an object is "
              "silenced by `COMMENT ON` it reading `jig D<n>: <reason>`")
        return 1
    print(f"jig schema check: {len(db['tables'])} tables and {len(db['views'])} views hold the data rules")
    return 0
