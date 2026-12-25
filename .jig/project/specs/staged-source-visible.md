---
id: 01MANGKB0SHCWNFNK3YRQZRYKH
target: jig
kind: spec
change: new
destination: .jig/project/specs/staged-source-visible.md
source: another repo's designer / 2026-12-17
---
# staged-source-visible: a spec that takes its text from a staged doc says so before a worktree goes looking

The owner, 2026-12-17: "/jig:stage a spec to close the gap you spotted to `jig`"

The gap, as the stager put it to him that day: "a spec can name an untracked staged doc as its source, and nothing warns that no worktree will see it."

The stager is a design session for another repo. jig writes a repo outside this one's family as a token; the key that makes tokens is not on the stager's machine, so its `source:` line names no repo.

## What happened

On 2026-12-17, in this repo, the spec `standards-rulesets` said three rulesets "land from the staged docs". [seen: its Done when, at `d46f4fcf`] Those docs were in the trunk checkout's `.jig/project/staging/`, which ignores every file in it; a staged doc is untracked until the roadmap holds it. [seen: `.jig/project/staging/.gitignore` and `rules-staging.md` at `d46f4fcf`] The hubnode passed the owner its drafter's report, in the hubnode's words: "That text isn't anywhere I can see: not on trunk, not in git history, and not in the 0.19.0 staging hold". The stager's reading of why: the drafter was in a worktree, which holds only committed files.

The owner had just run the update in every repo, and wrote: "in every jig install just now I think each one looked for staged docs that were supposed to be incorporated into jig before it updated... now I've run update and even jig is confused." He then asked whether the same had happened everywhere: "Did update tell all of the repos to look for staged specs that weren't there? Did any of them end up finding or writing their own?"

What the stager found, read-only, that day. The text was where it had been staged. The update had rewritten the header of each staged file and left the bodies. Three docs are now tracked beside the spec. [seen: `d66a0611`, "roadmap: hold the code, test and format rulesets beside standards-rulesets"] Of 17 other repos read, none has a spec that reports its source text missing and none wrote a stand-in; the search was by wording, and three more repos were not read. The owner's own account of the cause, the same day: "I think perhaps this process started in jig after finishing its update and continuing a job that touched the specs I originally asked about, rules specs, etc. I think an investigator may be unncessary now."

So the cost was one drafter's report, the owner's alarm, and that read. The worse outcome did not happen in the repos read, and could have: a session that cannot find its source text writes it again from the spec's description. That risk is the stager's reason for this spec.

## Intent
A spec whose work lands text from a staged doc never reaches a worktree without that doc, or without jig having said where it is.

## Done when
The first three lines are text only and stand alone. The last four are the listing, which is code; whether one occurrence earns it is the owner's (Decisions), and the hubnode may land the first three without them.

- [ ] The drafter's and the subnode's skills each say, in a sentence: a staged doc that is not in your worktree is in the trunk checkout's staging folder; ask the hubnode for it, and never write it again from a description.
- [ ] `rules-staging.md` says the same where it says a staged doc is untracked until held.
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` passes.
- [ ] Before a job's worktree is made, jig lists each staged doc the job's spec cites that is in staging and not held, with the two ways out: hold it (`jig roadmap hold`, on the owner's yes) or resolve it first. The message says why: a worktree holds only committed files. "Cites" means the spec names the doc's id, its placeholder id, or its file name.
- [ ] A held staged doc, and a cited item that is no longer staged, are not listed.
- [ ] A smoke case: a spec citing an unheld staged doc is listed when its job opens; held, it is not.
- [ ] `marketing/FEATURES.md` has its row, before the code.

## Out of scope
- Tracking every staged doc. jig keeps staging uncommitted until a doc is held. [seen: `rules-staging.md`]
- Telling a doc a spec lands text from apart from one it only names as where a request came from. Listing both costs a line; guessing wrong costs this fault again.
- Cleaning up other repos. The fix ships to them with jig; the stager found none that had met the fault.

## Touches
- `plugin/templates/jig/jig.py`, where a job is opened
- `plugin/skills/drafter/SKILL.md`, `plugin/skills/subnode/SKILL.md`
- `plugin/templates/jig/process/rules/rules-staging.md`
- `tests/`, `marketing/FEATURES.md`

## Alternatives considered
- Do nothing: the hubnode holds a doc by hand when a session reports it missing. It worked on 2026-12-17. Not chosen by the stager, because the report read as lost work and the next session may rewrite instead of report.
- The skills' sentences alone, with no listing. Cheapest, and it may be enough. The owner, 2026-12-05, of jig 1.0.0: "It should also be a massively shrunken version of jig, since it's bloated right now". That is why the Done when is split.
- Refuse to open the job. Not chosen by the stager: a spec may cite a staged doc it does not need in the worktree.

## Decisions
- Interpreted: "the gap you spotted" is the one quoted above. The owner did not say how to close it; everything under Done when is the stager's.
- Interpreted: how jig knows a spec cites a staged doc is the worker's. Items carry ids since 0.22.0, and a doc staged from a chat is cited as `<repo>-?<name>` until it has one. [seen: `rules-staging.md`; `standards-rulesets.md`'s Source lines]
- Open, the owner's: one occurrence is the evidence. Whether that earns code, or only the skills' sentences, is his.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
