"""The glossary's form, and reading, sorting and adding terms."""
from __future__ import annotations

import re
from pathlib import Path

from jig.base.paths import GLOSSARY
from jig.base.git import die, git, main_root, read_raw, write_raw
from jig.base.markdown import link_spans, plain, refs_of, table_cells, unfenced
from jig.board.board import own_name
from jig.registry.names import name_in
from jig.family.names import this_repo_names

# A glossary kept as a section of the root README, which adoption moves to GLOSSARY by hand.
README_GLOSSARY = "## Glossary"
GLOSSARY_TITLE = "Glossary"
BASIC_TERMS = "Basic terms"
# The field lines a glossary heading may carry: a product H1 its `Repo:` (the repo that builds
# it, or `none`) and `Kind:`, a term in a metarepo's glossary `Binds:`. `Owner:` is the field
# `Repo:` replaced, read only to refuse it and by update's rewrite.
GLOSSARY_FIELD = re.compile(r"^(Repo|Kind|Binds|Owner):[ \t]*(.*?)[ \t]*$")
PRODUCT_KINDS = ("software", "hardware")


def glossary_seed(name: str = "") -> str:
    """The glossary init writes: the title, `Basic terms`, and in a stand-alone repo its software
    product, named for the board's NAME, so control and `--owner` work from the start."""
    out = (f"# {GLOSSARY_TITLE}\n\n# {BASIC_TERMS}\n\n"
           "<!-- A term every product uses, as an ### heading: what it means, and what it is not. -->\n")
    if name:
        out += (f"\n# {name}\n\nRepo: {name}\nKind: software\n\n<!-- What {name} is. Its features "
                "are ## headings under it, and its terms ### headings: under it before its first "
                "feature, or under the feature they belong to. -->\n")
    return out


# A term written as a bold word opening its paragraph, then a dash or colon on that line:
# `**mote** — …`, `**operation** (registry op) — …`, `**seam:** …`.
BOLD_TERM = re.compile(r"^\*\*([^*]+?)(:?)\*\*(.*)$")
TERM_MARK = re.compile(r"\s[—–-]\s|[—–]|:")
TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$")


def readme_glossary(text: str) -> list[str] | None:
    """The lines of a README's Glossary section, the old home, or None when it holds no term:
    a section left with only a link to docs/glossary.md is the README pointing into docs."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.strip() == README_GLOSSARY), None)
    if start is None:
        return None
    end = next((j for j in range(start + 1, len(lines)) if re.match(r"#{1,2}\s", lines[j])), len(lines))
    section = lines[start + 1:end]
    if not (any(re.match(r"#{3,6}\s", l) for l in section) or bold_terms(section) or table_terms(section)):
        return None
    return section


def term_text(text: str) -> str:
    """A term as a heading or a first cell writes it: a link's text, without code marks or
    emphasis, so `| [mote](#mote) |` and `## **mote**` both name mote."""
    out, at = [], 0
    for start, end, a, b, _ in link_spans(text, blank_ends=False):
        out += [text[at:start], text[a:b]]
        at = end
    return plain("".join(out) + text[at:])


def bold_terms(lines: list[str]) -> list[tuple[int, str]]:
    """(index, term) for each paragraph in LINES that opens with a bold term, not a heading. A
    paragraph right under a term heading is that term's text, already named; a title is no term."""
    out = []
    for i, line in enumerate(lines):
        starts = i == 0 or not lines[i - 1].strip()
        above = next((l for l in reversed(lines[:i]) if l.strip()), "")
        m = BOLD_TERM.match(line.strip()) if starts and not re.match(r"#{2,6}\s", above) else None
        if m and (m.group(2) or TERM_MARK.search(m.group(3))):
            out.append((i, m.group(1).strip()))
    return out


