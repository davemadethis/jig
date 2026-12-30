---
id: 01MAMFJCMWQSR41Y6V6JHY1CQF
target: jig
kind: spec
change: new
destination: .jig/project/specs/review-to-cut.md
source: the owner / 2026-12-24
---
# review-to-cut: after the modules exist, trace the seven parts second trim left alone and bring the owner what could go

Source: the owner, 2026-12-24: "we can stage a review-to-cut of the 8 parts staged and scheduled for AFTER modules/refactor rather than tackling it here and now." Of survey, review and handoff, and items, 2026-12-24: "this will come at the very very end". Of the other candidates, 2026-12-23: "Hold on the not-ready items". 2026-12-28, on an eighth part this listed: "take designers and sketchers off the review-to-cut list".

Build after `jig-modules`
Build after `tests-by-module`
Build after `skills-point-only`
Build after `check-records`
Build after `handoff-review-flow`
Build after `one-way`

## Intent

The owner wants jig halved. Second trim cut what ties repos together and left seven parts of jig unexamined. Now that jig is systems, find each part in the map (`.jig/product/systems.json`), where one may be several systems, trace it, sort what it holds, and put to the owner what could be cut, moved to a skill or merged, each as a decision he answers. This job changes no code. It ends in a report and, for each cut he approves, a staged spec.

## Givens

The seven parts are named by the old layout, and their old sizes are gone from this table: count each at the start, in the systems that hold it now.

| Part | What is known |
|---|---|
| Survey | Traced once on 2026-12-23, before second trim: about 1,050 lines only report; about 800 report and enforce (page forms, doc homes, page levels, the findings record), called by the commit hook, gate and handoff; about 460 enforce or act and are never printed by survey, mostly glossary code. About 380 could move to the survey skill. About 109 smoke cases in 17 sections match survey's exact wording |
| Review and handoff | Not traced. Seen on 2026-12-24: it holds the gate (its largest function), the handoff command and its fold-in, recording a review, the reading list, the systems listing and lookups of what a page or term claims. Several unbuilt specs add to it |
| Items | Not traced. Seen on 2026-12-24: the staging command is its largest function at about 300 lines; it also holds the staging check, splitting and joining items, ids and headers, and turning a staged file into a spec |
| Update's hand-step lists for records and ledgers | Listed as a candidate; depends on every repo having done its hand steps |
| Rig | Listed as a candidate; it only reports |
| The skills | Listed as a candidate; the hubnode's and the decision card's are the largest |
| Little-used commands | Listed as candidates: `hook`, `ideas`, `glossary` |

- `[seen]` The owner, 2026-12-23, on survey: "we'd have to discuss survey's parts". On the rest: "what else can be cut??"
- `[seen]` The owner, 2026-12-23, when two commands were first listed as candidates because he never types them: "Why would we remove those commands? The hubnodes use them not me." So a command is little-used only if no skill, rule or session uses it either.
- `[seen]` Every finding survey gives an id is answered by id in a repo's config, and `update --apply` recomputes them.
- `[assumed]` Other specs will have changed these parts by the time this builds, which is why it waits on the ones in this repo's specs folder (the `Build after` lines) and comes last: the tune-up advisory and the layers, frozen-systems and exports specs add to survey; check-records, the handoff spec and the review-validity hash rework review and handoff; second trim shrinks the part beside items that tracks which staged items the roadmap holds.

## Decisions

The owner's rules for all of this work, each quoted:

- "2. Definitely keep what makes it deterministic."
- "Sub 1000 lines should be a target for each part."
- "decisions are pretty essential"
- On a change of shape: "We just want jig to lack the old way and define the new way and test after update that the new way is followed"

Filled in by the trim session (the session that wrote second trim's specs):

- `Interpreted:` This job changes no code, and comes last in the build scope, after every spec that adds to these parts. Its outcomes for a candidate are: cut, move to a skill, merge with another function, or keep.
- `Interpreted:` For a command, the trace searches every skill and rule for it before calling it little-used, on the owner's words above.
- `Interpreted:` A second pass checks each trace against the code, and the report gives one total against half of the file's size on 2026-12-23. Neither is the owner's ask; both are there so he can trust the list.

- `Interpreted:` For each part the trace gives, per function: what it does in a line, who calls it, and one class. The classes are: only reports; reports and enforces; enforces or acts and is never printed; and filed under the wrong part.
- `Interpreted:` What only reports is a candidate to move to a skill or go. What enforces stays unless the owner says the rule itself goes. What is misfiled moves to its own part and is no cut.
- `Interpreted:` Each candidate is put to the owner as one decision: what it is, what uses it, what is lost without it, and its lines. The job proposes and he decides; nothing is cut on the trace's word.
- `Interpreted:` Each cut he approves becomes one staged spec for jig, with his words quoted, read by a second reader before it is staged. A candidate he turns down is recorded in the report with his reason and not raised again.
- `Interpreted:` The role is the investigator's, since the work is reading code and reporting. Where the host allows, it traces the parts in parallel and checks each trace against the code before any of it reaches the owner.
- `Interpreted:` The skills are traced differently: for each, which of its lines restate a rule that a ruleset already states. `skills-point-only` will have removed most of those; this lists what is left.
- Corrected on the owner's word, 2026-12-29, "make all the spec corrections once the split has merged": the parts are found again in the systems map and sized at the start; `share` and `reserve` are off the list, since the hubnode uses them; and it builds last, after `one-way`.

## Done when

- [ ] A report in `.jig/project/documents/` has, for each of the seven parts, its line count at the start, a row per function with its class and callers, and the candidates with their lines.
- [ ] Each trace was checked against the code by a second pass, and the report says how many rows that pass changed.
- [ ] Each candidate was put to the owner and has his answer in the report, quoted and dated.
- [ ] Each approved cut is a staged spec that passes `jig staging check`.
- [ ] The report gives one total: lines in `jig.py` at the start, lines the approved cuts would remove, and how far that leaves jig from half of 23,976.
- [ ] `git status` shows no change to `jig.py`, the rules, the skills or the tests.

## Out of scope

- Cutting anything: the staged specs this job ends in do that.
- Decision records (1,488 lines) and what a decision touches (933). The owner: "decisions are pretty essential". `Interpreted:` merging their near-copies is the staged `one-way.md` spec's work, not this one's.
- The queue and the data rules, which stay, and grant, which stays for now.
- The parts second trim already cuts.

## Touches

- `.jig/project/documents/` (the report)
- `.jig/project/staging/` (one staged spec per approved cut)

## Alternatives considered

- Trace the parts now, before the modules exist: rejected by the owner, who scheduled it "for AFTER modules/refactor". Each part is easier to trace as its own files with their imports stated. Reason is [seen].
- One spec per part: rejected because the seven share one method and one question to the owner, and a cut in one part often frees a helper in another. Reason is [assumed].

## Roles
<!-- filled by jig staging resolve -->
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
