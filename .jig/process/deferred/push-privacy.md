# Deferred: push-privacy

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | A rewritten commit's short hash, alone in a file, is left as it was | `rewrite_unpushed` in `plugin/templates/jig/jig.py` | A short hash in a file may be any hex text; the full hash is replaced [seen] |
| 2 | optional | A config.json that already broke a rule stops a rewrite of another line in it | `check_rewrite` in `plugin/templates/jig/jig.py` | The one-push permit and fixing the config both get past it [seen] |
| 2 | optional | An old refusal that quotes the replaced text counts as new, so it stops the rewrite | `check_rewrite` in `plugin/templates/jig/jig.py` | It stops too much, never too little [seen] |
| 2 | optional | A waiting report with an old file name still puts the repo's name in a spec's Source line | `provenance` in `plugin/templates/jig/jig.py` | The push check refuses it, and new reports carry no name [seen] |
| 3 | optional | A permit isn't spent when the remote's branch is deleted and pushed again, or by a push of only a tag | `push_arrived` in `plugin/templates/jig/jig.py` | The same commits were already sent, so no new text gets out [seen] |
| 3 | optional | `--apply` takes 72 s with 20 unpushed tags on the rewritten commits | `check_rewrite` in `plugin/templates/jig/jig.py` | It finishes and is right; many unpushed tags at once are rare [assumed] |
| 3 | optional | A marked word whose web address has no account passes | `privacy_terms` in `plugin/templates/jig/jig.py` | The spec's rule asks for an account [seen] |
| 3 | optional | A web pointer into jig's records is replaced from "jig" on, and reads badly | `privacy_terms` in `plugin/templates/jig/jig.py` | The private part is gone, and `--replace` takes other wording [seen] |
| 4 | optional | A JSON file on a commit with no jig is not tested as JSON, so a `--replace` can break it | `check_rewrite` in `plugin/templates/jig/jig.py` | The owner sees the change first, the file is named as unchecked, and the usual wording can't break JSON [seen] |
| 4 | optional | A push by commit id names the wrong branch for an unchecked file | `check_rewrite` in `plugin/templates/jig/jig.py` | Only the label is wrong; the rewrite is right [seen] |
| 4 | optional | A short session id loses the word "session" beside it: "in [id] we" | `privacy_terms` in `plugin/templates/jig/jig.py` | The private part is gone [seen] |
