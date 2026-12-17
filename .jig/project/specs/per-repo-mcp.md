---
id: 01MA26XHVWGDJ0YJB4475F4X9S
kind: spec
target: this
change: new
destination: .jig/project/specs/per-repo-mcp.md
source: the owner, a chat session, 2026-12-09 (staged as per-repo-mcp.md)
---
# per-repo-mcp: jig sets up each repo's own scoped tool servers, with no credential in a committed URL

Source: the owner, a chat session, 2026-12-09 (staged as per-repo-mcp.md)

Source: the owner, 2026-12-09, in a chat: "So [another of the owner's repos] still handles licensing, telemetry, and hosting/deployment. Jig handles MCP setup per-repo which it could use in conjunction with [it] (or without)." And: "secrets: agreed we should use env-var expansion and check urls for tokens". And: "I see, then we'll keep [that repo] and wont rely on connectors. They're a security risk anyway."

## Intent
A repo's agents reach only the tool servers that repo declares, each scoped to that repo's non-production resources, and no committed server URL carries a credential.

## Done when
- [ ] The hook refuses a commit that adds a URL carrying a credential to a repo's tool-server file (a token in the query, userinfo in the URL), naming the line and saying to use `${VAR}` expansion (smoke).
- [ ] `/jig:init` and `/jig:update` offer the repo a tool-server file listing only the servers its declared release type and database use, each pointing at the non-production resource, and a deny list for the tools that delete or overwrite; the plugin's skill writes both, and nothing in `plugin/templates/jig/` or the rules names a host's files.
- [ ] `marketing/FEATURES.md` has a row for it, before the code.

## Out of scope
- Licensing, telemetry, hosting and deployment: the owner gave them to another repo of the owner's.
- Production access: through the host's read-only connectors, the owner's own setting.

## Touches
- `plugin/templates/jig/jig.py` (the hook's credential check)
- `plugin/skills/init/SKILL.md`, `plugin/skills/update/SKILL.md`
- `tests/smoke.sh`, `marketing/FEATURES.md`

## Decisions
- Interpreted: the file names a host uses (`.mcp.json`, a settings file's deny list) are written by the plugin's skills only, since AGENTS.md keeps anything host-specific out of `plugin/templates/jig/` and the rules; the credential check reads any file the repo lists as its tool-server file.
- Interpreted, unanswered (the owner's): when to build it. (1, recommended) after 1.0.0, on No phase: it is new, its foundations are unchecked (whether a repo session also loads the host's chat connectors, whether deny lists take wildcards, which services scope to one resource), and the owner tied that other repo's use to the public/private pairs first; (2) in 1.0.0. Because 1.0.0 is a release that sheds code, and this adds a feature on unverified ground.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
