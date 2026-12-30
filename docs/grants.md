# Grants

You can lend your word to one node for a while, so merges and rulings don't stop on you. Type
`/jig:grant` with one bound: `--for 4h` (minutes, hours or days), `--until <ISO time>`,
`--wave <phase>/<scope>` (until each spec of that wave has ended) or `--scope <phase>/<scope>`
(until every entry of that scope is done). `--holder <node>` names who holds it, the hubnode by
default, and `--repos <repo>…` the repos it covers, this one by default. Your typed line starts one: the skill runs `python3 .jig/jig.py grant` itself, before the model reads anything,
and a plugin hook refuses the model's own try. Asked in plain words, the session puts
the exact `/jig:grant` line on a run card: its play button fills your reply box, and your send of
the line is the grant.

## What it covers

jig commits `.jig/project/grant.json` on trunk with your line, the holder, the bound and each
covered repo's trunk commit as the checkpoint. Whether it is live is worked out from its recorded end, the clock, and the wave's specs or the scope's state on trunk, never from what a session says. `python3 .jig/jig.py grant --status` shows it from any covered repo, and `--end` ends
it at once. Inside it, the holder decides, rules, commits, merges and starts and stops nodes as
you would. Its rulings read `The holder <node>, <date>, under grant <id>`, and its commits carry
`Grant: <id>`, which the commit hook refuses once the grant has ended. It never pushes, releases,
publishes or changes the config. When you come back, the holder runs `python3 .jig/jig.py grant
--review` and gives you a short summary: what it did, what waits on you, and the decisions to
review and the items left open, which your next `/jig:decide` draws. The rules are `.jig/process/rules/rules-workflow.md`, Grant.
