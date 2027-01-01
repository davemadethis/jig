"""The search of what is committed and pushed, and the owner's identity."""
from __future__ import annotations

import bisect
import contextlib
import getpass
import hashlib
import json
import os
import re
import secrets
import shlex
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import date
from pathlib import Path

from jig.base.paths import CONFIG, DIR, EXPORT, RULES_DIR
from jig.base.git import (
    as_text, die, diff_path, git, git_bytes, git_common, in_index, main_root, read_raw)
from jig.base.files import python, read_json, read_text, write_text
from jig.board.board import Board, config_here, config_of, trunk_show
from jig.registry.names import TOOL_NAME, name_in, repo_token, token_key, token_key_file
from jig.registry.registry import checkout_of, declared, load_repos, repo_names, repos_file
from jig.family.family import (
    every_config, export_targets, family_heads, family_names_here, head_key, links_of, listed_config)
from jig.family.names import entry_labels, entry_of, https_form, my_entry

# What is pushed can't be taken back. Before a push, jig searches the commits the remote doesn't
# have yet for what the owner wouldn't publish, and refuses the push, naming each place.
NOREPLY = "users.noreply.github.com"
UUID = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
# A bare UUID passes: firmware names its Bluetooth services by one. On a line that speaks of a
# session, whatever stands between, it is that session's id.
SESSION_ID = re.compile(rf"\b[a-z]+_{UUID}\b|\bsession[_ :/-]{{1,3}}(?=[0-9a-z]*\d)[0-9a-z]{{16,}}\b", re.I)
SHORT_SESSION = re.compile(r"session[^\w\n]{1,4}(?:id[^\w\n]{1,4})?(?P<id>[a-z]+_(?=[0-9a-f]*\d)[0-9a-f]{6,})\b", re.I)
SESSION_WORD = re.compile(r"session|\bresum(?:e|ed|ing)\b|\bchat", re.I)
ANY_UUID = re.compile(rf"(?<![0-9a-f]){UUID}(?![0-9a-f])", re.I)
AUTHOR_KEYS = tuple(f"{who}.{k}" for who in ("user", "author", "committer") for k in ("name", "email"))
RELEASE_NOTES = "dist/notes-{version}.md"


def identity_file() -> Path:
    """The owner's GitHub name and no-reply address, and the names and emails they replace: one
    computer's, beside repos.json, and never in a repo."""
    return repos_file().parent / "identity.json"


def load_identity() -> dict | None:
    f = identity_file()
    if not f.exists():
        return None
    d = read_json(f)
    if not (d.get("name") and d.get("email") and all(
            isinstance(d.get(k), list) and all(isinstance(x, str) and x for x in d[k]) for k in ("names", "emails"))
            and all(isinstance(d.get(k, []), list) and all(isinstance(x, str) and x for x in d.get(k, []))
                    for k in ("homes", "users"))):
        die(f"{f} isn't what `jig privacy identity --apply` writes: run it again", 2)
    return {"homes": [], "users": [], **d}


def spelled(label: str) -> str:
    """LABEL's separators as a person varies them: north-star, north_star, NorthStar."""
    return r"[-_. ]?".join(re.escape(p) for p in re.split(r"[-_. ]+", label) if p)


def whole(label: str) -> str:
    """LABEL as a whole word, "_" ending a word as it does in code: north_star_init()."""
    return r"(?<![^\W_])" + spelled(label) + r"(?![^\W_])"


