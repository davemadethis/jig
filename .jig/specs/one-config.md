# one-config: a repo's kind and family settings live in config.json

Source: The owner (owner), 2026-12-01, in jig's hubnode session, ruling on board-name's another repo additions: "config should just hold a type for every repo: regular, meta, or para. no meta.json or para.json (if that exists) is necessary. Dont just drop name, lets question everything thats in meta or para's .json files and see how it moves to config instead." Then, field by field: "name, keep in config", "decision_prefix … its dropped", "pararepos, keep, call it paras, rather than requiring it be added only in kind, I'd sooner set it to `none` for regular repos", "entry_files, drop, changelog suffices", "producs, drop, already lives in glossary", "tag_pattern, drop, no longer varies among any jig repo", "meta, same as paras: keep and set to `none` in metas and regular", "pin, keep and move into config", "contract_paths, keep and move, set to none in regular (and meta?)", "defer_until, drop it, that's roadmap information that can be staged to a spec to get it out of here". And: "let's update `regular` to `ortho` so we have `meta` `para` and `ortho` aka metarepo, pararepo, and orthorepo." And: "I agree this is it's own spec. Dont bother staging it, just write the spec."
Kept separate from .jig/specs/windows-native.md: windows-native is building on the owner's PC as its own job (owner, 2026-12-01: "It's already started windows-native"); this one builds here (owner, 2026-12-01: "Excellent, start the work.").

## Intent
A repo's `.jig/process/config.json` says what kind of repo it is (`ortho`, `meta` or `para`) and holds every family setting. `meta.json` and `para.json` no longer exist.

## Done when
- [ ] Every repo's `config.json` has `kind` (`ortho`, `meta` or `para`) and the family keys, each one present in every kind, `null` where it doesn't apply:

  | key | `ortho` | `meta` | `para` |
  |---|---|---|---|
  | `name` | its name | its name | its name |
  | `paras` | `null` | the pararepos it leads | `null` |
  | `meta` | `null` | `null` | the metarepo it follows |
  | `pin` | `null` | `null` | the metarepo release it builds on |
  | `contract_paths` | `null` | `null` | its contract paths |

  The commit hook refuses a config whose `kind` is missing or unknown, or whose key is set in a kind the table gives `null` (smoke).
- [ ] Every reader of `meta.json` or `para.json` reads `config.json`: `KIND_RULES`, `load_genres`, `repo_identity`, the P and M gates, `jig sync`, the pin bump, `jig release`'s pararepo report, `jig move-in`, `jig repos`. Nothing in `jig.py` names `META` or `PARA` as a file (smoke).
- [ ] `genres` lives in `.jig/process/systems.json`, beside `deep_subsystems`: the genre folders a metarepo's pages sit in. jig reads it only when `kind` is `meta`; absent, any folder under `docs/` is one. `jig init --meta --genres` writes it there, and the hook refuses it in another kind's map (smoke).
- [ ] `entry_files` is gone as a setting. The files a pararepo cites, and that M3 asks a change line for, are jig's fixed set: the records, the ideas, and every page under `docs/` (the glossary included). `README.md` is never one (smoke).
- [ ] `tag_pattern` is gone as a setting. A release tag is `vX.Y.Z` (or `vX.Y`) in every repo, a constant in `jig.py`.
- [ ] `defer_until` is gone, with the reports that read it (`jig sync`, the pin bump, `jig release`).
- [ ] `jig init` writes `kind: ortho` and the `null` keys. `jig init --meta` and `jig init --para <metarepo>` write `kind` and their keys into `config.json`, and the pararepo's `AGENTS.md` header is generated from `config.json` (P1) (smoke).
- [ ] `jig update --apply` converts a repo: it moves `meta.json`'s `name` and `pararepos` (as `paras`), and `para.json`'s `meta`, `pin` and `contract_paths`, into `config.json`, and `meta.json`'s `genres` into `systems.json`; writes `kind` (`ortho` when neither file exists) and the `null` keys; and removes both files. The plan lists under Removed each dropped key with its value (`entry_files`, `tag_pattern`, `decision_prefix`, `defer_until`) and each removed file. A `defer_until` that isn't `null` is printed with the date, to stage as a roadmap item if it still holds. Where M4 makes a metarepo's change a job's, the plan says so, as it does today (smoke: an ortho repo, a metarepo, a pararepo).
- [ ] The registry (`~/.config/jig/repos.json`) keeps no kind: `jig repos` reads each repo's kind from its `config.json`, and `jig repos add` takes no kind (smoke).
- [ ] The rules (`rules-metarepo.md`, `rules-pararepo.md` and the others that name the files), the skills and `docs/metarepos.md` describe `kind` and the keys in `config.json`, and name neither file. They hold no text about the old files or the conversion.
- [ ] `marketing/FEATURES.md`: a row for repo kinds in config, with its why, and the rows for `entry_files`, `tag_pattern` and `defer_until` marked retired, with why.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and the touched smoke sections pass while building. The complete suite runs once on trunk before the release.

