# Deferred: bug-drafter-questions

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | The CHANGELOG line says Is it open? "drops" a question the repo answers; it reads the answer and acts on it, and drops only one whose answer changes nothing | `CHANGELOG.md` Unreleased, Changed | Wording only; the skill text is right. The hubnode's ruling was to defer it as a row; the 0.20.0 retro settles it. [seen] |
| 1 | optional | reading-list matches a record's page in either form (`same_page`); `jig decision --page` compares the path exactly, so after a page moves to its folder form the two disagree | `plugin/templates/jig/jig.py` `decisions_on_page` | Pre-existing, in another command; reading-list's way is the one `rules-decisions.md` (Peers) states, so the hole is `decision --page`'s. [seen] |
| 2 | optional | stage's feature-request path and `rules-staging.md` say a spec lists under Decisions "each thing it filled in that the request didn't say, starting `Interpreted:`", which a hubnode could read as marking a fact read from a page or record `Interpreted:`, against step 7's "never" | `plugin/skills/stage/SKILL.md` (feature request), `plugin/templates/jig/process/rules/rules-staging.md` | Outside this job's Touches; read carefully the two agree ("filled in" is what the drafter chose, a read fact isn't chosen), and the fix is one phrase, "that neither the request nor the repo answers", in both. [seen] |
| 2 | optional | The round-1 row for the CHANGELOG wording gave a reason the ruling didn't state ("deferred to the release's notes") | `.jig/process/deferred/bug-drafter-questions.md` | Taken in place: the row now states the ruling as given, deferred as a row, settled by the 0.20.0 retro. Kept as a row because the hubnode ruled both round-2 optionals deferred. [seen] |
