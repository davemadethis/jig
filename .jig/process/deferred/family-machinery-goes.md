# Deferred: family-machinery-goes

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 3 | optional | In a section's move, step 2 misses rarer citations: a cites row whose heading holds a `"`, a sub-heading whose name also stands earlier on the page, `§ Fonts, Colors`, `§ Fonts / § Colors`, `§ "Colors"`, and `§ 2.1` for `2.1 Tints` | `plugin/templates/jig/jig.py`, `cites_moved` | None is the form `rules-docs.md` gives, `<page> § <heading>`; `moves-by-hand` takes the command's cross-repo half away [assumed] |
| 4 | optional | In a page committed with CRLF, a citation of the page alone, then a blank line and a heading named as the moved section, is listed | `plugin/templates/jig/jig.py`, `cites_moved` | One extra line for a person to read, and only where CRLF is in git; `\r` in the split fixes it [seen] |
