---
id: 01MA26XHVMQZ9CSRXCTAJH7CEB
kind: spec
target: this
change: new
destination: .jig/project/specs/coordinator.md
source: the owner, a family's coordinator session, 2026-12-03 (staged as coordinator-subnode.md); the owner, 2026-12-17, with the hubnode
---
# coordinator: a persistent coordinator role for every family, run from the coordinator's own repo

Source: the owner, a family's coordinator session, 2026-12-03 (staged as coordinator-subnode.md)

Source: the owner, 2026-12-03, in a family's coordinator session, on the coordinator's second recommendation: "agree on the coordinator skill moving into jig, let's not make it one session that's persistent but rather spin up a subnode with fresh context when the coordinator is needed and load the skill there. Keep what worked, update what's missing." On the relay rule: "relay/send may get an update later". Reported from a fork of that session: "It seems excessive to me for only three repos to need two more to work together (a meta and a coordinator)", and "Agreed with settlements living in its own session in meta."

Source: the owner, 2026-12-17, in the hubnode's conversation: "Let's also update it from coordinating for only meta/para to coordinating for any family. That means it keeps it's meta/para abilities, but for jig it would be managing a poly family so they dont need to talk to each other as much, it's mostly coordinating with each one-on-one. How it coordinates should be relevant to the family. So if the family work is not done, then this will need to wait on it."

The owner, 2026-12-17: "it made sense to have it as a subnode of a meta when it was only for the [family]-family and [repo] holds the common data and roadmap. Now I'm rethinking the setup to ask what would work for every situation. In my mind, perhaps a single node for coordinating the coordinators, with each subnode being the coordinator for it's family."

The owner, 2026-12-17: "I think I agree it's a role, however I am considering having it be more persistent now, I often reverse decisions because of new developments so this is no different. I like the skill vs. a new name. However, having a subnode in each parent will visually get lost. I can either move those subs to their own section or I can set this up as a new session with the coordinator of coordinators as it's hubnode and each of it's subs being one-per-family which would make them easier to find visually. Each subnode would have to know in that role how to access it's family's repo, it's family's hubnodes, and it would have to know not to write code or edit repos, merely to help coordinate as the skill already implies."

The owner, 2026-12-17: "I think it needs its own folder, coordinator already has one so we'll make it that.", "Then persistence is easy, each family can have a folder in the coordinator project and that itself can sync across machines with git so it moves with the projects.", "I'd rather it message repos directly, we dont need records of the comms that will bloat up incrediblly fast. jig send isn't really used right now, send and relay are flawed and need work.", and "I'd have it offer me a card for each".

The owner, 2026-12-17: "I'd reduce that folder's responsibility as much as possible. The coordinator's last snapshot so it can pick up again, but each repo's state belongs to the repo for example: nothing should exist in two places or one can drift. Coordinators only write to their repo and their folder. One edit: I would like a coordinator to be able to replace me and my word when I've authorized it, so it can merge, push, make rulings, etc." The grant, push excluded, is `grant`.

Source: the owner, with a family's coordinator, 2026-12-17 to 2026-12-21: 01MACKZC3NV84ZZKKGC783FBS0 (what one finished run taught) and 01MACKZCV88GHFY9X4AJ1YYV9B (what it asks of this spec)

## Intent
Each family has a persistent coordinator, a jig role loaded by `/jig:coordinator`, that works for the family as the family's type needs. The coordinators run from one coordinator repo of their own: its hubnode coordinates the coordinators, and each subnode is one family's coordinator. A coordinator keeps only its last snapshot in its family's folder there, reads every repo's state from that repo, writes to nothing else, and messages the family's hubnodes directly. Under a live grant it gives the owner's word as `grant` allows. It builds after `families` and after `grant`.

