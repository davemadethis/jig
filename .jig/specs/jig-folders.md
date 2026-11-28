# jig-folders: `.jig/` sorted into product, project and process

Source: The owner (owner), 2026-11-26/27, in jig's hubnode session, sorting `.jig/`'s files by the product/project test: "decisions & ideas are product, roadmap & jobs are project", "I'd call it process not product" (docmap), "I think handoffs and ledgers are more process and staging and inbox are more project. Project involves cross-communication (inbox, staging) then it moves into execution which is more process (handoff, ledger)", "specs could be either, but I'd leave it in project". Then, on the hubnode advising against the move: "what you get for being decisive is clear intention and a system that is easier for a human to comprehend. since I use this, having it organized and named in ways that make sense to me make me a better user of the tool … we can leave jig.py in the root of .jig".

Kept separate from .jig/specs/roles-help-holds.md: it waits; the owner, 2026-11-27: "No they can migrate now. This can wait."

## Intent
A person opening `.jig/` sees what each file is for from where it sits: `product/` (what the
product is and why), `project/` (what gets built, when, and the talk that decides it) and
`process/` (how the work is carried out and recorded), with `jig.py` alone at the root.

## Done when
- [ ] `jig init` writes, and every jig command reads and writes, this layout:
  - `.jig/jig.py`, at the root;
  - `.jig/product/`: `decisions.md`, `ideas.md`;
  - `.jig/project/`: `roadmap.json`, `jobs.json`, `specs/`, `staging/`, `inbox/`, and
    `redocument.md` while a redocument run is under way;
  - `.jig/process/`: `config.json`, `docmap.json`, `rules/`, `templates/`, `scripts/`,
    `handoffs/`, `ledgers/`, `process.md`, and in a metarepo or pararepo `meta.json`,
    `para.json` and `meta-cache/`.
  Smoke: a fresh `jig init` repo's `.jig/` lists exactly `jig.py`, `product`, `project`,
  `process` at its root.
- [ ] `jig update --apply` moves a 0.17 repo's files there with `git mv`, every file's content
  unchanged but for jig's own path citations, and rewrites what jig wrote that names an old
  path: AGENTS.md's lines, the staging and inbox `.gitignore`s, the log's header, `derive.sh`'s
  comment. It lists the repo's own files that name an old path, as 0.17's moves did (smoke).
- [ ] A repo coming from before 0.17 reaches this layout through the same `/jig:update`, with no
  extra step for the owner (smoke: from 0.16's layout).
- [ ] The hooks, the gate, merge, release and sync read the new paths, and during an update
  trunk's older checker never refuses the move's commit, gated as 0.17.1's title step is
  (smoke: the move committed over a 0.17.1 trunk).
- [ ] Every path in `plugin/` (jig.py's constants and messages, the rulesets, templates, skills
  and hooks), `docs/` and `README.md` names the new layout; `grep` finds no old `.jig/` path
  outside the update's own move table and tests of it.
- [ ] `rules-docs.md` (Homes) and `docs/records.md` say what each folder is for, with the
  product/project/process test in one sentence each.
- [ ] The staged `jig-0.17.0-upgrade` specs, unchanged, still read right after the move, or the
  owner rules how they change (they cite `.jig/specs/`, `.jig/rules/`, `.jig/roadmap.json`).
- [ ] `.jig/decisions.md` Unreleased has a Changed line and a Breaking line (a tool reading
  `.jig/<file>` reads `.jig/<group>/<file>`).
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass;
  the complete suite runs once, at the gate.

## Out of scope
- Moving `jig.py` out of `.jig/`'s root: the owner kept it there, and 243 citations of
  `.jig/jig.py` across jig and every adopting repo stay true.
- Moving `.github/workflows/jig-check.yml`: GitHub reads workflows only from there.
- Renaming or reshaping any file inside the groups.

## Touches
- `plugin/templates/jig/jig.py` (the path constants, `LAYOUT`/`STEPS` for the move, init,
  every message naming a path)
- `plugin/templates/jig/rules/*.md`, `plugin/templates/jig/templates/*`,
  `plugin/templates/jig/scripts/*`, `plugin/templates/AGENTS.md`
- `plugin/skills/*/SKILL.md`, `plugin/hooks/**`, `plugin/scripts/**`
- `docs/*.md`, `README.md`
- `tests/smoke.sh`, `tests/fixtures/**`
- `.jig/decisions.md`

## Alternatives considered
- Leave the layout and describe the three groups in the docs only: rejected by the owner, "what
  you get for being decisive is clear intention and a system that is easier for a human to
  comprehend". [seen: the owner's words above]
- `jig.py` into `process/`: rejected by the owner, "we can leave jig.py in the root of .jig".
  [seen: the owner's words above]
- `specs/` under `process/`: rejected by the owner, "specs could be either, but I'd leave it in
  project". [seen: the owner's words above]

## Decisions
- The owner's grouping: product is what the product is and why (`decisions.md`, `ideas.md`);
  project is deciding and coordinating what gets built and when, cross-communication included
  (`roadmap.json`, `jobs.json`, `specs/`, `staging/`, `inbox/`); process is how the work is
  carried out and the records the workflow writes (`config.json`, `docmap.json`, `rules/`,
  `templates/`, `scripts/`, `handoffs/`, `ledgers/`).
- Interpreted: the files the owner didn't name go by the same test. `process.md` (how the repo
  is worked), `meta.json`, `para.json` and `meta-cache/` (the family's settings and its cached
  pointers) to `process/`; `redocument.md` (a run's remap, in flight) to `project/`.

- The owner, 2026-11-28, on the staged `jig-0.17.0-upgrade` specs (done-when 7): "re-stage them with 0.18's paths once jig-folders merges". So after this job merges, the hubnode rewrites each staged copy's 0.17 paths to their folders and its plugin version to 0.18.0, leaving the rest byte for byte, on the owner's mark for writing into those repos.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
