---
id: 01MA2XATFEZBNK7H3GEY5MTSMH
kind: spec
target: this
change: new
destination: .jig/project/specs/bug-declared-not-guessed.md
source: five reports from repos on jig and the hubnode, 2026-12-14 to 2026-12-17 (feedback group G7)
joined-from: jig-?feedback-2026-12-17-process-path-listing-has-no-exception, 01MA2C6SEZ3TPXNYWE0GE1A4WG, 01MA2DFMDGPN3RK8BPN8Z3PACE, 01MA26XHW1Q6QZEX362RFD9X2F
---
# bug-declared-not-guessed: what a thing is comes from a declaration or the owner's answer, never from its shape

Source: a repo on jig, 2026-12-17: "A page line that names a jig folder on purpose is listed on every update, with no way to record why"
Source: a repo on jig, 2026-12-17: "A document's own section label, "D-1", is read as a single-log id, on every update, with no way to record why"
Source: the hubnode, 2026-12-17: "Rig marks every waiting spec as maybe built after a release, and so shows no waves". The owner, on it: "that is not the behavior we want"
Source: a repo on jig, 2026-12-14: "CSS, HTML and .mjs get pages but are never asked for tests". The owner, there: "html and css create docs but not tests, they should have tests", and "focus on why tests weren't written"
Source: a repo on jig, 2026-12-14 (§2 of the survey-strays report): "a system moved under another counts as new, so the hook refuses it for having no tests"

## Why

1. Why do all five misfire? jig decides what a thing is from its surface: a `.jig/` substring, a `D-\d+` shape, a file in a tag's tree, a file ending, a system's full name.
2. Why does each come back? Each surface guess has false cases, and none has a place for the owner's answer, so a judged line is listed again on every run.
3. Why is there no place? `findings` takes only survey's page kinds (`FINDING_KINDS`), and the rest of these signals were built as plain listings or hard refusals, not as proposals.

## Givens

