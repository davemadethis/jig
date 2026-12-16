# random-ids: an item's id is a ULID given at birth, naming no repo

Source: the owner, jig review session, 2026-12-15 (staged as random-ids.md)
Scope: 1.0.0/release-0-21-1

The owner, 2026-12-15, on item ids: "id's should not name a repo. Source already says where they came from and their .jig folder already says where they landed. the id doesn't need a repo name at all, so hashing them there is ALSO pointless." On what replaces them: "I like numbering for things like decisions, but an ID ought to have been random from the start, and does not require coordination so it can be named right away. A hash of it's contents or a ULID". Asked "Have the hubnode stage the random-id spec, using ULIDs?": "Yes, ULIDs".

What it asks:
- A staged doc or spec gets its id when it is written: a ULID (48 bits of time, 80 random, Crockford base32), made by a few lines of stdlib Python in `jig.py`. The id names no repo.
- Gone: the `<name>-<number>` form, trunk numbering of items, the `<name>-?<slug>` placeholder, `jig item id`, and the rewriting of placeholder citations at merge.
- Decision records and ideas keep their numbers (the owner: "I like numbering for things like decisions").
- Every reader of item ids (roadmap holds, joins, ends, the inbox, rig) reads the new form.
- Existing ids convert by a check plus hand steps, never conversion code in `jig update` (the owner's rule: migrations are by hand).

Why a ULID over a hash of the contents (the reviewer's reading, which the owner took): a ULID sorts by when the item was made, needs no coordination, and fits in stdlib; a content hash would have to be frozen at birth, since items are edited and keep their id, and two items born with the same text would collide.

Out of this spec's way: until it lands, an item id's repo prefix is a name like any other, and the privacy check treats it so.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
