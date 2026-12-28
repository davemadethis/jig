# Deferred: links-report

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | A repo whose checkout stands on an old branch can show one item in two repos: a file in its folders counts though trunk's log says it was forwarded | plugin/templates/jig/jig.py:18250 | The fix reads the forward notes of every repo with staged files, on each run; back on trunk the line goes [seen] |
| 4 | should-fix | A scope another repo waits on is missing from "Scopes other repos wait on" while nothing is in it yet | plugin/templates/jig/jig.py:18421 | The wait itself is printed and counted, so nothing is hidden; the owner chose a fix of the blocking condition alone [seen] |
| 4 | optional | `jig links` starts git more often than at 98e77047 once one repo of a family waits on another: 51 to 66, 41 to 63 and 39 to 69 in the three repos measured | plugin/templates/jig/jig.py:18228 | It is the cost of answering as `jig open` does, and it doesn't grow with the number of waits [seen] |
| 5 | optional | Correction 6 of the bug spec doesn't name a phase whose checks are all ticked but which has a scope with nothing in it | .jig/project/specs/bug-links-item-place.md:58 | The code handles it, and the spec's second Done when covers it; nothing that runs reads the sentence [seen] |