def privacy_terms(me: Path | None = None, conf: dict | None = None) -> dict:
    """What every commit and push is searched for (rules-workflow.md, What a push may hold): the
    owner's details, and every registered repo but ME's family and publics by any of its labels, its
    family name or a path into its folder. ME is this repo, unless an export writes another's
    text. CONF is ME's config in place of its trunk's. Who may read the text is the hooks'
    question (public_remote), not this one's."""
    me = me or main_root()
    ident, repos, key, fam = load_identity(), load_repos(), token_key(), family_names_here()
    conf = config_of(trunk_show(me, CONFIG) or "") if conf is None else conf
    mine_entry = my_entry(me)
    head = head_key(conf, mine_entry or "")
    my_family = (links_of(conf).family or links_of(listed_config(head) or {}).family or "").casefold()
    # The publics it exports to are in no family, but anyone may read them, so their names give nothing away.
    publics = {entry_of(e.target) for e in export_targets(trunk_show(me, EXPORT) or "") if e.visibility == "public"}
    # Only jig's own config adds a name that passes: another flavor's folder in a checkout may name any repo.
    own = lambda loc: {x for x in [config_here(loc).get("name")] if isinstance(x, str) and x}
    mine, others = {me.name} | own(me), []
    for n, e in repos.items():
        if head in (n, family_heads()[n]) or n in publics:
            mine |= {n, Path(e["path"]).name} | repo_names(e) | own(checkout_of(e))
        else:
            others.append((n, e))
    allowed = mine | {TOOL_NAME} | ({my_family} if my_family else set())
    out = []
    if ident:
        firsts = [n.split()[0] for n in ident["names"] if len(n.split()) > 1]
        out += [("email", ident["email"], re.compile(rf"(?<![\w.+-]){re.escape(x)}(?![\w-])", re.I)) for x in ident["emails"]]
        lasts = [n.split()[-1] for n in ident["names"] if len(n.split()) > 1]
        out += [("name", "the owner", re.compile(rf"(?<![^\W_]){re.escape(x)}(?![^\W_])")) for x in (*ident["names"], *firsts, *lasts)]
        out += [("name", "the owner", re.compile(r"(?<!\w)" + r"\s+".join(map(re.escape, x.split())) + r"(?!\w)", re.I))
                for x in ident["names"] if len(x.split()) > 1]
        out += [("user", "the owner", re.compile(whole(u), re.I)) for u in ident["users"] if re.search(r"\w", u)]
        allowed |= {ident["name"], ident["email"]}
    out.append(("session", "[id]", SESSION_ID))
    homes = {Path.home(), *(Path(h) for h in (ident or {}).get("homes", []))}
    for home in homes:
        # A home of one folder (/root) is everyone's, and names nobody.
        if len(home.parts) > 2:
            out += [("path", "~", re.compile(re.escape(h) + r"(?![\w-])", re.I if os.name == "nt" else 0))
                    for h in {home.as_posix(), str(home)}]
    rest = r"[^\s()<>`\"']*"
    for n, e in others:
        tok = repo_token(n, key) or "its token"
        into = lambda m, t=tok: t + (m.group("rest") or "").replace("\\", "/")
        # A path into its folder keeps the path inside it: repo-3f9a2c1b/docs/x.md.
        for at in sorted({Path(e["path"]).as_posix(), checkout_of(e).as_posix()}):
            out.append(("path", into, re.compile(re.escape(at) + rf"(?P<rest>/{rest})?(?![\w-])")))
        said = {c.get("name") for c in (every_config(checkout_of(e)) if checkout_of(e).is_dir() else [])}
        for lb in sorted(entry_labels(n, e) | {x for x in said if isinstance(x, str) and x}, key=len, reverse=True):
            if not name_in(lb, allowed) and re.search(r"\w", lb):
                out.append(("repo", tok, re.compile(whole(lb), re.I)))
    for f in sorted({f for f in fam if f.casefold() != my_family}, key=len, reverse=True):
        if not name_in(f, allowed) and re.search(r"\w", f):
            out.append(("family", repo_token(f, key) or "its token", re.compile(whole(f), re.I)))
    ok = sorted((a for a in allowed if re.search(r"\w", a)), key=len, reverse=True)
    return {"find": out, "allow": re.compile("|".join(whole(a) for a in ok) or r"(?!)", re.I), "identity": ident,
            "allowed": ok, "mine": mine, "key": key}


def privacy_spans(text: str, terms: dict) -> list[tuple[int, int, str, str]]:
    """(start, end, kind, what to write instead) for each find in TEXT, none overlapping."""
    hits = [(m.start(), m.end(), kind, new(m) if callable(new) else new)
            for kind, new, pat in terms["find"] for m in pat.finditer(text)]
    if SESSION_WORD.search(text):
        hits += [(m.start(), m.end(), "session", "[id]") for m in ANY_UUID.finditer(text)]
        hits += [(*m.span("id"), "session", "[id]") for m in SHORT_SESSION.finditer(text)]
    if not hits:
        return []
    fine = [m.span() for m in terms["allow"].finditer(text)]
    out, at, starts = [], 0, [a for a, _ in fine]
    for s, e, kind, new in sorted(hits, key=lambda h: (h[0], -h[1])):
        i = bisect.bisect_right(starts, s) - 1
        if s < at or (i >= 0 and e <= fine[i][1]):
            continue
        out.append((s, e, kind, new))
        at = e
    return out


def scrubbed(text: str, spans: list) -> str:
    out, at = [], 0
    for s, e, _, new in spans:
        out += [text[at:s], new]
        at = e
    return "".join([*out, text[at:]])


def own_author(name: str, email: str, ident: dict) -> bool:
    """Whether a commit's person is the owner under another name or address than GitHub's."""
    login = ident["name"].casefold()
    ours = email.casefold() in {ident["email"].casefold(), f"{login}@{NOREPLY}"}
    if ours and name == ident["name"]:
        return False
    return ours or name == ident["name"] or name in ident["names"] \
        or email.casefold() in {x.casefold() for x in ident["emails"]}


def commit_people(raw: str) -> list[tuple[str, str, str]]:
    """(role, name, email) from a raw commit or tag object's header."""
    return [(m.group(1), m.group(2), m.group(3)) for m in re.finditer(
        r"^(author|committer|tagger) (.*?) ?<([^<>\n]*)> \d+ [-+]\d+$", raw.partition("\n\n")[0], re.M)]


def unpushed(refs: list, remote: str) -> list[str]:
    """The commits REFS would send that the remote doesn't have, oldest first."""
    tips = [r[1] for r in refs if set(r[1]) != {"0"}]
    if not tips:
        return []
    there = [r[3] for r in refs if set(r[3]) != {"0"}
             and subprocess.run(["git", "cat-file", "-e", r[3]], capture_output=True).returncode == 0]
    known = [f"--remotes={remote}"] if remote in git("remote").splitlines() else []
    return as_text(git_bytes("rev-list", "--topo-order", "--reverse", *tips, "--not", *known, *there)).split()


