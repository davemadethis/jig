# one-way: each job jig does, done one way

Source: jig hubnode session / 2026-12-14 / the owner (staged as one-way.md)

Source: the owner, 2026-12-14, in jig's hubnode session: "Perhaps we should add a refactoring step as the final step before 1.0.0 release and use this as a prime example of how multiple systems were refactored to one better one." On where it goes: "Last step in build". Earlier, on links: "we can even use this as an example of how one small part of jig shrunk and got cleaner, a pattern to repeat for other functions".
Scope: 1.0.0/build

## Intent
Once trim and jig-modules are done, every job jig does in more than one place is done in one: one reader of each fact, the other places filters on it, each fact stated once, and lists a model fills and the owner approves in place of code that works out variants. The handoff gives line counts before and after.

Interpreted: the pattern is the links spec's (`links.md`, 1.0.0/build), its worked example. List every reader of one fact, keep one, make the rest filters on it, state the fact once, and count lines before and after.
Interpreted: the candidates known so far are the name searches (scrubbing, privacy, staged and spec lookups), D23's statement splitting, and D19's search. The sweep inventories them by system, and the owner answers each one before anything is rebuilt.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