def table_terms(lines: list[str]) -> list[tuple[int, str]]:
    """(index, term) for each body row of the tables in LINES: its first cell, read as a
    heading's text is. A table is a run of `|` lines whose second is the separator; its first
    is the header."""
    out, run = [], []
    for i, line in enumerate([*lines, ""]):
        if line.lstrip().startswith("|"):
            run.append(i)
            continue
        if len(run) > 2 and TABLE_RULE.match(lines[run[1]]):
            out += [(j, t) for j in run[2:] if (t := term_text(table_cells(lines[j])[0]))]
        run = []
    return out


def glossary_entries(text: str) -> list[dict]:
    """Each heading of a glossary file, in order, fenced code skipped: its `level`, `name` (the
    term), 1-based `line`, the indices `start` and `end` of its own lines (to the next heading
    of any level), its `fields` ({key: value} of its field lines; a key written twice keeps
    the first), the `product` and `feature` it sits under ("" for none), whether it is the
    `title` (a first H1 named `Glossary`) and whether it sits `under_title`."""
    lines = text.splitlines()
    out: list[dict] = []
    product = feature = ""
    seen_h1 = under_title = False
    for i, (line, prose) in enumerate(zip(lines, unfenced(lines))):
        m = re.match(r"^ {0,3}(#{1,6})[ \t]+(.*?)[ \t#]*$", line) if prose else None
        if not m:
            continue
        level, name = len(m.group(1)), term_text(m.group(2))
        if out:
            out[-1]["end"] = i
        title = level == 1 and not seen_h1 and name == GLOSSARY_TITLE
        if level == 1:
            product, feature = name, ""
            seen_h1, under_title = True, title
        elif level == 2:
            feature = name
        out.append({"level": level, "name": name, "line": i + 1, "start": i, "end": len(lines),
                    "product": product if level > 1 else "", "feature": feature if level > 2 else "",
                    "title": title, "under_title": under_title and level > 1, "fields": {}})
    prose_at = unfenced(lines)
    for e in out:
        for j in range(e["start"] + 1, e["end"]):
            if prose_at[j] and (f := GLOSSARY_FIELD.match(lines[j].strip())):
                e["fields"].setdefault(f.group(1), f.group(2))
    return out


def in_form(entries: list[dict]) -> bool:
    """Whether a glossary is in the one form, as far as its products are read: its first H1
    after any title is `Basic terms`, so one still lacking the title keeps its products. Until
    it is, any heading carrying `Repo:` reads as a product, so an older glossary keeps its
    products after update's rewrite."""
    return next((e["name"] for e in entries if e["level"] == 1 and not e["title"]), "") == BASIC_TERMS


def glossary_products(text: str) -> dict[str, dict[str, str]]:
    """{product: its fields} for each product of a glossary: an H1 other than `Basic terms`,
    or out of the form any heading carrying `Repo:`. The title is never one."""
    entries = glossary_entries(text)
    form = in_form(entries)
    return {e["name"]: e["fields"] for e in entries if not e["title"]
            and (e["level"] == 1 and e["name"] != BASIC_TERMS if form else "Repo" in e["fields"])}


def glossary_terms(text: str) -> list[str]:
    """The terms of a glossary file, in order: its H1, H2 and H3 headings, a product, a feature
    and a term each one. The title and `Basic terms`, which heads the shared terms, are none."""
    return [e["name"] for e in glossary_entries(text)
            if e["level"] <= 3 and not e["title"] and e["name"] != BASIC_TERMS]