## Out of scope
- The machine files in `~/.config/jig/` (`repos.json`, `queue.json`, `feedback/`) keep their names and places (owner, 2026-12-01: "These conventions are fine to me").
- `.jig/process/meta-cache/` stays: it's the pinned release's files, not a setting.
- Other repos' conversion: each runs `jig update` after the release that carries this.

## Touches
- `plugin/templates/jig/jig.py`
- `plugin/templates/jig/process/rules/*.md`
- `plugin/skills/{init,redocument,update,repos,drafter,stage,hubnode,release}/SKILL.md`
- `docs/metarepos.md`, `docs/**` where a page names the files
- `tests/smoke.sh`, `tests/redocument-fixture.sh`
- `marketing/FEATURES.md`

## Alternatives considered
- Keep `meta.json` and `para.json` beside the config: rejected by the owner: "no meta.json or para.json … is necessary". [seen]
- Write a family key only in the kind that uses it: rejected by the owner: "rather than requiring it be added only in kind, I'd sooner set it to `none`". [seen]
- Keep `products` as a key: there is none to keep. `products` is the roadmap's list, never `meta.json`'s; the glossary's `Owner:` lines name each product's repo. [seen]

## Decisions
- Interpreted: the owner's `none` is JSON `null`.
- Interpreted: `contract_paths` is `null` in a metarepo too. A contract path is a pararepo file whose change needs a metarepo proposal; a metarepo's own changes answer to M3 and M4 instead.
- Interpreted: "changelog suffices" means the fixed set replaces `entry_files`, and M3 still asks a change line for each change to it. A metarepo that listed fewer files (another repo lists `decisions.md` and the glossary) now has its pages in the set too.
- Interpreted: the registry stops storing a kind, since the repo's config now says it. One fact, one home.
- `genres` moves to `systems.json`, not `config.json`. The owner, 2026-12-01: "`genres` refers to genre folders, which are not allowed in normal jig docs but are allowed in meta docs", and, asked where it belongs: "I wonder if it's more appropriate in a docmap or some other place. If not, config.json is fine." Only the repo's own docs-tree code reads it (`load_genres`, survey, redocument, update's findings); no other repo does. `systems.json` already holds the docs tree's shape and its owner-approved exception, `deep_subsystems`, and a genre is the same kind of fact. another repo sets it.
- The owner, 2026-12-01: "Branch may change pin". R5 keeps the config trunk's with one narrow exception: in a pararepo, a branch may change `pin`, and the `AGENTS.md` header generated from it (P1), and no other key. A pin-bump request keeps its flow (a job rewrites the uses, sets `pin`, runs `jig init --para`, commits), and a branch's checks read the branch's pin. `contract_paths` stays trunk-only, read from trunk. Rejected: the hubnode sets the pin on trunk when the job merges, since the job's checks would then read its rewritten citations against the old release.
- Builds after standard-decision-prefix (which drops `decision_prefix`) and bug-board-name-follows-registry (which writes `meta.json`'s `name` on a rename) merge: all three change the same readers.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