- [seen] `FINDING_KINDS = ("rules", "copy", "reserved", "page", "deep", "shape", "contract", *LEVEL_KINDS)` (`plugin/templates/jig/jig.py`, near line 6002); `entry_problem` refuses any other kind.
- [seen] `project_review` lists each `process_lines` hit as `line N: "<path>" names how the repository is worked … unless the product itself reads it`, with no id (near line 24214). rules-docs.md, Product and process, says more: "What the product does with the same things is the product's: … a tool whose product is jig."
- [seen] `old_log_citations` runs `bare_old_id(REC)`, `(?<![\w/.-])(?<!§ )(D-)(\d{1,3})(?![\w-])`, over every prose line of every tracked `.md`, and lists each hit with no id (near line 21255).
- [seen] The conversion writes the same guess, not only lists it: `record_citations` → `log_cites_rewritten` → `bare_ids_rewritten` rewrites each bare `D-n` in every tracked `.md` outside a metarepo (near lines 21188, 21224, 21334). A legal template's `## D-1. Sweat Terms` would become `## idea-01. Sweat Terms`.
- [assumed] The reporting repo's template escaped that rewrite because its migration ran by hand or its files sit outside what the conversion writes. The report says only that the dry run lists the lines.
- [seen] `rig_items` sets `released` on every waiting spec whose file is in the newest release tag's tree (`held_at(tag, specs)`), and `rig_waves` keeps a spec with `released` out of every wave (near lines 24722, 25106). It came from a7980b16, which changed a released spec from "built" to "labelled".
- [seen] A built spec already leaves by declared signals: `waiting_specs` drops a spec a handoff note's `Spec:` line names, and the merge deletes a finished spec (`finished_specs`). Every spec waiting at release time was committed on trunk before it, so the tag-tree signal fires on all of them.
- [seen] `SRC_EXT` (twelve endings) decides "code" in five places: `is_code` (the hook's "code file in no system", survey), the reading list's unowned files, M1's metarepo refusal, and import evidence. `CODE_EXT` adds `.sh`, `.cmake`, `.kconfig` for the workaround scan.
- [seen] Fold-in already declares before it guesses: "A file a system's code names is asked about whatever its type (sdkconfig, a devicetree overlay)" (near line 4055).
- [seen] Survey lists every system whose `tests` is empty, whatever its files' endings or folder (`systems_untested`, near line 6908). A system may claim files under `scripts/`.
- [seen] `coverage_rules` counts a system as on trunk only when trunk's map held its page or its full name (near line 807). Moving `demos` under `site` changes both.
- [seen] `systems.json` already holds declared lists beside `systems`: `not_docs`, `deep_subsystems`, `boards`, `genres` (`SYSTEMS_KEYS`).

## One layer up

- Sibling: the page findings (`shape`, `contract`, `section`) do this right. They are listed with an id, answered once in `findings`, and counted answered after that. The process-path and old-id listings do the same job without the record.
- Sibling: fold-in and the systems map do this right for code. A file a system claims is code whatever its ending. Only the unclaimed side guesses, with a fixed list no repo can change.
- Sibling: a spec's "built" state is declared twice already, by a note's `Spec:` line and by the merge deleting it. The release label is a third, guessed signal beside two declared ones.
- Pattern: the owner's rule of simple lists over clever matching. A model-written, owner-approved list, or one answer per id, replaces every narrower regex here.

## Correction

One principle, applied to each signal: a heuristic only proposes, under an id the owner answers once; what a thing is otherwise comes from a declaration jig already keeps. A signal that cannot tell its two cases apart is removed, not tuned. Each part changes what produced the symptom, so none of this is a workaround.

1. **Process paths become findings.** Each page line naming a `.jig/` path is a `process` finding, id `process:<page>:<the path named>`. The id is keyed on the path, not the line, so it survives edits above the line. `exception: <reason>` answers it. The listing's text says what the rule says: what the product does with that folder (reads, writes, refuses, or produces files for it) is the product's.
2. **Bare old ids become findings, and are never rewritten.** Each bare single-log id `old_log_citations` lists is an `old-id` finding, id `old-id:<file>:<id as written>`, answered once. The conversion rewrites only `<log> § <id>` citations, which can't be anything else; a bare id is listed, never edited. That removes code (the bare rewrite) rather than adding a narrower match.
3. **The release label goes.** A spec waits until a handoff note names it, a job takes it, or it is deleted. a7980b16's own subject states this rule. `released` leaves rig's items, its `--json`, its waves and the rig skill, along with `released_label`. A spec built outside jig's flow is deleted by hand, as any stale spec is.
4. **Code is declared, by the systems map.** A file a system's `code` claims is code, whatever its ending or folder. For files no system claims, the systems map holds `code_endings`, the repo's list of endings that are product code. Absent, it reads as today's twelve endings. Every reader of `SRC_EXT` reads it instead, through one function. Survey and update propose each ending found among unclaimed product files that is neither listed nor answered, as an `ending` finding (`ending:.css`). The owner answers it once:
   - add the ending to `code_endings`, and from then on the hook refuses a new file with that ending in no system;
   - or `exception: <reason>`, which says the ending is not code.

   Fold-in asks about a changed file whose ending is unanswered, so the question comes while the file is written.
5. **A system is the code it claims.** A system in a commit is on trunk when trunk's map held its full name, its page, or any of its code globs. Moving a system under a parent, or moving its page, keeps it the same system.

## Intent

Every place jig decides what something is reads a declaration (the systems map, a handoff note, the merge) or the owner's recorded answer. A judged line is answered once and never listed as unanswered again.

## Done when

Findings (parts 1 and 2):
- [ ] In a throwaway repo, a page under `docs/` naming `.jig/project/staging/` is listed by `jig update` and `jig survey` as `process:docs/x.md:.jig/project/staging/`, not answered. With that id recorded as `"exception: the product writes files for that folder"`, it is shown with its outcome and counted answered. The page naming a different `.jig/` path lists that path's own id, not answered (smoke).
- [ ] The listing's text names what the product does with the folder, as rules-docs.md's Product and process does, in update and in survey.
- [ ] In a repo converted from a single log whose `D-1` became an idea, a tracked page holding `## D-1. Sweat Terms` and `under Part D-1` is listed as `old-id:<page>:D-1`. With an `exception:` entry for that id, it is shown answered. Removing the entry lists it again (smoke).
- [ ] The conversion leaves a bare `D-1` in a tracked page as written, and still rewrites `decisions.md § D-1` to its record or idea (smoke).
- [ ] `entry_problem` accepts `process:`, `old-id:` and `ending:` ids. rules-docs.md's findings record lists the three kinds.
- [ ] The symptom is gone: in the reporting repos, after one exception each, `jig update`'s Repo files to review lists the receiver page's `.jig/project/staging/` line and the template's five `D-1` lines only as answered.

Release label (part 3):
- [ ] After `jig release` in a repo with two waiting specs in one scope, `jig rig` shows one wave and no "if it was built, delete it" label, and `jig rig --json` has no `released` key (smoke).
- [ ] The rig skill no longer names the `released` label or its question.
- [ ] The symptom is gone: in the jig repo after a release, rig's waves come from the scopes holding the waiting specs.

Code endings (part 4):
- [ ] With `code_endings` listing `.css`, committing a new `src/look.css` that no system claims is refused with "a code file in no system", as `src/look.ts` is (smoke).
- [ ] With no `code_endings`, the hook refuses exactly what it refuses today (smoke: the existing `systems` cases pass unchanged).
- [ ] `jig survey` lists `ending:.css` for an unclaimed `.css` file when `.css` is neither listed nor answered. An `exception:` entry answers it, and listing `.css` in `code_endings` removes the finding (smoke).
- [ ] A file under `scripts/` that a system's `code` claims is that system's code in survey and fold-in.
- [ ] `SRC_EXT` has one reader, the function that applies `code_endings`. `grep -n "SRC_EXT" plugin/templates/jig/jig.py` shows only its definition and that function.
- [ ] rules-systems.md, What the map leaves out, defines a code file by the map: claimed by a system, or ending in `code_endings`.
- [ ] The symptom is gone: in a repo shaped like the reporter's, `look.css` in no system is listed by survey until `.css` is answered, and refused at commit once `.css` is listed.

System identity (part 5):
- [ ] Moving an existing system with `tests: []` under another system, with its page moved into the parent's folder and its code globs unchanged, commits with no "has no tests" refusal (smoke).
- [ ] A system added with a new page, a new name and new code globs is still refused for having no tests (smoke).

While building:
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and the touched smoke sections (`findings`, `boundary`, `log_cites`, `rig`, `systems` and any others the change reaches) pass while building. The complete suite is the gate's.

## Out of scope

- The survey-strays report's §1, a stray's provenance: that is G11's spec.
- A move that renames a system and changes its code globs in the same commit. It reads as new, and the hook asks for tests. Moving the system and moving its files in two commits avoids it. Tracing files back through git's renames is more matching than the case is worth [assumed].
- Seeding `code_endings` in existing repos. Absent reads as today's list, so no repo needs a conversion. Each repo's owner answers survey's `ending:` findings.
- Import evidence's per-language list (`PY_EXT`, `JS_EXT`, `C_EXT`). Those name what jig can read imports from, not what code is.
- Proposing a home for a generator's output path under `scripts/`. A system claiming the generator is the declaration, and the report's output-path rule is matching the owner's rule on lists rejects.

## Touches

- `plugin/templates/jig/jig.py`:
  - `FINDING_KINDS`, `entry_problem`, `finding_id`;
  - `process_lines`, `project_review`, `cmd_survey` (`process_in_pages`, `code_unclaimed`, the new `ending` findings);
  - `old_log_citations`, `bare_ids_rewritten`, `log_cites_rewritten`, `record_citations`;
  - `rig_items`, `rig_waves`, `released_label` and rig's printers;
  - `SRC_EXT`, `is_code`, the reading list's unowned files, M1, the workaround scan;
  - `coverage_rules`, fold-in's unowned files;
  - `SYSTEMS_KEYS` and the systems map's validation (`code_endings`).
- `plugin/templates/jig/process/rules/rules-docs.md`, § Product and process and § The findings record.
- `plugin/templates/jig/process/rules/rules-systems.md`, § What the map leaves out.
- `plugin/skills/rig/SKILL.md`, `plugin/skills/survey/SKILL.md`, and the update skill's findings step.
- `tests/smoke.sh` (`findings`, `boundary`, `log_cites`, `rig`, `systems`).
- `marketing/FEATURES.md` (the `code_endings` row, and a change to the rig row).

## Alternatives considered

- Narrow `bare_old_id` to skip `Part `, `Section `, headings and quoted strings (the section-label report's first option). Rejected: every narrower shape still has false cases (`Form D-1`, a table cell), and the owner's rule is lists over clever matching. This reason is [seen].
- Keep a "maybe built" warning on a better signal: a spec older than the release, or one whose Touches changed since. Rejected: the note and the merge already declare built. Any third signal guesses at what those two state, and the owner said today's behaviour "is not the behavior we want". This reason is [seen].
- Widen `SRC_EXT` to `.css .scss .html .mjs .mts .cjs .astro .vue .svelte` for every repo (the markup report's correction). Rejected:
  - a fixed list is still a guess, and it starts refusing new files in every repo on update;
  - a repo whose `.html` is generated, or whose `.css` is vendored, would have to fight it;
  - the `ending:` proposal still reaches every repo without a refusal it didn't ask for.
  This reason is [assumed].
- Have the hook refuse a new file whose ending is unanswered, so the question is forced at the first commit. Rejected: it adds a refusal in every repo for images, data and lock files, and fold-in's question reaches the same moment without one. The owner took this (Decisions).
- Identify a moved system by git's rename detection of its page (the strays report's second option). Rejected: a page move is not what makes it the same system, its code is. The globs are already in the map, with no history to read. This reason is [seen].
- Drop the process-path listing for repos whose product is jig-adjacent. Rejected: it needs a flag jig doesn't have, and it would hide a real process line on such a page. This reason is [assumed].

## Decisions

- Answered: the owner's "html and css … should have tests" was said in one repo. Each repo's owner answers it once, through `ending:` findings; jig's default list stays at today's twelve endings, and the hook does not refuse a new file whose ending is unanswered. The owner, 2026-12-17, taking each recommended option: "Take all recommended".
- Interpreted: answered findings stay shown with their outcome, as contract exceptions are today, and count as answered. Survey's last line no longer counts them as waiting.
- Interpreted: an `old-id:` finding's id carries the id as written (`old-id:protocol/templates/hiring-mandate.md:D-1`), one per file and id, not per line.
- Answered: dropping the conversion's bare-id rewrite is in scope. It is the same guess acting instead of proposing, and it would edit a legal template's section names in a repo that isn't a metarepo. The owner, 2026-12-18: "yes".
- Interpreted: the conversion still writes a bare old id as its record's or idea's id inside the records and ideas it writes from the log's own text, where a bare id can only be the log's and the file is never edited afterwards (M2). Every other tracked file keeps its bare ids as written, listed as `old-id` findings. A page's bare id of an old non-`D-` prefix (a metarepo's `decision_prefix`) is left as written and not listed.
- Interpreted: an `ending` finding skips files under `docs/` as well as pages: a figure or a datasheet is the docs tree's, as the findings smoke's page folder holds one.
- The code-endings part changes what the hook refuses only in a repo whose owner lists an ending. In no repo does it change on update alone, so this spec does not need build placement beside rules-code.

## Roles

drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