def cmd_glossary_term(root: Path, args) -> int:
    """`jig glossary "<term>"`: the term asked of jig, not read from the file; `jig glossary add`
    writes one where it sorts (glossary_add), unstaged, for the commit the hook checks."""
    words = args.words
    path = root / GLOSSARY
    text = read_raw(path) if path.is_file() else ""
    if words[0] == "add" and len(words) == 2:
        name = words[1]
        if not args.text:
            die('usage: jig glossary add "<term>" --text "<definition>" [--under <product>[/<feature>]] '
                '[--binds a,b], or --repo <repo|none> --kind <software|hardware> for a product', 2)
        if args.repo is not None:
            if not args.kind or args.under or args.binds:
                die("a product takes --repo and --kind, and no --under or --binds", 2)
            new = glossary_add(text or glossary_seed(), name, args.text, repo=args.repo, kind=args.kind)
        else:
            if args.kind:
                die("--kind is a product's: give --repo too", 2)
            binds = [b.strip() for b in (args.binds or "").split(",") if b.strip()]
            new = glossary_add(text or glossary_seed(), name, args.text, args.under or "", binds)
        path.parent.mkdir(parents=True, exist_ok=True)
        write_raw(path, new)
        print(f"wrote {name} in {GLOSSARY}" + (f", under {args.under}" if args.under else ""))
        return 0
    if len(words) != 1 or any(getattr(args, a) for a in ("under", "text", "binds", "repo", "kind")):
        die('usage: jig glossary "<term>", or jig glossary add "<term>" …', 2)
    want = label_fold(words[0])
    entries = glossary_entries(text)
    e = next((x for x in entries if x["level"] <= 3 and not x["title"] and label_fold(x["name"]) == want),
             None)
    if e is None:
        die(f"{GLOSSARY} has no term {words[0]}", 1)
    lines = text.splitlines()
    body = [l for l, keep in zip(lines[e["start"] + 1:e["end"]], unfenced(lines)[e["start"] + 1:e["end"]])
            if not (keep and GLOSSARY_FIELD.match(l.strip()))]
    definition = re.sub(r"<!--.*?-->", "", "\n".join(body), flags=re.S).strip()
    me = own_name(main_root())
    owners = term_owners(text)
    product = e["name"] if e["level"] == 1 else e["product"]
    control = (owners.get(product) or me) if product in owners else me
    print(" > ".join(x for x in (e["product"], e["feature"], e["name"]) if x))
    if definition:
        print(definition)
    for f in (("Repo", "Kind") if e["level"] == 1 else ("Binds",)):
        if f in e["fields"]:
            print(f"{f}: {e['fields'][f]}")
    print(f"controlled by: {control}")
    return 0


def sort_glossary(root: Path) -> None:
    """The merge's re-sort of the glossary (glossary_sorted), staged in the merge commit: two
    jobs each appending a term merge as text, and the order is restored here, where no two
    branches write it at once. One already in order is left untouched."""
    path = root / GLOSSARY
    # A glossary out of the form isn't sorted: its order is the owner's until its rebuild.
    if path.is_file() and in_form(glossary_entries(was := read_raw(path))) and (now := glossary_sorted(was)) != was:
        write_raw(path, now)
        git("add", "--", GLOSSARY, check=True, cwd=str(root))
        print(f"sorted {GLOSSARY}")


def glossary_tree(text: str) -> tuple[list[str], dict]:
    """TEXT's lines (ends kept) and its entries as a tree: the root's children are the H1s (and
    any H2 or H3 above the first one), an H1's are its own H3s and its H2s, an H2's its H3s.
    Each node holds its `lines`, from its heading to the next heading of the three levels; a
    deeper heading is text of the entry above it."""
    lines = text.splitlines(keepends=True)
    heads = [e for e in glossary_entries(text) if e["level"] <= 3]
    root: dict = {"level": 0, "name": "", "kids": [], "start": 0}
    if not heads:
        return lines, root
    root["pre"] = lines[:heads[0]["start"]]
    stack = [root]
    for e, nxt in zip(heads, heads[1:] + [None]):
        node = {"level": e["level"], "name": e["name"], "title": e["title"], "start": e["start"], "kids": [],
                "lines": lines[e["start"]:nxt["start"] if nxt else len(lines)]}
        while stack[-1]["level"] >= node["level"]:
            stack.pop()
        stack[-1]["kids"].append(node)
        stack.append(node)
    return lines, root


