---
staged: true
target: jig
kind: spec
change: new
destination: .jig/project/specs/several-pairs.md
source: jig hubnode session / 2026-12-14 / the owner
after: pairs.md
status: staged
---

# several-pairs: a repo may be on several pairs

Source: the owner, 2026-12-14, in jig's hubnode session: "It's also possible we have multiple public/privates with one root public or private, so \"pair\" doesn't really capture that relationship either, it captures the common case: a pair". On holding it: "Yes this is the shape I want, go".

## Intent
A private half may publish several public halves, and several private halves may feed one public half. Each link is still one pair. `pair` in the config becomes a list, and the export, its scan, its build and `jig pair check` run once per pair.

Interpreted: unspecced until a repo needs a second pair; pairs builds one pair per repo.
