# Items

An [item](glossary.md#item) is one piece of planned work: a staged file or a
[spec](glossary.md#spec). It keeps one id from the moment it is written to its end, so the
[roadmap](roadmaps.md) and other repos can point at it while its file moves and its name changes.

## Ids

An id is a ULID: 26 letters and digits, made from the time and chance, so two repos never need to
agree on the next one and an id names no repo. `new_item_id` makes each one. Renaming the file, editing
it and landing it as a spec all keep the id. The hook refuses a tracked item with no id, two items with
one id, and an item whose id changes.

## The header

Every item starts with the same header, one `key: value` a line, a list written `a, b`:

| Key | What it holds |
|---|---|
| `id` | the item's id |
| `kind` | spec, doc, decisions, user-story, feature-request, feedback or roadmap |
| `target` | the repo it is for, or `this` |
| `change` | `new` or `update` |
| `destination` | the path it lands at |
| `source` | where it came from |
| `after` | what it waits on |
| `split-from`, `joined-from` | the ids it replaces |
| `moved-from` | the repo its text [moves](staging.md#moving-between-repos) from |

`with_item_header` writes the header of an item jig makes. No key says how far along an item is: its
folder does, and [the roadmap](roadmaps.md) reads its state from that.

## Waiting on another repo's work

A spec or staged file can wait on an item of any repo `jig repos` lists: `after: app:<item id>` in its
header. `jig open` refuses the spec until that item is done on the other repo's trunk. When the
other repo isn't on this machine it refuses too, and names the repo as not reached.