## Done when
- [ ] `plugin/skills/coordinator/SKILL.md` exists and keeps what worked: positions collected blind; parts that trade against each other settled as one package, argued once; an objection changes a point only with a new fact or a shown harm to the product; facts snapshotted from each trunk first; one reply each, two rounds at most; each point tagged by what it rests on (the owner's words, agreement, or the coordinator's call), only the last argued; product, then project, then process; the owner's words quoted and dated.
- [ ] It adds what was missing: before any cross-repo update lands, each hubnode rehearses it in a throwaway copy with hooks on; before anything lands, each hubnode asks the owner everything it still needs in one turn (`/jig:decide`, Once asked) and reports the answers; a point resting on a question the owner holds is placed and left until the owner answers.
- [ ] The skill runs at two levels in the coordinator repo, one role at both. Its hubnode, as the coordinator of coordinators, takes a change that crosses families. Each subnode is one family's coordinator, kept for that family across changes. A family coordinator finds its family through `jig repos` and the family's head and members (`families`), finds each member's hubnode, and never writes code, edits a member repo or owns a roadmap.
- [ ] How it coordinates follows the family's `type` (`families`). In a mono family it keeps the meta/para abilities: its settlement is a staged `decisions` item in the head metarepo's `.jig/project/staging/`, which that hubnode resolves into decision records on the owner's word, each point's rulings citing the positions. In a poly family it works one-on-one with each member's hubnode, and each member's part lands in that member as its own staged item. In a meso family it works with the private head's hubnode alone, since a public runs no session.
- [ ] A family's folder in the coordinator repo, `families/<family>/`, holds only the coordinator's last snapshot: where it left off; each request in flight and who it waits on; each of its own rulings that members act on, replaced when corrected; each yes waiting on the owner, and in which member's session; topics the owner put on hold for this family; the open points with what each rests on. It is rewritten in place and never appended: before each message that sends a ruling, a request or a correction, and at each stop. When its context opens with a summary of its earlier turns, the coordinator rereads it before it replies, as at a start. It copies no repo's state: the skill reads each member's trunk, roadmap and board fresh at every start, and states no member's state from memory.
- [ ] The skill has a stage after the settlement, carrying it out, which the two-round limit doesn't bound. It covers, for each member, its steps, which hubnode asks the owner for what, and the order across members that keeps every trunk passing. In it:
  - The coordinator reads each member's proposal against what was agreed before it tells the hubnode the proposal lands with (a mono family's head, otherwise the member's own) that it is ready; a hubnode's report says where to look and is not the check. For a roadmap proposal: only that member's part changed, it names nothing unknown, nothing waits in a ring, and it merges onto that repo's trunk. Where two wait at once, it merges them together in a copy first.
  - It rehearses its own cross-repo instructions in throwaway copies of the family's repos, remotes removed and hooks on, before it sends them.
  - Before it tells members how to write a roadmap, config or record line, it reads the section of jig's rules that says how jig reads that line, and cites it.
  - Every request says: if you disagree, tell me instead of doing it; and tell me when the owner has answered.
  - A correction goes into the snapshot first, then to every hubnode that acted on the wrong ruling, saying what was wrong and what replaces it.
  - Each change closes with a report per member, read from the repos: pushed or not, what it still has open with the family's other repos, and what blocks what. The report goes to the owner in the conversation and isn't kept in the folder.
- [ ] For a change that crosses families, the coordinator repo's hubnode keeps the same kind of snapshot, `families/snapshot.md`, by the same rules. A coordinator messages its own hubnode at each stop, the end of a turn that changed its snapshot, and that message is what triggers the commit.
- [ ] When the owner asks what is open, the coordinator repo's hubnode shows one list of what waits on them across the families, read from each family's snapshot. Each is still answered where it was asked, except as a live grant allows.
- [ ] The skill says where the owner's standing instructions to coordinators go: those that hold for every family in the coordinator repo's `AGENTS.md`, and a topic on hold for one family in that family's snapshot.
- [ ] A coordinator writes only its own folder in the coordinator repo. It messages only the hubnodes it was introduced to (`/jig:introduce`), directly, by the host's session messaging. It keeps no record of the messages and uses neither `jig send` nor an edit of another repo. A message from it is never the owner's word, except under a live grant naming it (`grant`). When it needs a session started, it offers the owner one card per session.
- [ ] `plugin/skills/introduce/SKILL.md` exists. The owner runs `/jig:introduce @<session>…` in a hubnode or a coordinator, tagging each session it should talk with: the tag is the owner's pick of a live session, so nothing searches for one or guesses it. Each tagged session is told who introduced it and to wait for that session's messages. Each side keeps the other's session id per machine, beside the repos list (`jig repos` prints where), never in a repo. Run in a coordinator, one command can tag every hubnode of its family. Run in the coordinator repo's hubnode with a member's hubnode tagged, it introduces that hubnode to its family's coordinator only, and starts the coordinator where none runs: the owner's command is the word to start it, so no card is offered. Where the member has no live hubnode session, it says so and starts nothing. An archived or replaced session ends its introductions: the side that finds it so asks the owner to introduce again. The skill names the host's session tag in no rule or template.
- [ ] Under a live grant naming it, the skill acts as `grant` says: it verifies with `jig grant --status`, quotes the owner's grant line, rules and merges through each member's hubnode, and never pushes, releases or publishes. When the owner returns, it gives the summary `grant` defines.
- [ ] The hubnode skill, in any repo with a family name, sends a change whose Touches cross two or more of the family's repos to the family's coordinator. Where none is introduced, it asks the owner to run `/jig:introduce` tagging the family's coordinator, and where none runs, it offers the owner a card to start one.
- [ ] `docs/workflows.md` (or the page `jig reading-list` names for the skill) describes the role. `marketing/FEATURES.md` has a row for the coordinator and one for `/jig:introduce`, each written before its skill.

