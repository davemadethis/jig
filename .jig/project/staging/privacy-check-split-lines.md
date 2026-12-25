---
id: 01MA26XHW573WCVR3N9M56GE5G
target: jig
kind: feature-request
change: new
destination: a fix in the commit hook's privacy check (plugin/templates/jig/jig.py)
source: the owner, jig hubnode session, 2026-12-16 (the v0.22.0 retro)
---

The owner, 2026-12-16, in the v0.22.0 retro: "pairs: stage the added-lines gap"

The finding, pairs' review round 3, optional (o3): the privacy check joins only the lines a commit adds, so a phrase finished by an unchanged neighbouring line isn't seen. Where: `privacy_scan` in `plugin/templates/jig/jig.py`. The review's reason for deferring it: it reaches only a repo with a public remote whose private phrase spans a changed and an unchanged line, and the export reads whole files [seen].

Interpreted (the hubnode): since privacy-tokens there is no private-words list; the check looks for the owner's identity (name, email, home folders, machine username, session ids) and other repos' names. The gap stays for a term of more than one word, such as a full name, split between an added line and an unchanged one [assumed: the joining code wasn't traced].

The request names no roadmap scope.
