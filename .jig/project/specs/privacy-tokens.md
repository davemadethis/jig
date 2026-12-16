# privacy-tokens: the owner's details are never committed, and another repo is always its token

Source: the owner, 2026-12-15, in jig's hubnode session: "#1 My personal information, protected. I really care about is my own identifying information like my folders, name, email, etc not getting out." And: "#2 Repo information kept, but anonymized. What if we just hashed repo names and paths (source-provenance paths - excluding the staged file's name)? Then we can match them locally but no one ever knows what they are outside. Doesn't matter public or private, any repo can mention others and the best an outsider can do is see which hashes appear where. The hashes can be stored in my jig config. That way we don't have to worry about who mentions what where, only how its mentioned." On `private-words.txt`: "I dont need to add private words I need rules that dont change on this". On the proposal: "Yes, draft both".
Source: a repo on jig / 2026-12-08 (staged as feedback-2026-12-08-privacy-rewrite-misses-job-branches.md)
Source: a repo on jig / 2026-12-09 (staged as feedback-2026-12-09-source-line-hides-provenance.md)
Source: the owner, chat with Claude, 2026-12-09 (staged as scrub-public-history-provenance-note.md)
Scope: 1.0.0/privacy

## Intent
Two rules, checked when a commit is made in a repo with a remote anyone can read: the owner's own details (names, emails, home folders, machine usernames, session ids) never enter a commit, and a registered repo outside this repo's family is written only as its token, a keyed hash its owner's machines compute and no one else can reverse. The one question is whether two repos share a family name: inside the family, repo names and the family name stay plain; outside it, each is its token. Nothing else decides what text may hold: no pair or `related` exemption, no word list; the tool's own name (`jig`, `.jig/`, its commands) is plain everywhere, as one named constant. jig's own writers write tokens the same way in every repo, so text stays safe if a private repo goes public later.