## Out of scope
- A relay rule for rulings the owner gives in another repo's session, and the repair of `jig send` and relay: the owner, 2026-12-17, "send and relay are flawed and need work". That work isn't in this spec.
- The grant itself, and push, release and publish: `grant`.
- The family shape and its config keys: `families`. What a mono family's head holds: `meta-para-shape`.
- Setting up the coordinator repo and moving the separate `coordinate` plugin's content into it: the owner's, outside jig.

## Touches
- `plugin/skills/coordinator/SKILL.md` (new), `plugin/skills/introduce/SKILL.md` (new), `plugin/skills/hubnode/SKILL.md` (when to send a change to the coordinator), `plugin/skills/subnode/SKILL.md` (the coordinator as a subnode with no job)
- `plugin/skills/help/SKILL.md` and `docs/commands.md` (`/jig:introduce` among the owner-only commands)
- `docs/workflows.md`, `docs/metarepos.md` (a mono family's settlement), `marketing/FEATURES.md`
- `plugin/templates/jig/jig.py`: `cmd_repos` prints one line, `introductions: <dir>/introductions.json`, beside the repos list; `tests/smoke.sh` (`repos`: that line; `staging`, `help`: `introduce` among the owner-only skills).
- `plugin/templates/jig/process/rules/rules-jobs.md` (Nodes) and `rules-workflow.md` (Workflow): one sentence each, a family's coordinator as a subnode with no job that works in the trunk checkout, in its family's folder only.
- Process homes (`rules-docs.md`, Homes): the procedure goes in the skills above; the rules carry only the subnode exception, and `jig.py` only the path `jig repos` prints.

## Alternatives considered
- A fresh subnode of the metarepo's hubnode per change (this spec's 2026-12-03 shape): reversed by the owner, 2026-12-17, "I am considering having it be more persistent now", and it was only for a meta and its paras. [seen]
- A new node type beside hub, sub and stub ("pub or club"): rejected by the owner, "I think I agree it's a role ... I like the skill vs. a new name". [seen]
- A coordinator subnode inside each family's hubnode: rejected by the owner, "having a subnode in each parent will visually get lost". [seen]
- A log of the coordinator's messages in its folder: rejected by the owner, "we dont need records of the comms". [seen]
- `/jig:introduce <family>`, naming the family rather than tagging a session: set aside by the owner, 2026-12-17, "Why don't I tag them like /introduce @[repo] or @[repo]". [seen]
- A coordinator that finds a hubnode's session by searching the host's sessions: replaced by the owner's introduction, 2026-12-17, "the connection from a hubnode to it's coordinator subnode should be a connection I start". [seen]
- Keep the separate `coordinate` plugin: rejected by the owner, 2026-12-03, "moving into jig". [seen]

