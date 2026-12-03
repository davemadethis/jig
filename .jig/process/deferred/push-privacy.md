# Deferred: push-privacy

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | A rewritten commit's short hash, alone in a file, is left as it was | `rewrite_unpushed` in `plugin/templates/jig/jig.py` | A short hash in a file may be any hex text; the full hash is replaced [seen] |
| 2 | optional | A config.json that already broke a rule stops a rewrite of another line in it | `check_rewrite` in `plugin/templates/jig/jig.py` | The one-push permit and fixing the config both get past it [seen] |
| 2 | optional | An old refusal that quotes the replaced text counts as new, so it stops the rewrite | `check_rewrite` in `plugin/templates/jig/jig.py` | It stops too much, never too little [seen] |
| 2 | optional | A waiting report with an old file name still puts the repo's name in a spec's Source line | `provenance` in `plugin/templates/jig/jig.py` | The push check refuses it, and new reports carry no name [seen] |
