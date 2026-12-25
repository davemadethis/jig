---
id: 01MA26XHW5A7YTMH7F4RTXJNJ2
target: jig
kind: feature-request
change: new
destination: a fix in `schema_setup` (plugin/templates/jig/jig.py)
source: the owner, jig hubnode session, 2026-12-16 (the v0.22.0 retro)
---

The owner, 2026-12-16, in the v0.22.0 retro: "dev-database-only: stage the IP fix"

The finding, dev-database-only's review round 2, optional: a failed `jig schema setup` can still print the database's IP address, which libpq writes in parentheses after the host. Only the host name is hidden, against the spec's Done when "prints neither the URL nor its host". Where: `schema_setup`'s `failed()` in `plugin/templates/jig/jig.py`. The review's reason for deferring it: the fix round was spent, it is the development database's address, not a production credential, and libpq's format wasn't probed [assumed].

The request names no roadmap scope.
