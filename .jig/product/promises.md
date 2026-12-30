# Promises

What this product promises. A change to an entry is the owner's, asked before it is made.

## Users

## Principles

## Hard rules

## Invariants

### commands

- I1 In `src/jig/`, each function on the `FACTS` list in `scripts/build_jig.py` is called only from the file listed as its owner, and a fact leaves that list only on the owner's word. Why: each of these facts is written one way, by the part that owns it, and a session could otherwise drop a check to get past it. Held by: step `scripts/build_jig.py --check`. Since: 2026-12-29.

## Dependencies