def sent_lines(commits: list[str]) -> list[tuple[str, str, int, str, bool]]:
    """(commit, path, line number, text, added) for every line each commit adds and its neighbours;
    in a merge, added is what neither side had. One commit at a time, so a line added and later
    removed is still seen."""
    if not commits:
        return []
    raw = as_text(git_bytes(
        "-c", "core.quotePath=false", "-c", "log.showRoot=true", "-c", "log.showSignature=false",
        "-c", "diff.suppressBlankEmpty=false", "log",
        "--no-walk=unsorted", "--stdin", "--format=%x01%H", "-p", "--cc", "-U1", "--text", "--no-color", "--no-ext-diff",
        "--no-textconv", "--no-renames", "--src-prefix=a/", "--dst-prefix=b/", data="\n".join(commits).encode()))
    return text_rows(diff_lines(raw), lambda c: git("rev-list", "--parents", "-n1", c).split()[1:])


def diff_lines(raw: str, commit: str = "") -> list[tuple[str, str, int, str, bool]]:
    """(commit, path, line number, text, added) for each line RAW's new side shows, a `-U1` diff:
    git log's, each commit after a \\x01 line, or one diff of COMMIT's. A combined diff's line is
    added only where it is new against every parent."""
    out, path, n, width, body = [], "", 0, 1, False
    for line in raw.split("\n"):
        if line.startswith("\x01"):
            commit, body = line[1:], False
        elif line.startswith("diff --"):
            path, body = "", False
        elif line.startswith("@@"):
            m = re.match(r"(@@+) .*?\+(\d+)", line)
            width, n, body = len(m.group(1)) - 1, int(m.group(2)), True
        elif not body and line.startswith("+++ "):
            path = diff_path(line[4:])
        elif body and line[:width] and "-" not in line[:width] and not line.startswith("\\"):
            out.append((commit, path, n, line[width:], line[:width] == "+" * width))
            n += 1
    return out


def text_rows(rows: list, parents) -> list[tuple[str, str, int, str, bool]]:
    """ROWS with each file a NUL shows in read by the file itself, since --text reads past
    .gitattributes: real binary dropped, UTF-16 read whole, its added lines those no PARENTS(commit) held."""
    odd = {(c, p) for c, p, _, s, _ in rows if "\0" in s}
    out = [r for r in rows if r[:2] not in odd]
    for c, p in sorted(odd):
        text = blob_text(show_blob(c, p))[0]
        if text is not None:
            had = {l for par in parents(c) for l in (blob_text(show_blob(par, p))[0] or "").split("\n")}
            out += [(c, p, n, l, l not in had) for n, l in enumerate(text.split("\n"), 1)]
    return out


def line_spans(rows: list, terms: dict):
    """(commit, path, line number, text, finds, break) for each added line of ROWS, then for the line
    and the next read as one, where either is added: there only a find that crosses the break
    counts, since the line alone answers for the rest. BREAK is the span the break takes in the
    text: a space, or nothing where the name's own separator stands at it. A dot ending the line is
    a sentence's."""
    for (c, p, n, s, new), after in zip(rows, [*rows[1:], None]):
        if new:
            yield c, p, n, s, privacy_spans(s, terms), None
        if after and after[:3] == (c, p, n + 1) and (new or after[4]):
            head, tail = s.rstrip(), after[3].lstrip()
            gap = "" if head.endswith(("-", "_")) or tail.startswith(("-", "_", ".")) else " "
            both, a, b = head + gap + tail, len(head), len(head + gap)
            yield c, p, n, both, [x for x in privacy_spans(both, terms) if x[0] < a and x[1] > b], (a, b)


def show_blob(commit: str, path: str) -> bytes:
    """PATH's bytes at COMMIT, or in the index for ":"; empty where it isn't a file."""
    if commit == ":":
        row = as_text(git_bytes("--literal-pathspecs", "ls-files", "-s", "-z", "--", path)).split("\0")[0].split("\t")[0].split()
        return git_bytes("cat-file", "blob", row[1]) if len(row) == 3 else b""
    rows = as_text(git_bytes("--literal-pathspecs", "ls-tree", "--full-tree", "-z", commit, "--", path))
    row = rows.split("\0")[0].split("\t")[0].split()
    return git_bytes("cat-file", "blob", row[2]) if len(row) == 3 and row[1] == "blob" else b""


def blob_text(raw: bytes) -> tuple[str | None, str | None]:
    """A file's text and its encoding; (None, None) for real binary content, as git tells it: a NUL
    near the start, where it isn't UTF-16's."""
    if b"\0" not in raw[:8000]:
        return as_text(raw), "utf-8"
    enc = {b"\xff\xfe": "utf-16-le", b"\xfe\xff": "utf-16-be"}.get(raw[:2])
    if not enc:
        head = raw[:8000]
        even, odd = head[::2].count(0) / len(head[::2]), head[1::2].count(0) / max(1, len(head[1::2]))
        enc = "utf-16-le" if odd > .4 and even < .05 else "utf-16-be" if even > .4 and odd < .05 else None
    try:
        return (raw.decode(enc), enc) if enc else (None, None)
    except UnicodeDecodeError:
        return None, None