## Done when
- [ ] `~/.config/jig/identity.json` holds the GitHub name and no-reply address, the names and emails they replace, every machine's home folder (`homes`) and machine username (`users`). `jig privacy identity --apply` adds this machine's home folder and username; another machine's are added with `jig privacy identity --home <path> --apply`, on the owner's yes (smoke).
- [ ] `~/.config/jig/token-key` is written once by `jig privacy identity --apply` when absent (random, 32 bytes), and never into a repo. Copying it to another machine makes every token agree there.
- [ ] A repo's token is `repo-` and the first 8 hex digits of HMAC-SHA256(token-key, its `jig repos` name, casefolded). `jig repos` prints it beside each entry (smoke).
- [ ] Each `jig repos` entry holds at most one family name (`family`, such as `jig`) in `~/.config/jig`'s registry, set with `jig repos family <name> <repo>…`. A repo has one family; how it works there (`meta`/`paras`, `pair`) stays in the repo's config, unchanged. A repo with no family name has only itself. `jig repos` prints each entry's family and warns when a repo's `meta`, `paras` or `pair` names a repo outside its family (smoke `repos`).
- [ ] A token finds its repo anywhere a name does (`repo_matches`: a staged target, an inbox `to`, a metarepo's `paras`, a glossary `Repo:` line, `pair`) (smoke).
- [ ] In a repo with a remote anyone can read, the commit hook refuses a commit whose staged text or message holds the owner's details, or a registered repo outside this repo's family by any of its labels (name, alias, folder, the checkout's own name), its family name, or a path into its folder, and prints what to write: "the owner", `~`, `[id]`, or the token. A path into another repo becomes the token followed by the path inside it, so `repo-3f9a2c1b/docs/x.md` keeps the file name. This repo's own labels and those of its family, and the family name, stay plain (smoke: a commit naming a repo outside the family is refused and the same text with its token passes; a commit naming a repo of its family passes; a commit holding a home folder is refused).
- [ ] jig writes a token wherever it writes a repo outside the family into committed text, and every reader resolves a name or a token through the one token-aware match. An item id is written as its repo wrote it, everywhere: until ids lose their repo name, the commit check treats an id's prefix like any other name (smoke `family`, `movein`, `move`, `pararepo`).
- [ ] The commit check (pre-commit and commit-msg, on the lines a commit adds) runs only in a repo with a remote `remote_is_public` reads as public; a repo with no remote, or only private ones, isn't searched. The pre-push hook runs the same search over what it sends to a public remote, as a backstop (smoke: a commit naming a repo outside the family passes in a repo with no public remote and is refused once it has one; a push to a private remote is not searched).
- [ ] Gone from `jig.py`, the rules and the skills: the pair exemption and the `related` list in the privacy search, the `jig` repo case in `privacy_terms` (the jig repo is a repo like any other, and its family a family name; only the tool's own name stays plain, as `TOOL_NAME`), `.jig/process/private-words.txt` and its reading, `jig repos word`'s marks, and `jig privacy --apply`'s rewrite of unpushed commits. `--allow` stays, the owner's permit for one push. `remote_is_public` decides where the commit check and the push search run, and stays for the pair's own push refusal and the open-issue count.
- [ ] For `history-cleanup`: `jig privacy history`, read-only, lists every find in every branch and tag of the repo it runs in (files in every commit, file names, commit and tag messages, authors and committers), with these terms; with `gh`, the finds in release notes and attached files too. `--replacements` writes the rewrite's replacements file and mailmap to `~/.config/jig/cleanup/<token>/`, never into a repo: each find's text with its token or placeholder (smoke `privacy`, on a test repo).
- [ ] `pairs`' export searches what it writes with these terms and nothing else (smoke `pairs`).
- [ ] A staged file's `source:` and `from:` name another repo by its token, and the real role ("the designer of repo-3f9a2c1b"). `jig staging` and `/jig:rig` print the name beside a token on this machine (smoke `staging`).
- [ ] The production-host check goes: `jig schema hash-host`, `data.production_host` and the schema check's search for that host are removed, and D19 keeps its rule and its read-only connector line; `jig schema check` with a `production_host` in the config says the key is no longer read and can be deleted (smoke `data`; `rules-data.md` D19, `docs/data.md` and `docs/commands.md` say so).
- [ ] `rules-workflow.md` (What a push may hold), `rules-pairs.md`, `rules-staging.md`, the stage, drafter, feedback and hubnode skills, and `docs/commands.md` state the two rules and the family question, and nothing of the pair exemption, the `related` list or the word list.
- [ ] `plugin/skills/hubnode/SKILL.md`, where it reads subnodes' reports, says: "Relay a subnode's report in its facts: what changed, in which file, how many. Leave out generalities like breaks, all, well beyond unless you checked them, and check a claim before you pass it on."
- [ ] The privacy section's own cases use specific made-up names, never a word prose uses: a public remote fixture, a family and a repo outside it. Throwaway repos with no public remote aren't searched, so the other sections' fake names stay; their cleanup is `tests-by-module`'s.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and smoke `privacy pairs staging repos inbox metarepo` pass while building.

## Out of scope
- Cleaning text already committed or pushed: spec `history-cleanup`, which runs `jig privacy history` in each repo once a release carries this.
- What `pairs` does beyond its search (the export, the classification, the public half): unchanged.

## Touches
- `plugin/templates/jig/jig.py`: `privacy_terms`, `hook_privacy` (pre-commit and commit-msg), `privacy_finds`, `cmd_privacy`, `merge_privacy`, `pair_terms`, `related_repos` (its privacy use), `private_hits`, `entry_labels`, `repo_matches`, `cmd_repos`, `load_identity`, the staging and rig display of `source:`
- `plugin/templates/jig/jig.py`: `cmd_schema` (`hash-host`, `check`), the family field in `load_repos`/`cmd_repos`, every writer of another repo's name into committed text
- `plugin/templates/jig/process/rules/rules-workflow.md`, `rules-pairs.md`, `rules-staging.md`, `rules-data.md` (D19)
- `plugin/skills/stage/SKILL.md`, `drafter/SKILL.md`, `feedback/SKILL.md`, `hubnode/SKILL.md`
- `docs/commands.md`, `CHANGELOG.md`
- `tests/smoke.sh` (`privacy`, `pairs`, `staging`, `repos`, `inbox`, `metarepo`, `data`, and every section that registers a repo with `jig repos add`)
- Records: `identity.json` and `token-key` (read and written by `jig privacy identity`, read by every privacy search and `jig repos`), each with a Done when line above
- Process (Homes): the two rules are a ruleset's, `rules-workflow.md`

- Kept separate from bug-foldin-unticked: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-mark-gated-board: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-owner-docs: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-share-owned-path: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from bug-wrapped-invariants: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cards-every-turn: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from check-records: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cross-system-guides: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from cross-variant-staging: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from empty-check: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from handoff-review-flow: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from hubnode-guardrails: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from jig-modules: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from lighter-pinning: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from links: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from meta-para-shape: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from one-header-reader: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from per-repo-mcp: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from promises: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from record-and-handoff: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from release-and-rollout: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from requirement-sources: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from roadmap-waits: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from setup-config-access: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from skills-point-only: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from standards-rulesets: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from survey-page-paths: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from tests-by-module: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from trim: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from update-1-0: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer
- Kept separate from worker-chain: the owner wants this in 0.22.0, ahead of the waiting specs; retire-consolidate, merged for 0.22.0, removes the overlap refusal these lines answer

## Alternatives considered
- A plain hash of the repo name — rejected because anyone who guesses a name can hash it and match it; the key keeps the token unreadable outside the owner's machines — reason is [seen]
- A random token stored per repo in `repos.json` — rejected because every new repo would have to be copied to every machine; one key copied once makes them all agree — reason is [assumed]
- Keep refusing only pushes to public remotes, with the family, pair and `related` exemptions — rejected because the owner asked for rules that don't change with who mentions what where — reason is [seen]
- Rewrite names to tokens at commit — rejected because the hook would edit what the writer staged; refusing with the token printed keeps the writer's text the writer's — reason is [assumed]

## Decisions
- No token-prefixed ids: a forward writes an item's id as it is (the owner, 2026-12-15: "id's should not name a repo. Source already says where they came from and their .jig folder already says where they landed. the id doesn't need a repo name at all, so hashing them there is ALSO pointless."). Item ids lose their repo name in a later spec.
- Interpreted: the tool's own name (`jig`, the `.jig/` folder, its commands) is plain everywhere, as one named constant: it is public and in every repo's paths, and a family rule alone would refuse every commit (the hubnode, 2026-12-15).
- The commit check runs only where a remote is public (the owner, 2026-12-15, on the smoke breaking on fake repo names: "lets just limit it to public commits only then!"). A repo with no remote, or a private one, isn't searched; jig's writers still write tokens everywhere. The one question stays the family name (the owner, 2026-12-15, "All correct" on the hubnode's summary: families light, a family name per `jig repos` entry, same family plain, outside it tokens).
- Families, light version: one `family` name per registry entry; meta/paras and pair stay as the repo's config has them. The thorough version, one head-and-members config shape replacing meta/paras and pair, is staged separately and is not this job.
- The key stays in `~/.config/jig/token-key`, behind `token_key()` (the owner, 2026-12-15: "I'm okay with the key for tokenizing being in jig config, not 1password ... rely on the key in config for now").
- The production host leaves jig: a deployment tool hosts and deploys production and staging and holds their credentials, and jig sets up and checks only the development database. The owner, 2026-12-16: "I want jig to set up the database, and [the deployment tool] to host and deploy it. What achieves that?", then, of a check that a session's database is the development one jig set up, refusing staging and production alike without jig knowing either: "This is the way to do it." That positive check is its own spec (staged as dev-database-only.md); until it lands, D19 has no host check.
- The token is keyed, not a plain hash (the hubnode's proposal, 2026-12-15, accepted with "Yes, draft both").
- Checked at commit, so nothing needs rewriting later; the push check is a backstop.
- A repo name that is also a common word is matched as a whole word all the same: the owner, 2026-12-08, "they're my product names almost certainly".
- Built before 0.22.0, so no release ships `pairs`' exemption lists or `private-words.txt` (the owner, 2026-12-15: "lets finish those two specs before releasing 0.22.0").
- `history-cleanup`'s code is built here, in one job: it is one search, in `cmd_privacy`; the cleanup itself runs on a released jig in each repo.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
