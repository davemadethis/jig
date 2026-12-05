# Deferred: bug-drafter-questions

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | The CHANGELOG line says Is it open? "drops" a question the repo answers; it reads the answer and acts on it, and drops only one whose answer changes nothing | `CHANGELOG.md` Unreleased, Changed | Wording only; the skill text is right, and the hubnode deferred it to the release's notes. [seen] |
| 1 | optional | reading-list matches a record's page in either form (`same_page`); `jig decision --page` compares the path exactly, so after a page moves to its folder form the two disagree | `plugin/templates/jig/jig.py` `decisions_on_page` | Pre-existing, in another command; reading-list's way is the one `rules-decisions.md` (Peers) states, so the hole is `decision --page`'s. [seen] |
