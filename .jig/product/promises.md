# Promises

What this product promises. A change to an entry is the owner's, asked before it is made.

## Users

## Principles

## Hard rules

## Invariants

### registry

- I1 A folder's path goes into this machine's repo list only in the form `stored_path` gives it. Why: the list holds the owner's own paths, and one stored as a session's mount would be found by no other session. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### family

- I2 A repo's address is read from its git remote only as `my_entry` compares it. Why: an address written two ways would make two clones of one repo look like two repos. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### roadmap

- I3 The roadmap's draft sits in the one place `roadmap_draft` writes it. Why: `roadmap edit` reads it there, and a draft inside a tree could be committed as a second roadmap. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### decisions

- I4 A decision record or an idea gets its number only from `give_numbers`. Why: a number given any other way could repeat one a deleted record or idea had, and a citation would then name two things. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### cites

- I5 The hash a row of `.jig/product/cites.json` holds is written only by `cites_stamp`. Why: `jig cites` compares it with the cited text's hash now, so one made another way would show a text as changed when it isn't. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### messages

- I6 A message jig writes into its repo's inbox is written only by `cmd_send`, which decides its text and where its file goes. Why: `jig inbox` and `jig watch` read that header in that folder, and would miss a message written another way. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

### privacy

- I7 The code that lets a refused push through is made only by `refuse_push`. Why: the owner's yes covers one push, so the code has to come from exactly what that push holds and where it goes. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

## Dependencies
