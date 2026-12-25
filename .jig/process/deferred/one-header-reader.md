# Deferred: one-header-reader

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 2 | should-fix | An unindented second line for a key that holds a colon (`after: gone`, then `after: app:<item id>, r`) is written back by `with_item_header` as a bare line, so once an item with no `id:` is given one, the next read takes it as a new key and the wait is lost unrefused. Write each further unindented line back as its own `key: value` line | plugin/templates/jig/jig.py `with_item_header`, called by `staging resolve`, `item id`, `item split` and `item join` | The one round of should-fixes is spent; it needs a key given twice, a colon in the second value and no `id:` [seen] |
| 2 | should-fix | Words after a name in `after:` (`r # why`, `a; b`, `a and b`) are part of the name, so `staging resolve` finds no such staged file and lands without waiting; `staging check` reports the name. Refusing an entry that holds whitespace would close it | plugin/templates/jig/jig.py `after_names`, `cmd_staging` | The one round of should-fixes is spent, and a refusal of whitespace collides with the `roadmap-waits` spec, whose refs hold a space (`<Product> alpha/<scope>`) [seen] |
| 2 | optional | The refusal says "isn't on one line: write `a, b` on one line" for a one-line `source:` that opens a bracket and for a wrapped `source:`, which is no list | plugin/templates/jig/jig.py `split_values` | It refuses out loud and loses nothing; only the wording is off [seen] |
