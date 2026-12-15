# Deferred: pairs

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | O2: a refused export's line numbers are the exported file's, after private spans are cut; the refusal says to fix it in the private half, where the line differs | `plugin/templates/jig/jig.py` export_finds | the hubnode's call, round 1: deferred; the find names its file and text, which find it in the source [seen] |
| 1 | optional | O4: in a `side: none` repo with a public remote, a tracked `.jig/process/private-words.txt` is itself a find on every push | `plugin/templates/jig/process/rules/rules-pairs.md` | the hubnode's call, round 1: deferred; nothing leaks, the push is refused [seen] |
| 3 | optional | o3: push privacy joins only the lines a commit adds; a phrase finished by an unchanged neighbouring line isn't seen | `plugin/templates/jig/jig.py` privacy_scan | the hubnode's call, round 3: deferred with O4; it reaches only a `side: none` repo with private words and a public remote, and the export reads whole files [seen] |
| 3 | optional | o4: words split by letters, not separators (`Blue%20Heron`, `Blue<br>heron`), are missed | `plugin/templates/jig/jig.py` private_hits | the hubnode's call, round 3: deferred; rare, and the publisher reads every changed line of the public diff [seen] |
| 4 | optional | o2: `PRIVATE_LIKE` needs `private` as a whole word, so a pair written `<!-- private_start -->` … `<!-- /private_end -->` is neither cut nor refused | `plugin/templates/jig/jig.py` PRIVATE_LIKE | the hubnode's call, round 4: deferred; both ends must be malformed the same way, and the publisher reads every changed line of the public diff [seen] |
| 4 | optional | o3: `squeezed` composes with NFC, not NFKC, so a fullwidth spelling of a private word misses | `plugin/templates/jig/jig.py` squeezed | the hubnode's call, round 4: deferred; rare, and the owner's ruling (2026-12-12) answers spellings through the list, not a smarter search [seen] |
| 11 | optional | O3: if a pull request were ever merged on GitHub into the public half, the next export's diff would show the publisher a stranger's lines, replaced by the export | `plugin/skills/publisher/SKILL.md` Export | the hubnode's call, round 11: deferred, no code; the owner merges nothing on the public remote, and the export replaces every tracked file [seen] |