def sibling_key(node: dict, parent: dict) -> tuple:
    """Where NODE sorts among PARENT's children: under the root the title first, then `Basic
    terms`, then the products; under an entry its own terms (H3) first, then its features (H2);
    each set in alphabetical order, case folded. A heading above the first H1 keeps its place."""
    if parent["level"] == 0:
        if node["level"] != 1:
            return (-1, "", node["start"])
        rank = 0 if node["title"] else 1 if node["name"] == BASIC_TERMS else 2
        return (rank, node["name"].casefold(), 0)
    return (0 if node["level"] == 3 else 1, node["name"].casefold(), 0)


def glossary_sorted(text: str) -> str:
    """TEXT, a glossary, in its order (sibling_key): whole entries move, each within its parent,
    and no word changes. One already in order comes back byte for byte. Moved, each entry's
    trailing blank lines become one, so no two run together."""
    lines, root = glossary_tree(text)
    if not root["kids"]:
        return text
    def walk(node: dict, out: list[dict]) -> None:
        for kid in sorted(node["kids"], key=lambda k: sibling_key(k, node)):
            out.append(kid)
            walk(kid, out)
    def flat(node: dict, out: list[dict]) -> None:
        for kid in node["kids"]:
            out.append(kid)
            flat(kid, out)
    was, now = [], []
    flat(root, was)
    walk(root, now)
    if [n["start"] for n in was] == [n["start"] for n in now]:
        return text
    pre = "".join(root["pre"])
    blocks = ["".join(n["lines"]).rstrip("\n") + "\n" for n in now]
    return (pre.rstrip("\n") + "\n\n" if pre.strip() else "") + "\n".join(blocks)


def glossary_add(text: str, name: str, definition: str, under: str = "", binds: list[str] | None = None,
                 repo: str | None = None, kind: str | None = None) -> str:
    """TEXT with NAME written in its sorted place: a product H1, with its `Repo:` (REPO) and
    `Kind:` lines, when REPO is given; else a term H3 under UNDER, `<product>` or
    `<product>/<feature>` (`Basic terms` when empty), with its `Binds:` line for BINDS. Dies on
    a name the glossary already has, as a term folds, or a parent it lacks."""
    if any(label_fold(t) == label_fold(name) for t in glossary_terms(text) + [BASIC_TERMS]):
        die(f"{GLOSSARY} already has {name}: a term is written once", 2)
    lines, root = glossary_tree(text)
    if repo is not None:
        fields = f"Repo: {repo}\n" + (f"Kind: {kind}\n" if kind else "")
        block, level, parent = f"# {name}\n\n{fields}\n{definition}\n", 1, root
    else:
        path = [p.strip() for p in (under or BASIC_TERMS).split("/")]
        # Nothing is written into the title.
        parent = next((k for k in root["kids"] if k["level"] == 1 and not k["title"]
                       and k["name"].casefold() == path[0].casefold()), None)
        if parent is not None and len(path) > 1:
            parent = next((k for k in parent["kids"] if k["level"] == 2 and k["name"].casefold() == path[1].casefold()), None)
        if parent is None or len(path) > 2:
            die(f"{GLOSSARY} has no {under or BASIC_TERMS} to put {name} under: "
                f"--under <product> or <product>/<feature>, a heading it has", 2)
        block = f"### {name}\n\n" + (f"Binds: {', '.join(binds)}\n\n" if binds else "") + f"{definition}\n"
        level = 3
    new = {"level": level, "name": name, "title": False, "start": -1, "kids": []}
    key = sibling_key(new, parent)
    after = [k for k in parent["kids"] if sibling_key(k, parent) < key]
    def end_of(node: dict) -> int:
        return end_of(node["kids"][-1]) if node["kids"] else node["start"] + len(node["lines"])
    at = end_of(after[-1]) if after else (parent["start"] + len(parent["lines"]) if parent is not root
                                          else len(root.get("pre", [])))
    if parent is root and not after and not root["kids"]:
        at = len(lines)
    head = "".join(lines[:at])
    tail = "".join(lines[at:])
    head = head.rstrip("\n") + "\n\n" if head.strip() else ""
    return head + block + ("\n" + tail.lstrip("\n") if tail.strip() else "")