def privacy_scan(root: Path, refs: list, remote: str, files: list | tuple = (), text: bool = True) -> list[dict]:
    """Every find in what REFS ((local ref, sha, remote ref, remote sha) each) would send, and in
    FILES, documents a release sends beside them. TEXT off looks at authors alone."""
    terms = privacy_terms()
    ident, finds = terms["identity"], []

    def add(where: str, slot: tuple, s: str, spans: list, fix: str = "", brk: tuple | None = None) -> None:
        for a, b, kind, new in spans:
            # A name split by a line break stands nowhere as printed, so the cleanup needs its pattern.
            split = brk and re.escape(s[a:brk[0]]) + r"[^\S\n]*\n[^\S\n]*" + re.escape(s[brk[1]:b])
            finds.append({"where": where, "what": s[a:b], "kind": kind, "slot": slot, "before": s,
                          "after": scrubbed(s, spans), "new": new, "fix": fix, "split": split})

    def look(where: str, slot: tuple, s: str, fix: str = "") -> None:
        add(where, slot, s, privacy_spans(s, terms) if text else [], fix)

    def person(where: str, slot: tuple, raw: str) -> None:
        for role, name, email in commit_people(raw) if ident else []:
            if own_author(name, email, ident):
                finds.append({"where": f"{where}, {role}", "what": f"{name} <{email}>", "kind": "author", "slot": slot,
                              "before": f"{name} <{email}>", "after": f"{ident['name']} <{ident['email']}>", "fix": ""})

    commits = unpushed(refs, remote)
    for c in commits:
        raw = as_text(git_bytes("cat-file", "commit", c))
        person(f"commit {c[:12]}", ("author", c), raw)
        for s in raw.partition("\n\n")[2].split("\n"):
            look(f"commit {c[:12]}, its message", ("message", c), s)
    if text:
        binary: dict[tuple[str, str], bool] = {}

        def is_binary(c: str, path: str) -> bool:
            # Binary or text is the whole file's to say, not that one line's.
            if (c, path) not in binary:
                binary[c, path] = blob_text(show_blob(c, path))[1] is None
            return binary[c, path]
        for c, path, n, s, spans, brk in line_spans(sent_lines(commits), terms):
            if spans and not is_binary(c, path):
                add(f"commit {c[:12]}, {path}:{n}", ("file", path), s, spans, brk=brk)
        names = as_text(git_bytes("-c", "core.quotePath=false", "-c", "log.showRoot=true", "-c", "log.showSignature=false",
                                  "log", "--no-walk=unsorted", "--stdin", "--format=%x01%H", "--name-only", "-c",
                                  "--diff-filter=A", "--no-renames", data="\n".join(commits).encode())) if commits else ""
        c = ""
        for p in names.split("\n"):
            if p.startswith("\x01"):
                c = p[1:]
            elif p:
                look(f"commit {c[:12]}, the file name {p}", ("name", p), p,
                     f"git mv {shlex.quote(p)} <new name>, then fold that into {c[:12]}, so that no unpushed commit holds the old name")
    for local, sha, there, had in refs:
        if set(sha) == {"0"}:
            continue
        kind, _, short = there.removeprefix("refs/").partition("/")
        if kind == "tags":
            look(f"the tag name {short}", ("name", there), short,
                 f"git tag -a <new name> {shlex.quote(short + '^{}')} && git tag -d {shlex.quote(short)}")
        elif set(had) == {"0"}:
            look(f"the branch name {short}", ("name", there), short,
                 f"git branch -m {shlex.quote(short)} <new name>" if local == there else
                 f"git push {shlex.quote(remote)} {shlex.quote(local.removeprefix('refs/heads/'))}:<new name>")
        if git("cat-file", "-t", sha) == "tag" and sha != had:
            raw = as_text(git_bytes("cat-file", "tag", sha))
            person(f"tag {short}", ("tagger", local), raw)
            for s in raw.partition("\n\n")[2].split("\n"):
                look(f"tag {short}, its message", ("tag", local), s)
    for f in files:
        for n, s in enumerate(read_raw(f).split("\n"), 1):
            look(f"{f.relative_to(root).as_posix()}:{n}", ("doc", str(f)), s)
    return finds


def staged_finds(there: Path, folder: Path) -> list[str]:
    """Each place in the files of FOLDER, bound for the repo at THERE, that names what anyone who can
    read that repo may not: the file, the line and the kind, never the text. None for a private one."""
    conf = declared(there)[0]
    if links_of(conf).visibility != "public":
        return []
    terms, out = privacy_terms(there, conf), []
    for f in sorted(p for p in folder.rglob("*") if p.is_file()):
        name = f.relative_to(folder).as_posix()
        for n, s in enumerate([name, *(blob_text(f.read_bytes())[0] or "").split("\n")]):
            out += [(f"{name}:{n}" if n else f"the name of {name}") + f" ({kind})" for kind in
                    dict.fromkeys(k for _, _, k, _ in privacy_spans(s, terms))]
    return out


