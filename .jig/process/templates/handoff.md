# Handoff: <job>

Commit: <the commit it hands off>
Date: <YYYY-MM-DD>
Spec: .jig/project/specs/<task>.md
Id: <the spec's id>
Replaces: <the job's earlier note, when it hands off again>
Deferred: .jig/process/deferred/<job>.md, or none

## Built
<!-- what this delivers, in a few lines -->

## Done-when evidence
<!-- one line per spec item: the command run and what it printed. One more line names the
     test sections run, or says the change's touched set can't be named (a move or rename
     across the tree). Then one line for each existing test or check the branch changes, a line
     added inside a case or its setup included; a test it adds needs none:
     `<file> § <case or section>: <what changed> ← <source>`. A count names its command. -->

## Review
<!-- findings from the adversarial review, and what you did about each. One line per round:
     `Round N, <review> <range>: B blocking … taken: N should-fix, M optional; deferred: K`.
     Every finding not taken is a row of the Deferred file above, with its round, rank, where
     and reason [seen/assumed]; with none, delete that file and write `Deferred: none`. -->

## Fold-in
<!-- Every documentation page that covers code this changed: does it still describe the
     code? Replace each ___ and tick the box: the stale sentences are edited (deleting
     counts), or none went stale and this says why. A guide drawing on one of those pages
     has its own line: is it still true? The gate refuses an unanswered line. An UNOWNED file has no page
     covering it: add it to a system's code in .jig/product/systems.json, or say why it needs none. An ENDING
     line asks whether an ending no one has answered is code: the hubnode answers it on trunk, in
     systems.json or the findings, and the line says which. A pair line
     (`<id> vs <log> § <ids> (<page>): ___`) is answered after its colon, once for every id
     on it: agrees, narrows: <how>, or conflicts: <resolution>; on a line of several ids,
     narrows and conflicts name at least one of them. jig reads the rest of the line, so it
     stays as jig wrote it. -->
- [ ] <page> — updated / no change because ___

## Shared files changed
<!-- each shared/common file, and why this job had to touch it -->

## Test by hand
<!-- what a person should click or watch -->

## Left
<!-- what remains on this job -->