def glossary_problems(text: str, meta: bool) -> list[tuple[str, str]]:
    """(key, problem) for each way TEXT, a glossary, is out of the one form. The key names the
    problem apart from its line, so a commit is refused only for one it adds. META: the glossary
    is a metarepo's, where a term may carry `Binds:`."""
    entries = glossary_entries(text)
    out: list[tuple[str, str]] = []
    h1s = [e for e in entries if e["level"] == 1]
    if not h1s or not h1s[0]["title"]:
        out.append(("title", f"the first # heading is {h1s[0]['name'] if h1s else 'missing'}, not "
                             f"`# {GLOSSARY_TITLE}`: the title comes first, then `# {BASIC_TERMS}` and "
                             "each product"))
    form = in_form(entries)
    if not form:
        found = next((e["name"] for e in h1s if not e["title"]), "missing")
        out.append(("shared", f"the # heading after the title is {found}, not `# {BASIC_TERMS}`: shared terms "
                              "come first, then each product"))
    lines = text.splitlines()
    prose = unfenced(lines)
    # Out of the form a product is a heading carrying `Repo:` or the `Owner:` it replaced.
    products = []
    for e in entries:
        where = f"line {e['line']}: {'#' * e['level']} {e['name']}"
        if e["level"] > 3:
            out.append((f"deep {e['name']}", f"{where} is deeper than ###: a product is #, a feature ##, "
                                             "a term ###"))
        if e["title"]:
            if e["fields"]:
                out.append(("title fields", f"{where} carries " + ", ".join(f"`{f}:`" for f in sorted(e["fields"]))
                            + ": the title carries no field line"))
            continue
        # Out of the form, headings under a title are the older glossary's terms.
        if form and e["under_title"]:
            out.append((f"titled {e['name']}", f"{where} is under `# {GLOSSARY_TITLE}`, which holds no term: "
                                               f"a shared term is a ### under `# {BASIC_TERMS}`"))
        if e["level"] == 2 and e["product"] == BASIC_TERMS:
            out.append((f"basic {e['name']}", f"{where} is a feature under `# {BASIC_TERMS}`, which holds "
                                              "only ### terms"))
        product = (e["level"] == 1 and e["name"] != BASIC_TERMS if form
                   else bool({"Repo", "Owner"} & set(e["fields"])))
        if product:
            products.append(e)
        allowed = {"Repo", "Kind"} if product else {"Binds"} if e["level"] == 3 and meta else set()
        for f in sorted(set(e["fields"]) - allowed):
            fix = " (`Owner:` became `Repo:`, the repo that builds the product, or none)" if f == "Owner" else ""
            out.append((f"field {e['name']} {f}", f"{where} carries `{f}:`, which a "
                        + ("product" if product else "feature" if e["level"] == 2 else
                           "term outside a metarepo's glossary" if e["level"] == 3 else "heading here")
                        + f" may not{fix}"))
        if product:
            for f in ("Repo", "Kind"):
                if f not in e["fields"]:
                    out.append((f"lacks {e['name']} {f}", f"{where} is a product with no `{f}:` line"))
            if "Kind" in e["fields"] and e["fields"]["Kind"] not in PRODUCT_KINDS:
                out.append((f"kind {e['name']}", f"{where} has `Kind: {e['fields']['Kind']}`: a kind is "
                                                 f"{' or '.join(PRODUCT_KINDS)}"))
    if any(l.lstrip().startswith("|") and TABLE_RULE.match(n) for l, n, p in zip(lines, lines[1:], prose) if p):
        out.append(("table", "a table is no glossary form: each term is a heading, a product #, a feature ##, a term ###"))
    seen: dict[str, dict] = {}
    for e in entries:
        if e["level"] <= 3 and not e["title"]:
            k = label_fold(e["name"])
            if k in seen:
                out.append((f"twice {k}", f"line {e['line']}: {e['name']} and line {seen[k]['line']}: "
                                          f"{seen[k]['name']} are one term, as a label or pointer reads it"))
            else:
                seen[k] = e
    heads = {label_fold(e["name"]) for e in entries
             if e["level"] in (1, 2) and not e["title"] and e["name"] != BASIC_TERMS}
    for e in entries:
        for b in [x.strip().strip("`") for x in e["fields"].get("Binds", "").split(",") if x.strip()]:
            if label_fold(b) not in heads:
                out.append((f"binds {e['name']} {b}", f"line {e['line']}: {e['name']} binds {b}, which is "
                                                      "no product or feature heading of the glossary"))
    software: dict[str, list[str]] = {}
    for e in products:
        repo = e["fields"].get("Repo", "").strip().strip("`")
        if e["fields"].get("Kind") == "software" and repo.casefold() not in ("", "none"):
            software.setdefault(repo.casefold(), []).append(e["name"])
    out += [(f"software {r}", f"products {', '.join(ps)} name one repo, {r}, each `Kind: software`: a "
                              "repo builds one software product; the other is hardware, or another repo's")
            for r, ps in software.items() if len(ps) > 1]
    return out


