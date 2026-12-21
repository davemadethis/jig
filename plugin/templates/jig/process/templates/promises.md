# Promises

<What this product promises: to its users, and to its code. Each entry is one line: its id, the
promise, `Why:`, `Held by:` and `Since:` (the day it was made); a dependency's is its id, the
dependency and `Why:`, its section naming the holder. These lists barely change, and a change to
one is the owner's, asked before it is made. A spec names the entries it rests on on its
`Rests on:` line; a blocking review finding names the entry or the spec line it breaks.>

## Users

<Who the product is for, and who it is not for. Held by the owner's word.>

- U1 <who it is for, or not for>. Why: <why>. Held by: the owner's word. Since: <date>.

## Principles

<Each with what it rules out, which review holds a change to.>

- P1 <the principle>; rules out <what>. Why: <why>. Held by: review. Since: <date>.

## Hard rules

<Promises to the code. Held by a named test, a named step of the repo's check script, or the hook.>

- H1 <the rule>. Why: <why>. Held by: test `<test_name>`. Since: <date>.

## Invariants

<Load-bearing facts, grouped under a heading per system the systems map names; a system's page
points to its entries (`promises.md` I1). Ids are the repo's, so a pointer survives a regrouping.
Held by a named test, a named step of the check script, or the hook.>

### <system>

- I1 <the fact>. Why: <why>. Held by: step `<check step>`. Since: <date>.

## Dependencies

<The approved dependencies builds start from. A build adds none that isn't here without the
owner's word, which adds its line.>

Held by: step `<check step>`, which reads the lockfile.

- K1 <dependency>. Why: <why>.
