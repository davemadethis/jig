# Deferred: frozen-systems

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | optional | `coverage_rules` and R6 read git's quoted names, so a new file with a non-ASCII name escapes the scarce-number and "code file in no system" checks | plugin/templates/jig/jig.py, `coverage_rules` and `reserved_refusals` | Predates the job and is outside its rule; `diff_names` fits both [assumed] |
| 3 | optional | R9 says a waiver may name "a system above" the frozen one; that system must itself be frozen | plugin/templates/jig/process/rules/rules-jobs.md:139 | It fails safe: the commit is refused and `jig open` warns; the fix is one word [seen] |
| 3 | optional | After a hand merge, two texts say to run derive.sh and commit on trunk; R9 refuses that commit where the derived file is in a frozen system, and its message points at unfreezing | plugin/templates/jig/jig.py:3162, plugin/templates/jig/process/rules/rules-handoff.md:156 | It fails safe, and the next `jig merge` writes the file [seen] |
