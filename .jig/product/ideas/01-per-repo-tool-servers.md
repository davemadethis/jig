# 01. Should jig set up each repo's own tool servers, scoped and with no credential in a committed URL?

- **Date:** 2026-12-23
- **Status:** open
- **Touches:** docs/hooks.md

## Question

Should a repo's agents reach only the tool servers that repo declares, each scoped to its non-production resources, with no committed server URL carrying a credential? The owner, 2026-12-09: "Jig handles MCP setup per-repo", and "secrets: agreed we should use env-var expansion and check urls for tokens". Three things are unchecked: whether a repo session also loads the host's chat connectors, whether a host's deny lists take wildcards, and which services scope to one resource.

## What leans on it

Nothing yet. A spec would add a hook check refusing a committed tool-server URL with a credential in it, and have `/jig:init` and `/jig:update` offer a tool-server file and a deny list, written by the plugin's skills only, since nothing host-specific goes in the templates or the rules.

## How it's settled

The owner's word on whether and when to build it, once those three things are read from the hosts' own docs.