def remote_is_public(url: str) -> bool:
    """Whether anyone can read the remote: asked of it with no sign-in. No clear answer (offline, a
    host that isn't there) counts as public, so a failure never lets text out."""
    url = https_form(url)
    if url is None:
        return False
    with tempfile.TemporaryDirectory() as empty:
        # An empty home and a folder in no repo: no helper, header or saved sign-in is read.
        env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_CONFIG", "GIT_ASKPASS", "SSH_ASKPASS"))
               and k not in ("GIT_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX")}
        env.update(HOME=empty, USERPROFILE=empty, XDG_CONFIG_HOME=empty, GIT_TERMINAL_PROMPT="0", LC_ALL="C",
                   GIT_CEILING_DIRECTORIES=str(Path(empty).parent))
        try:
            p = subprocess.run(["git", "-c", "credential.helper=", "-c", "core.askPass=", "ls-remote", url, "HEAD"],
                               capture_output=True, cwd=empty, env=env, timeout=30)
        except (OSError, subprocess.TimeoutExpired):
            return True
    said = p.stderr.decode(errors="replace").lower()
    return p.returncode == 0 or not any(s in said for s in (
        "could not read username", "authentication failed", "terminal prompts disabled", "not found",
        "error: 401", "error: 403", "error: 404"))


def privacy_finds(root: Path, refs: list, remote: str, url: str, files=()) -> list[dict]:
    """What refuses a push: every author find, and the text finds when anyone can read the remote.
    The commit hook's own search, run again over what is sent, as a backstop."""
    finds = privacy_scan(root, refs, remote, files)
    texts = [f for f in finds if f["kind"] != "author"]
    return finds if not texts or remote_is_public(url) else [f for f in finds if f["kind"] == "author"]


def public_remote() -> str:
    """The first of this repo's remotes, fetch or push address, that anyone can read; empty when
    none is. Only there is a commit searched (rules-workflow.md, What a push may hold)."""
    for r in git("remote").split():
        for url in dict.fromkeys([git("remote", "get-url", r), git("remote", "get-url", "--push", r)]):
            if url and remote_is_public(url):
                return url
    return ""


def short_code(*parts) -> str:
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()[:12]


def push_code(refs: list, url: str, finds: list[dict]) -> str:
    """One push: these refs at these commits, to this remote, with these finds."""
    return short_code(url, sorted(list(r[1:]) for r in refs), sorted([f["where"], f["what"]] for f in finds))


def privacy_state() -> Path:
    return git_common() / "jig" / "privacy.json"


def privacy_permits() -> Path:
    """Each push the owner let through, with their words, and when it went: kept as a record."""
    return git_common() / "jig" / "privacy-permits.log"


def permit_rows() -> list[list[str]]:
    f = privacy_permits()
    return [l.split("\t") for l in read_text(f).splitlines()] if f.exists() else []


def permit_left(code: str, arrived: int | None) -> bool:
    """Whether the owner's word for CODE still stands. A release's is spent when it is used; a push's
    when git's record shows these commits reached the remote since (ARRIVED, against the count
    then), as git tells a hook a dry run and a push alike."""
    rows = [r for r in permit_rows() if len(r) > 4 and r[1] == code]
    if arrived is None:
        return [r[0] for r in rows].count("allow") > [r[0] for r in rows].count("used")
    return any(r[0] == "allow" for r in rows) and arrived <= max(int(r[4]) for r in rows if r[0] == "allow")


def permit_write(kind: str, code: str, why: str = "", arrived: int = 0) -> None:
    f = privacy_permits()
    f.parent.mkdir(parents=True, exist_ok=True)
    with f.open("a", encoding="utf-8", newline="\n") as h:
        h.write("\t".join((kind, code, date.today().isoformat(), " ".join(why.split()), str(arrived))) + "\n")


def push_arrived(refs: list, remote: str) -> int:
    """How often git's record of the remote's branches (the reflog of its tracking refs) shows these
    commits reaching them."""
    return sum(git("log", "-g", "--format=%H", f"refs/remotes/{remote}/{there.removeprefix('refs/heads/')}", "--").split().count(sha)
               for _, sha, there, _ in refs if there.startswith("refs/heads/") and set(sha) != {"0"})


def find_line(x: dict) -> str:
    """One find as the writer reads it: where, what, and what to write instead."""
    return f"  {x['where']}: {x['what']}" + (f"\n    rename it: {x['fix']}" if x["fix"] else
                                            f" → {x['new']}" if x.get("new") else "")


def find_places(finds: list[dict]) -> list[str]:
    """Each find's place and kind, without the text found, even where a file's name holds it."""
    terms = privacy_terms()
    return list(dict.fromkeys(f"{scrubbed(x['where'], privacy_spans(x['where'], terms))}: {x['kind']}" for x in finds))


def family_hint(finds: list[dict]) -> str:
    """For a find that is another repo: the other answer, when it is of this repo's family."""
    return ("\nA repo of this one's family is named plainly once a member's config names the `head` they share, on the "
            f"owner's yes ({RULES_DIR}/rules-repos.md)"
            if any(x.get("kind") in ("repo", "family") for x in finds) else "")


def no_key_hint(finds: list[dict]) -> str:
    return (f"No token key on this machine, so no token is shown: `{python()} {DIR}/jig.py privacy identity --apply` "
            f"makes {token_key_file().as_posix()}; copy it from a machine that has one, so the tokens agree.\n"
            if any(x.get("new") == "its token" or str(x.get("new", "")).startswith("its token/") for x in finds) else "")


