"""The page-map notation the smoke fixtures write their systems in: `{"<page>": [globs]}`, each
page a system (or a subsystem, by its folder) with its globs as its code. jig keeps systems
only; this turns the notation into them. Run inside jig's own namespace (tests/smoke.sh,
`board`), so it uses jig's names for a system."""


def system_name(page: str) -> list[str]:
    """The system path a page names, by where it sits under docs/: `docs/<s>.md` and
    `docs/<s>/<s>.md` are system s, `docs/<s>/<sub>.md` its subsystem sub. Any other page is a
    system named for its path, since no folder says what it belongs to."""
    parts = [p for p in re.sub(r"\.md$", "", page).split("/") if p]
    if parts[:1] == ["docs"] and len(parts) > 1:
        parts = parts[1:]
        if len(parts) > 1 and parts[-1] == parts[-2]:
            parts = parts[:-1]
        return parts
    return ["-".join(parts) or page]


def docmap_to_systems(dm: dict) -> dict:
    """systems.json from a docmap: each page a system (or a subsystem, by its folder), its globs
    as its code, and its tests an empty list for the owner to fill."""
    out = {k: dm[k] for k in ("not_docs", "deep_subsystems", "boards") if k in dm}
    systems: dict = {}
    pages = dm.get("docmap") if isinstance(dm.get("docmap"), dict) else {}
    # Shallow pages first, so a subsystem lands under the system its folder names.
    for page in sorted(pages, key=lambda p: (len(system_name(p)), p)):
        path, level = system_name(page), systems
        # A page nests under the systems its folders name only where each is a page the map
        # has: a folder no page names is no system, so the page is a system of its own there.
        for part in path[:-1]:
            if part not in level:
                path, level = ["-".join(path)], systems
                break
            level = level[part].setdefault("subsystems", {})
        entry = level.setdefault(path[-1], {"page": "", "code": [], "tests": []})
        if entry["page"] and entry["page"] != page:
            # A second page by the same name keeps its own system, named for its whole path.
            entry = level.setdefault("-".join(re.sub(r"\.md$", "", page).split("/")),
                                     {"page": "", "code": [], "tests": []})
        entry["page"] = page
        entry["code"] = [g for g in pages[page] if isinstance(g, str)] if isinstance(pages[page], list) else []
    out["systems"] = systems
    out.setdefault("not_docs", [])
    return out
