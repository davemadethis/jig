# The drafter asks the owner what the repo already answers

Source: a product repo's hubnode session / 2026-12-05 / the owner (staged as feedback-2026-12-05-drafter-answers-own-questions.md): "after writers draft they should always read relevant decisions and docs to answer their own questions, then present only what's needed from me in a decision card."
Kept separate from designers-and-sketchers: the owner, 2026-12-05: "keep the three specs as three jobs"
Kept separate from stubnode: the owner, 2026-12-05: "keep the three specs as three jobs"

## Why
1. Q: Why did the owner get questions the repo could answer? A: The drafter has no step for the questions a draft raises. Steps 2–7 never say to answer them, drop them, or where the rest go.
2. Q: Why doesn't its one check stop them? A: Is it open?, which step 1 cites, searches only the owner's words. By that test a question a page, a record or the code answers is still open.
3. Q: Why only the owner's words? A: rig and stage each say a fact about the repo is read, not asked, and cite Is it open? for it. Is it open? never says so. Root.

The report's other half, the records:
1. Q: Why did a drafter miss the records already ruling on its pages? A: Step 5 reads what `jig reading-list` prints. That lists a page's scopes and ideas, never its records.
2. Q: Why not its records? A: Only `jig decision --page` lists them, and no skill names it. reading-list reads the same log text and prints only the ideas. Root.

## Givens
- [seen] `plugin/skills/drafter/SKILL.md` step 1 allows one question, about the intent, checked by Is it open?. Steps 2–7 say nothing about the questions a draft raises. Step 7 is "Show the spec. Proceed unless told otherwise."
- [seen] The spec template has no section for questions. Its Decisions section holds "anything chosen during the work that someone would ask 'why?' about later".
- [seen] `plugin/skills/decision-cards/SKILL.md` § Is it open? searches the owner's words: a staged file's quotes and `## Owner's answers`, a spec's `Source:` quotes, the records, and the conversation. It says nothing about the code, the pages or the glossary.
- [seen] rig, judging a staged file: "a fact about the repo is read, not asked", in the sentence that cites Is it open?. stage, Resolving: a note that asks a fact "is settled by reading the repo: neither goes to the owner (`/jig:decision-cards`, Is it open?)". Both cite the home for a rule it doesn't hold.
- [seen] Two paths already fill a gap and mark it. stage's feature-request path lists each gap it fills under Decisions as an `Interpreted:` line, and `rules-staging.md` says the same. rig's "start anyway" builds each open question as its recommended option, with an `Interpreted:` line naming it unanswered. The drafter's own text has neither, so a spec from a story, a doc, a report or a conversation gets no such rule.
- [seen] A drafter working from files is a subnode in a detached worktree (drafter, Brief). decision-cards is "not for a subnode's questions (those go to the hubnode)". A subnode sends "a question only the owner can answer" to the hubnode, whose Rulings check it by Is it open? and batch the rest to the owner as cards. The route exists, and the drafter's step 7 doesn't use it.
- [seen] In a throwaway repo, record 0001 is in force and touches `docs/store.md`, the page of the system holding `src/store/db.py`. `jig reading-list src/store/db.py` and `jig reading-list docs/store.md` print the system and its page, not the record. `jig decision --page docs/store.md` prints it. No skill under `plugin/skills/` names `jig decision --page`.
- [seen] `cmd_reading_list` already reads `read_entries_text`, the text holding the records, and prints the ideas from it under each page, after the roadmap scopes naming that page.
- [seen] The report's `jig_version` is jig.py at v0.18.0-175 (e401585), an ancestor of main. Since then the drafter has changed only its `Source:` line, and decision-cards not at all. Not already fixed.
- [seen] The earlier fix to Is it open? tested its symptom with fresh agents on a short fixture. The new text passed, but the old text didn't fail either. `.jig/process/handoffs/bug-owner-already-answered-2026-11-22.md` records that contrast as unmet.
- [assumed] The report's counts and examples come from another repo and can't be reproduced here. They are: three specs carrying 16 questions for the owner, five of them answered by the staged doc, a page, an existing rule or the drafter's own text, or not bearing on the task; and a second drafter that skipped the records the first one read.

## One layer up
- Four paths decide whether a question reaches the owner. rig's judgment and stage's Resolving read the repo first. The drafter and the hubnode's Rulings go by Is it open? alone, so a fact question a subnode sends up passes the hubnode too.
- What differs: the fact rule was written into two callers, not into the home all of them cite.
- Two paths fill a gap and mark it, stage's feature request and rig's start-anyway. The drafter, which writes every spec, has no such step.
- The pattern to copy: the investigator turns an `[assumed]` given into `[seen]` by reading or running, and asks one question only when it can't. decision-cards already says a finding the owner's words decide "is a fix, not a question".
- reading-list shows a page's open questions (ideas) and its planned work (scopes), not what is decided there (records). That asymmetry is the second chain's cause.

## Correction
A correction, in three places. Is it open? gets the fact rule that its callers already cite it for. The drafter gets a step that answers what the repo answers, marks each gap it fills, and sends up only the choices still open. reading-list lists each page's records in force, as it lists its ideas. Each cause is a missing rule or a missing line of output, so no workaround.

## Intent
A drafter answers from the repo whatever the repo answers, writes every gap it fills into the spec as an `Interpreted:` line, and puts to the owner, as decision cards, only the choices that stay open and change what gets built. `jig reading-list` shows the decision records ruling on each page it lists.