def refuse_push(what: str, refs: list, remote: str, url: str, finds: list[dict], files=()) -> bool:
    """Print the refusal of WHAT and remember it for `jig privacy`; False when the owner let it through."""
    if not finds:
        return False
    code = push_code(refs, url, finds)
    release = what.endswith("release")
    if permit_left(code, None if release else push_arrived(refs, remote)):
        if release:
            permit_write("used", code)
        print(f"jig: {what} goes through once, on the owner's word ({len(finds)} found)", file=sys.stderr)
        return False
    f = privacy_state()
    f.parent.mkdir(parents=True, exist_ok=True)
    write_text(f, json.dumps({"refs": refs, "remote": remote, "url": url, "code": code,
                              "files": [str(x) for x in files]}) + "\n")
    print(f"jig: {what} is refused, and nothing was sent. It holds what no commit holds "
          f"({RULES_DIR}/rules-workflow.md, What a push may hold):", file=sys.stderr)
    # A release's output is kept and passed on, so it names places alone.
    for line in ([f"  {p}" for p in find_places(finds)] if release else map(find_line, finds)):
        print(line, file=sys.stderr)
    print(f"{no_key_hint(finds)}" + (f"See each and what to write instead with `{python()} {DIR}/jig.py privacy`: write that"
                                     if release else "Write what each arrow gives") + f" in a new commit, or clean the history (`{python()} {DIR}/jig.py "
          f"privacy history`).\nTo let this one {what.split()[-1]} through, on the owner's word: {python()} {DIR}/jig.py "
          f"privacy --allow {code} --why \"<the owner's words>\"", file=sys.stderr)
    return True


def staged_lines() -> list[tuple[str, str, int, str, bool]]:
    """(":", path, line number, text, added) for each line the index adds to HEAD, or holds in a
    first commit, and its neighbours. In a merge, added is only what neither side holds: text either
    branch already committed never blocks it."""
    head = git("rev-parse", "-q", "--verify", "HEAD")
    base = head or as_text(git_bytes("hash-object", "-t", "tree", "--stdin")).strip()
    raw = as_text(git_bytes("-c", "core.quotePath=false", "-c", "diff.suppressBlankEmpty=false", "diff", "--cached",
                            "-U1", "--text", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames",
                            "--src-prefix=a/", "--dst-prefix=b/", base))
    parents = [p for p in (head, git("rev-parse", "-q", "--verify", "MERGE_HEAD")) if p]
    rows = text_rows(diff_lines(raw, ":"), lambda c: parents if c == ":" else [])
    theirs = parents[1:]
    if theirs:
        held: dict[str, set] = {}
        for _, p, *_ in rows:
            if p not in held:
                held[p] = {l for t in theirs for l in (blob_text(show_blob(t, p))[0] or "").split("\n")}
        rows = [(c, p, n, l, new and l not in held[p]) for c, p, n, l, new in rows]
    return rows


def commit_finds(name: str, rest: list) -> list[dict]:
    """What a commit about to be made holds that no commit holds: in the lines and file names it
    adds (pre-commit) or in its message (commit-msg)."""
    # The commit that joins a family names its head, so on trunk, where alone the config changes
    # (R5), the config is read as the commit leaves it.
    joins = git("branch", "--show-current") == Board.trunk_name(main_root())
    terms, finds = privacy_terms(conf=config_of(in_index(CONFIG, True)) if joins else None), []

    def add(where: str, s: str, spans: list) -> None:
        for a, b, kind, new in spans:
            finds.append({"where": where, "what": s[a:b], "kind": kind, "new": new, "fix": ""})

    def look(where: str, s: str) -> None:
        add(where, s, privacy_spans(s, terms))
    if name == "commit-msg":
        text = read_text(Path(rest[0]), errors="replace") if rest else ""
        for k, s in enumerate(text.split("\n"), 1):
            if s.startswith("# ------------------------ >8 ------------------------"):
                break
            if not s.startswith("#"):
                look(f"the commit message, line {k}", s)
        return finds
    for _, path, n, s, spans, _ in line_spans(staged_lines(), terms):
        add(f"{path}:{n}", s, spans)
    # In a merge, a name either side already holds is not new, as with its lines.
    sides = [p for p in ("HEAD", git("rev-parse", "-q", "--verify", "MERGE_HEAD")) if p]
    added = set.intersection(*(set(filter(None, as_text(git_bytes(
        "-c", "core.quotePath=false", "diff", "--cached", "--name-only", "--diff-filter=A", "--no-renames", "-z",
        *([side] if git("rev-parse", "-q", "--verify", side) else []))).split("\0"))) for side in sides))
    for p in sorted(added):
        look(f"the file name {p}", p)
    return finds


def default_push(root: Path) -> tuple[list, str, str]:
    """What a plain push of this branch would send, when no push has been refused."""
    branch = git("branch", "--show-current")
    remote = git("config", f"branch.{branch}.remote") or (git("remote").splitlines() or [""])[0]
    if not branch or not remote:
        return [], "", ""
    had = git("rev-parse", "-q", "--verify", f"refs/remotes/{remote}/{branch}") or "0" * 40
    return ([[f"refs/heads/{branch}", git("rev-parse", "HEAD"), f"refs/heads/{branch}", had]], remote,
            git("remote", "get-url", "--push", remote))


def release_notes(root: Path, board: "Board", version: str) -> list[Path]:
    """The release's notes: text a release sends that no push carries."""
    rel = (board.data.get("release") or {}).get("notes") or RELEASE_NOTES
    f = root / rel.replace("{version}", version)
    return [f] if f.is_file() else []


