---
id: 01MA26XHW46JN2TS5XAX85GBNW
target: jig
kind: spec
change: new
destination: .jig/project/specs/one-way.md
source: jig hubnode session / 2026-12-14 / the owner
---

# one-way: each job jig does, done one way

Build after `skills-point-only`

Source: the owner, 2026-12-14, in jig's hubnode session: "Perhaps we should add a refactoring step as the final step before 1.0.0 release and use this as a prime example of how multiple systems were refactored to one better one." On where it goes: "Last step in build". Earlier, on links: "we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions".

Source: the owner, 2026-12-16, in jig's hubnode session, after privacy-tokens took five reviews to route every repo name through one function: "I wish we had one function that wrote repo names that was called in all those places. This would've been 100x easier." Then: "That refactor belongs in the trim spec or adjacent to it. This spec would focus on identifying the minimum set of functions necessary for jig and would rewrite them to call each other instead of repeating jobs."

## Intent
Once trim and jig-modules are done, jig is the minimum set of functions it needs, each calling the others instead of repeating a job, and every job jig does in more than one place is done in one: one reader of each fact, the other places filters on it, each fact stated once, and lists a model fills and the owner approves in place of code that works out variants. The handoff gives line counts before and after.

Interpreted: the pattern is the links spec's (`links.md`, 1.0.0/build), its worked example. List every reader of one fact, keep one, make the rest filters on it, state the fact once, and count lines before and after.
Interpreted: the candidates known so far are the name searches (scrubbing, privacy, staged and spec lookups), D23's statement splitting, D19's search, and repo names: one entry point hands out another repo's name, written as the family calls for (token or plain), and every writer gets it there, so no f-string can write a plain name by hand. The sweep inventories them by system, and the owner answers each one before anything is rebuilt.

More candidates, from the 2026-12-17 feedback run's bug-one-judge spec, which fixes each pair's instance and leaves the sweep here: who may push a `jig/messages/` branch (the end-message sender and the push hook); what may land on a metarepo's trunk outside a merge (the commit hook and the push and release check); what a push is judged on; a spec's state from its notes (`n.landed and not n.partial`, written in six places); one reader of a staged decisions file for `new` and `update`; and the hook comment "Keep in step" in `meta_problems`.

More, from the systems map jig-modules follows: files several systems write (the config, the roadmap, the job list, the systems map, a repo's token) each get one writer, and `AUTO_MERGE` and `GENRES` stop being changed while jig runs.

The owner, 2026-12-16, asked: "how can we make sure jig doesn't allow us to build another piece of software like this", and kept the answers that land here: "Keep change 2", "Keep change 3".
- The one entry point for repo names is a type: a `RepoName` whose `__str__` raises, its only exits `repo_ref(name, where)` (the token or the plain name, as the family calls for) and `.plain("<reason>")` (the plain name on purpose, its reason written at the call). An f-string or a `+` that writes one by hand fails the first time a test reaches it (`rules-code.md`'s rule on values with a writing rule, from standards-rulesets).
- Each fact the sweep finds with a rule for how it is written (another repo's name, an item's id, a path's layout) ends with one owning system: its code is the only writer, and its page's body names the writer (`rules-systems.md`, from requirement-sources). The page states it as an Invariant once the check step jig-modules adds holds it.