## Done when
- [ ] (records listed: the fix fires) Smoke, in `decisions`: a record in force touches a page. `jig reading-list` of a file that page covers lists the record under the page, by its id, title and file, as it lists an idea. A superseded record, and a record touching another page, are not listed. The case fails with main's jig.py (7cf6ead).
- [ ] (Is it open?) decision-cards § Is it open? says a question the repo answers as a fact gets no block. The repo means the code on trunk, a page, a record in force, the glossary, the roadmap, or the file that raised the question. Read the answer and act on it, saying where you read it. A question whose answer changes nothing built or checked is dropped.
- [ ] (the drafter's step) The drafter skill has a step after Roles, "Answer your own questions". Each question the draft raised ends as one of these:
  - a fact in the spec, naming where it was read;
  - dropped;
  - an `Interpreted:` line under Decisions, with its reason.

  A choice that Is it open? leaves open, and whose options build different things, is also named unanswered on its line, with two to four options, one recommended, and a because. The spec holds no list of questions.
- [ ] (routing) The drafter's last step sends the unanswered choices with the spec. A drafter in a subnode sends them to the hubnode, which puts them to the owner as decision cards (`/jig:hubnode`, Rulings). A hubnode drafting from its own conversation draws the cards itself (`/jig:decision-cards`). The owner's answer replaces its `Interpreted:` line with the owner's words, quoted and dated. Step 5 reads the records reading-list prints.
- [ ] (the symptom gone) A fixture written for the test: a staged feature request with an owner's quote, a page and a record in force. The request leaves five gaps:
  1. one the request itself answers;
  2. one the page answers;
  3. one the record answers;
  4. one whose answer changes nothing the spec builds or checks;
  5. one that nothing answers, whose options build different things.

  A fresh agent with no tools gets only the new drafter skill, decision-cards § Is it open? and the fixture. It drafts the spec and lists what it would send for the owner. Pass, in 2 of 2 runs: only gap 5 is sent, with two to four options, one recommended, and a because. Gaps 1–3 stand in the spec as facts naming where they were read, and no section lists questions. The same runs on main's text are recorded beside them, whatever they show. The handoff note summarises the fixture and every run.
- [ ] `plugin/templates/jig/process/rules/rules-decisions.md`, `docs/commands.md` and `docs/records.md` say reading-list lists each page's records in force. `CHANGELOG.md` has Changed lines under Unreleased for reading-list and for the drafter.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes, and so do the smoke sections holding a reading-list case: `decisions`, `ideas`, `claims`, `family`, `homes`, `page_contract`, `roadmap`, `rules` and `systems`.

## Out of scope
- The report's step that checks every cited claim against trunk before showing the spec, for a wrong scope and a misread finding id. Its cause is a misreading of output the drafter did read, not a question it could have read the answer to. The scope a spec names is held only on the owner's yes (drafter step 3), where a wrong one shows [seen]. Nothing will do it.
- The reporting repo's three specs. That repo re-drafts them from its own session after `/jig:update`; other repos are read-only here.
- Another repo's records. reading-list lists this repo's own, as `jig decision --page` does. A metarepo's or pararepo's records on a shared page are `jig decision <n> --peers`'s to list.
- rig, stage, release and the hubnode's Rulings. Each cites Is it open?, so the new paragraph reaches them unedited, and rig's and stage's fact sentences now agree with their home.
- The spec template. Its Decisions section already holds what the drafter chose, and the new step names the `Interpreted:` form there.

## Touches
- `plugin/skills/drafter/SKILL.md`: step 5, a new step after Roles, and the last step
- `plugin/skills/decision-cards/SKILL.md`: § Is it open?
- `plugin/templates/jig/jig.py`: `cmd_reading_list`
- `tests/smoke.sh`: the `decisions` section
- `plugin/templates/jig/process/rules/rules-decisions.md` (Decision records)
- `docs/commands.md`, `docs/records.md`
- `CHANGELOG.md`

## Alternatives considered
- The report's `Open:` lines, which the cards' answers replace — rejected because rig's start-anyway already writes an open question as its recommended option, with an `Interpreted:` line naming it unanswered, so the spec stays buildable. A second marker would mean the same thing — reason is [seen]
- The report's step 4 change: the drafter runs `jig decision --page` for each page — rejected because only the drafter would run it, one command per page printing whole records. The worker and the reviewer read by reading-list too and would still miss them, and reading-list already lists each page's ideas from the same text — reason is [seen]
- Let the hubnode trim the questions after the draft — rejected because the hubnode's Rulings already screen by Is it open?, the test that lets a fact question through. Fixing that test fixes both, and the drafter, which has read the files, answers first — reason is [seen]
- Cap the number of questions — rejected because a cap drops real questions along with answerable ones, and the report's specs carried both kinds — reason is [assumed]

## Decisions
- Is it open? holds the fact rule. Every skill that screens a question for the owner cites it, so one paragraph there reaches them all.
- A filled gap is always an `Interpreted:` line, sent up or not, as a feature request's gaps already are. The owner sees every reading and can correct it before the work starts (`rules-staging.md`, feature requests).
- reading-list prints a page's records after its scopes and ideas, one line each, shaped like an idea's line. The lines readers and tests already rely on keep their places.
- It lists only this repo's own records, matched by page as `jig decision --page` matches them.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