def merge_privacy(root: Path, msg: str) -> list[str]:
    """What a merge message holds that no commit holds, when the remote its trunk is pushed to is public."""
    _, _, url = default_push(root)
    hits = [msg[s:e] for s, e, *_ in privacy_spans(msg, privacy_terms())] if url else []
    return hits if hits and remote_is_public(url) else []


def cmd_privacy(root: Path, args) -> int:
    """Show what a refused push holds and what to write instead; let it through once on the
    owner's word; or list every find in this repo's history (`history`)."""
    if args.action == "history":
        return privacy_history(root, args)
    if args.allow:
        st = read_json(privacy_state())
        if st.get("code") != args.allow:
            die(f"{args.allow} isn't the code of the last push jig refused ({st.get('code') or 'none'})", 2)
        if not (args.why or "").strip():
            die("--why takes the owner's words", 2)
        permit_write("allow", args.allow, args.why, push_arrived(st["refs"], st["remote"]))
        print("The same push goes through once: push again.")
        return 0
    st = read_json(privacy_state())
    refs, remote, url = (st["refs"], st["remote"], st["url"]) if st.get("refs") else default_push(root)
    # By name, so a branch that moved since the refusal is read where it is now.
    refs = [[l, git("rev-parse", "-q", "--verify", l) or sha, r, had] if l.startswith("refs/") else [l, sha, r, had]
            for l, sha, r, had in refs]
    files = [Path(f) for f in st.get("files", []) if Path(f).is_file()]
    if not refs:
        die("no refused push here, and this branch has no remote to push to", 2)
    finds = privacy_finds(root, refs, remote, url, files)
    if not finds:
        print("Nothing found: push again.")
        return 0
    for x in finds:
        print(find_line(x))
    print(f"{no_key_hint(finds)}Nothing is changed. Write what each arrow gives in a new commit; what is already "
          f"committed stays in the history until it is cleaned (`{python()} {DIR}/jig.py privacy history`).")
    return 1


def release_finds(root: Path, terms: dict) -> tuple[list[dict], str]:
    """Each find in the GitHub releases' notes and attached files, and why none could be read."""
    gh = shutil.which("gh")
    if not gh:
        return [], "no `gh`, so the releases' notes and files weren't read"
    if not any("github.com" in git("remote", "get-url", r, cwd=str(root)) for r in git("remote", cwd=str(root)).split()):
        return [], "no GitHub remote, so no releases to read"
    p = subprocess.run([gh, "release", "list", "--limit", "1000", "--json", "tagName"], capture_output=True, cwd=root)
    if p.returncode:
        return [], f"gh release list: {p.stderr.decode(errors='replace').strip() or 'failed'}"
    finds = []

    def look(where: str, text: str) -> None:
        for n, s in enumerate(text.split("\n"), 1):
            for a, b, kind, new in privacy_spans(s, terms):
                finds.append({"where": f"{where}:{n}", "what": s[a:b], "kind": kind, "new": new, "fix": ""})
    for tag in [r["tagName"] for r in json.loads(p.stdout or b"[]")]:
        v = subprocess.run([gh, "release", "view", tag, "--json", "body"], capture_output=True, cwd=root)
        look(f"release {tag}, its notes", json.loads(v.stdout or b"{}").get("body") or "" if not v.returncode else "")
        with tempfile.TemporaryDirectory() as tmp:
            if subprocess.run([gh, "release", "download", tag, "--dir", tmp], capture_output=True, cwd=root).returncode:
                continue
            for f in sorted(Path(tmp).rglob("*")):
                if not f.is_file():
                    continue
                raw = f.read_bytes()
                if zipfile.is_zipfile(f):
                    with zipfile.ZipFile(f) as z:
                        for m in z.namelist():
                            look(f"release {tag}, {f.name}, the file name", m)
                            text = blob_text(z.read(m))[0]
                            if text is not None:
                                look(f"release {tag}, {f.name}, {m}", text)
                elif (text := blob_text(raw)[0]) is not None:
                    look(f"release {tag}, {f.name}", text)
    return finds, ""


def privacy_history(root: Path, args) -> int:
    """`privacy history`: every find in every branch and tag here, read-only; with --replacements,
    the cleanup's replacements file and mailmap, written beside identity.json, never in a repo."""
    z = "0" * 40
    refs = [[r, sha, r, z] for sha, r in (l.split() for l in git(
        "for-each-ref", "--format=%(objectname) %(refname)", "refs/heads", "refs/tags").splitlines())]
    finds = privacy_scan(root, refs, "")
    more, why = release_finds(root, privacy_terms())
    finds += more
    for x in finds:
        print(find_line(x) if x["kind"] != "author" else f"  {x['where']}: {x['what']} → {x['after']}")
    if why:
        print(f"({why})")
    print(f"{len(finds)} found in {len(refs)} branches and tags" + ("" if finds else ": nothing to clean"))
    if finds:
        print(no_key_hint(finds), end="")
    if not args.replacements:
        return 1 if finds else 0
    name = my_entry()
    tok = repo_token(name) if name else None
    if not tok:
        die("the replacements are filed under this repo's token: " + (
            f"`{python()} {DIR}/jig.py repos add` first" if not name else
            f"no token key: `{python()} {DIR}/jig.py privacy identity --apply`"), 2)
    if any(x.get("new") == "its token" or str(x.get("new", "")).startswith("its token/") for x in finds):
        die("a find has no token to write: make the key first", 2)
    out = identity_file().parent / "cleanup" / tok
    out.mkdir(parents=True, exist_ok=True)
    texts = {f"regex:{x['split']}" if x.get("split") else f"literal:{x['what']}":
             (x["what"], x["new"]) for x in finds if x["kind"] != "author" and x.get("new")}
    # Longest first, so a path is replaced whole before a name inside it.
    write_text(out / "replacements.txt", "".join(f"{old}==>{new}\n" for old, (_, new) in
                                                 sorted(texts.items(), key=lambda t: (-len(t[1][0]), t[0]))))
    ident = load_identity() or {}
    mailmap = sorted({f"{ident.get('name')} <{ident.get('email')}> {x['what']}\n" for x in finds if x["kind"] == "author"})
    write_text(out / "mailmap", "".join(mailmap))
    print(f"wrote {(out / 'replacements.txt').as_posix()} and {(out / 'mailmap').as_posix()}")
    print(f"after the rewrite, one trunk commit rewrites the hash on each handoff note's Commit: line: "
          f"{RULES_DIR}/rules-workflow.md, After a history rewrite")
    return 0