## Decisions
- The owner, 2026-12-17, reverses the 2026-12-03 "let's not make it one session that's persistent": "I am considering having it be more persistent now, I often reverse decisions because of new developments so this is no different." Persistence lives in files: "Then persistence is easy, each family can have a folder in the coordinator project".
- The owner, 2026-12-17, reverses the 2026-12-03 settlement home for every family but mono. The 2026-12-03 "settlements living in its own session in meta" holds only where there is a meta. In a poly or meso family each member's part lands in that member: "each repo's state belongs to the repo".
- Still in force from 2026-12-03: the skill moves into jig; positions blind, one package, two rounds; the rehearsal and the one card per hubnode; "relay/send may get an update later". The fork's "excessive ... two more [repos]" still holds per family: the one coordinator repo serves every family.
- The owner, 2026-12-17: "You know what, the connection from a hubnode to it's coordinator subnode should be a connection I start like I do for /stage `repo-target`, I could /introduce `coordinator subnode identifier`." Then: "Why don't I tag them like /introduce @[repo] or @[repo]". On tagging outside this host: "Thats okay, jig could tag in most other tools too, so I think it'll translate naturally." And: "Write it in!"
- Interpreted: an introduction is a record of who to talk to, not of what was said, so it keeps "we dont need records of the comms". It is per machine because session ids are local and private.
- Renamed from `coordinator-subnode` to `coordinator`: it is no longer only a subnode, and its id is kept.
- Interpreted: the skill is `/jig:coordinator`, a role's noun like `/jig:drafter`, in place of the separate plugin's `/coordinate`. The owner chose "the skill", not its name.
- Answered: who commits a family's folder. (1, recommended) The family coordinator writes its snapshot in the coordinator repo's trunk checkout, in its own folder only. The coordinator repo's hubnode commits the family folders on trunk, and they sync across machines when the owner pushes. (2) Each family coordinator commits its folder on its own branch, `coordinator/<family>`, as node messages ride `jig/messages/<node>`. Recommended because the hubnode already owns trunk and the owner pushes, so (1) needs no new branch or merge. It does need the subnode rule's one exception: a family coordinator works in the trunk checkout, in its folder only. The owner, 2026-12-17, taking each recommended option (1): "Take all four".
- Interpreted: a family coordinator is a subnode with no job, as a drafter from files is. It lives across changes rather than one step, which the subnode skill states as the coordinator's exception.
- Interpreted: "a card for each" means one card for each session the coordinator needs started, since the host refuses to start a session on a turn another session's message began.
- Interpreted: in a meso family the coordinator talks to the private head's hubnode alone, since by `rules-export.md` (from `families`) a public runs no session.
- Interpreted: "`jig repos` prints where" the introductions are kept: `jig repos` prints its list's path only when the list is empty, so its listing gains one line, `introductions: <dir>/introductions.json`, beside the repos list. Rejected: no `jig.py` change, leaving the skill to guess the folder. The hubnode, 2026-12-18, accepted this reading.
- Answered: a coordinator repo whose remote anyone can read writes every repo outside a family as its token, by the privacy rule (`rules-workflow.md`, What a push may hold). It gets no exemption. The owner, 2026-12-18: "yes".
- Answered: which of the finished run's proposals to take. The owner, 2026-12-21, on the hubnode's picks: "yes, work with the coordinator to update the spec, it's the only node with experience doing it". That coordinator corrected the wording the same day.
- Persistence is what is on disk before it is needed. The owner, 2026-12-18: "a new session isn't the answer it's persistence from files", and "there's no clean handoff moment, we can use rules instead to rely on the latest information in the architecture or a report from the hubnode each sub is managing or something like that".
- A coordinator has no end; each change does. The owner, 2026-12-18: "I picture these being more persistent but only talked to when needed". And on each change closing while the coordinator carries on: "right but it passed multiple compactions anyway so the engineering problem is around persistence".
- It owns no roadmap. The owner, 2026-12-18: "All you really need to know is that you do not own any roadmaps, you just coordinate."
- The one list of what waits on the owner. The owner, 2026-12-17: "The hubnode coordinates between those hubs and me."
- `/jig:introduce` also starts a family's coordinator. The owner, 2026-12-18: "I will come here and type an `"/introduce` @reponame" which will initiate the connection and be the command to start a subnode". Interpreted: the tag is the repo's live hubnode session, as in "Why don't I tag them".
- Interpreted: the coordinator repo's hubnode commits the family folders at each coordinator stop, so a bad rewrite can be undone.
- Interpreted: the coordinator repo's hubnode keeps a snapshot too, for a change that crosses families, resting on the owner's "a new session isn't the answer it's persistence from files".
- Interpreted: "one card per hubnode" is each hubnode asking everything it still needs in one turn, since the owner ruled that `/jig:decide` draws a card only when the owner calls it.
- Interpreted: whether a family's coordinator runs is told from the introductions file: an answer from the session named there means it runs, and a refused message or a gone session means none does. With no entry, a family with no folder has never had one, and where the folder exists the owner is asked.
- Interpreted: the coordinator repo's hubnode writes that repo's `AGENTS.md`, since a coordinator writes only its own folder.
- Interpreted: a coordinator `/jig:introduce` starts takes the starting session's model and effort, since no role setting covers it.
- Not taken: a commit at each write of the snapshot, since a file on disk survives a compaction. Nor checking scripts kept in the family's folder: the owner, 2026-12-17, "I'd reduce that folder's responsibility as much as possible", and what was agreed is in the settlement, so a check is rebuilt from there.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
