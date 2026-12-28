---
id: 01MAXYSCBDQ4CN79AJJZY8D639
target: this
kind: spec
change: new
destination: .jig/project/specs/bug-repos-case.md
source: the hubnode, 2026-12-26
---

# Re-adding a repo with a path in another case keeps its entry

Source: the hubnode, 2026-12-26: a repo re-added to the repos list with a path that differs only in upper or lower case lost its designer folder. The owner, 2026-12-28: "stage a fix for the repos list bug in alpha/reported-fixes".

## Intent

`jig repos add <name> <path>` for a repo already listed updates its path and keeps everything else its entry holds, on a disk that ignores case as on one that doesn't.

## Seen

In a throwaway repo, 2026-12-26: an entry with a `designer` key, added again by the same name with its path in another case, lost the key.