def cmd_identity(args) -> int:
    """Learn the owner's GitHub name and no-reply address, and on their yes make every commit
    on this computer carry them and nothing else."""
    try:
        was = load_identity() or {}
    except SystemExit:
        was = {}
    login, uid = args.github, args.id
    if login and not uid and login == was.get("name"):
        login = None
    if not (login and uid) and not (was and not login):
        gh = shutil.which("gh")
        p = subprocess.run([gh, "api", "user", "--jq", '.login + " " + (.id | tostring)'], capture_output=True) if gh else None
        if p and p.returncode == 0 and len(p.stdout.split()) == 2:
            got = p.stdout.decode().split()
            login, uid = login or got[0], uid or (got[1] if not login or login == got[0] else None)
    if login and uid:
        name, email = login, f"{uid}+{login}@{NOREPLY}"
    elif was and not login:
        name, email = was["name"], was["email"]
    else:
        die("which GitHub account? `jig privacy identity --github <name> --id <number>` "
            "(the number is `id` at https://api.github.com/users/<name>)", 2)
    repos = [p for p in map(checkout_of, load_repos().values()) if p.is_dir() and git("rev-parse", "--git-dir", cwd=str(p))]
    names, emails = set(was.get("names", [])) | set(args.name or []), set(was.get("emails", [])) | set(args.email or [])
    sets, drops = [], []
    for key in AUTHOR_KEYS:
        want = {"name": name, "email": email}[key.split(".")[1]]
        bag = names if key.endswith("name") else emails
        for scope, where in (("--global", None), *(("--local", p) for p in repos)):
            have = git("config", scope, "--get-all", key, cwd=str(where) if where else None).splitlines()
            bag.update(have)
            if scope == "--global" and key.startswith("user.") and have != [want]:
                sets.append((key, want, ", ".join(have) or "unset"))
            elif have and have != [want]:
                drops.append((scope, where, key, ", ".join(have)))
    names -= {name, ""}
    emails -= {email, ""}
    # This machine's home folder and username, and each other machine's the owner names: a
    # path or login in text names them as surely as their name does.
    homes = {*was.get("homes", []), Path.home().as_posix(), *(Path(h).expanduser().as_posix() for h in args.home or [])}
    users = {*was.get("users", []), getpass.getuser(), *(Path(h).name for h in args.home or [])} - {""}
    data = {"name": name, "email": email, "names": sorted(names), "emails": sorted(emails),
            "homes": sorted(homes), "users": sorted(users)}
    print(f"Every commit and tag: {name} <{email}>")
    print(f"Refused in every commit: {', '.join([*data['names'], *data['emails']]) or 'no other name or email found'} "
          "(add one with --name or --email)")
    print(f"  home folders: {', '.join(data['homes'])}; usernames: {', '.join(data['users'])} "
          "(another machine's with --home <its home folder>)")
    if not token_key():
        print(f"  and a token key, written once to {token_key_file().as_posix()}: copy it to the owner's other "
              "machines, so every token agrees")
    for key, want, have in sets:
        print(f"  git's own {key}: {have} → {want}")
    for scope, where, key, have in drops:
        print(f"  {'git' if scope == '--global' else where}: {key} {have} → removed")
    if not args.apply:
        print("\nNothing is changed. On the owner's yes: the same command with --apply")
        return 0
    identity_file().parent.mkdir(parents=True, exist_ok=True)
    write_text(identity_file(), json.dumps(data, indent=2) + "\n")
    if not token_key():
        token_key_file().write_bytes(secrets.token_bytes(32))
        with contextlib.suppress(OSError):
            token_key_file().chmod(0o600)
        token_key.cache_clear()
    for key, want, _ in sets:
        git("config", "--global", "--replace-all", key, want, check=True)
    for scope, where, key, _ in drops:
        git("config", scope, "--unset-all", key, check=True, cwd=str(where) if where else None)
    rc = 0
    for p in repos:
        got = [git("config", k, cwd=str(p)) for k in ("user.name", "user.email")]
        if got != [name, email]:
            print(f"{p}: git still says {' '.join(got)}: another of its config files sets it")
            rc = 1
    print(f"wrote {identity_file().as_posix()}")
    return rc