def glossary_unheaded(text: str) -> list[str]:
    """Terms in a glossary file that are bold words in a paragraph, not headings or rows."""
    return [t for _, t in bold_terms(text.splitlines())]


# `(labels teleport, wallet-compatibility)` on an idea: the features it is about, each a glossary
# term. Never a ref: a label orders nothing. Read only by split_labels and checked only by
# label_problems.
LABELS = re.compile(r"\s*\(labels(?:\s+([^()]*))?\)\s*$")


def split_labels(what: str) -> tuple[str, list[str] | None]:
    """WHAT without the `(labels …)` that ends it, and the labels it names: None when it ends in
    none, [] when the parentheses hold nothing."""
    m = LABELS.search(what)
    if not m:
        return what, None
    return what[:m.start()].rstrip(), refs_of(m.group(1))


def label_fold(name: str) -> str:
    """A label or a term as it is compared: case folded, each run of spaces, `-` and `_` one
    `-`, so `wallet-compatibility` names the heading `Wallet compatibility`."""
    return re.sub(r"[\s_-]+", "-", name.casefold()).strip("-")


def label_problems(labels: list[str] | None, glossary_text: str | None, where: str,
                   glossary: str = GLOSSARY) -> list[str]:
    """Each way LABELS, written at WHERE, fails the glossary
    GLOSSARY_TEXT (None when there is none): a label naming no term, after label_fold, or a
    `(labels)` naming nothing. GLOSSARY is the file as a refusal names it."""
    if labels is None:
        return []
    if not labels:
        return [f"{where} has (labels) naming nothing"]
    if glossary_text is None:
        return [f"{where} labels {', '.join(labels)}, but there is no {glossary}: a label is a term "
                "of it, so it goes in first"]
    terms = {label_fold(t) for t in glossary_terms(glossary_text)}
    return [f"{where} labels {l}, which {glossary} has no term for: a label is a term of it, any "
            "case and spacing" for l in labels if label_fold(l) not in terms]


def term_owners(glossary: str, holder: set[str] | None = None) -> dict[str, str]:
    """{product: the repo its `Repo:` names} for each product of GLOSSARY (glossary_products),
    or "" where the repo whose glossary it is controls it: `Repo: none`, no `Repo:` yet, or a
    name of HOLDER, that repo's names (this repo's by default). Backticks and a closing period
    are read past, as a hand writes them."""
    names = this_repo_names(main_root()) if holder is None else holder
    out = {}
    for product, fields in glossary_products(glossary).items():
        repo = fields.get("Repo", "").strip().strip("`").rstrip(".").strip("`").strip()
        out[product] = "" if repo.casefold() in ("", "none") or name_in(repo, names) else repo
    return out
