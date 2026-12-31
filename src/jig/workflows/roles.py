"""The roles, their settings, and each workflow's steps."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from jig.base.paths import EXPORT
from jig.base.git import die, main_root
from jig.base.files import read_text
from jig.board.board import Board
from jig.items.specs import spec_section

# Who does each step. Every session is a node: the hubnode (the owner's) or a subnode, which
# takes one role on one job. Settings are numbers the tool maps to its own models and efforts:
# tier 1 is the tool's best model, a higher number a lesser one; effort 0 is its highest, each
# number up one level lower. Effort 0 is left unused so a repo can raise any role. Overridden
# per repo by config.json's "roles", each with a reason, never per task: a model would be
# choosing its own budget. "session" is where the role runs, as README's drawing says it.
# A role is named for who takes it, a step for what is done: the drafter takes spec, the
# investigator investigate, and so on.
ROLES = {
    "drafter":      {"session": "new session", "tier": 2, "effort": 2, "steps": ["spec", "group", "sort"]},
    # Before any diff exists; it ends with the spec for what it found.
    "investigator": {"session": "new session", "tier": 2, "effort": 1, "steps": ["investigate"],
                     "then": "the spec for what it found"},
    # One session keeps the build through every fix, sync and the job's first Bug, to its handoff.
    "worker":       {"session": "one session, to its handoff", "tier": 2, "effort": 3, "steps": ["work", "handoff", "fix", "sync"]},
    # Always a fresh context: a reviewer who saw the build judges what it meant, not what it did.
    # A draft's read is a review too: a fresh context judging what was written against its sources.
    "reviewer":     {"session": "fresh context", "tier": 2, "effort": 2, "steps": ["review-work", "review-change", "read"], "fresh": True},
    # Fixed commands: the complete suite (before a release too), its trace, a survey.
    "checker":      {"session": "new session", "tier": 3, "effort": 4, "steps": ["check", "trace", "survey"]},
    # A private repo's export (rules-export.md): a fresh reader of the public diff, in a detached
    # worktree of the release tag. Tier and effort are the reviewer's: it reads closely and decides
    # nothing alone.
    "publisher":    {"session": "new session", "tier": 2, "effort": 2, "steps": ["export"]},
}
# The hubnode's steps are no role's: it runs at the owner's settings, which should be at least
# HUBNODE_FLOOR, ranked tier first, then effort. `jig roles --from` says so when the hubnode's
# own settings, which it maps from the tiers map, rank lower; jig can't see a session's model.
HUBNODE_STEPS = ["plan", "assign", "gate", "merge", "release", "push", "publish"]
HUBNODE_FLOOR = {"tier": 2, "effort": 1}
# Who gives the word for a merge (rules-workflow.md, Fixed); push, release and publish are the owner's alone.
MERGE_WORD = "the owner's word or a live grant's"
# A workflow is its steps with the link before each: "→" goes to a session that already
# exists (the same one, the hubnode, the job's worker); "⇢" starts a new one,
# or a reviewer's fresh context. A capitalized step is a nested workflow; "a + b" is two steps one session takes in turn;
# "a | b" is whichever one the work needs.
FLOWS = {
    "Job": {"steps": "spec ⇢ work ⇢ review-work → handoff → gate → merge",
            "trigger": "`jig open`", "controls": f"merge only on {MERGE_WORD}"},
    "Fix": {"steps": "work ⇢ review-change → handoff",
            "trigger": "a review with blocking findings",
            "controls": "three strikes: a worker's third blocking review starts Bug"},
    "Sync": {"steps": "work ⇢ review-change → handoff",
             "trigger": "a sync with a hand-resolved conflict", "controls": "a clean sync needs nothing"},
    "Bug": {"steps": "investigate → spec ⇢ Job",
            "trigger": "a worker's third blocking review, a feedback group, or the owner's `/jig:investigator`",
            "controls": "in a job, at a third strike the worker starts the first and builds its fix, one round; a second only on "
                        "the owner's go, the investigator's one fix round, then a new worker; "
                        "never on a session's own reading that something is broken"},
    # The drafter sorts each group as it groups: an obvious flaw, its cause seen, skips investigate.
    "Feedback": {"steps": "group + sort ⇢ investigate + spec ⇢ Job",
                 "trigger": "staged feedback, in the jig repo",
                 "controls": "one investigate + spec per root cause; an obvious flaw skips investigate, into an unopened spec or the round's fix spec"},
    # A job that writes a spec and builds nothing: no code for a review or a test to judge, so a
    # fresh reader checks the draft against its sources, and it merges with no note, gate or check.
    "Draft": {"steps": "spec | group | investigate ⇢ read → merge", "trigger": "`jig open --draft`",
              "controls": f"merge only on {MERGE_WORD}, after `jig reviewed` records the read at the branch's tip"},
    "Batch": {"steps": "merge ⇢ check → trace", "trigger": "any merge since the last complete check",
              "controls": "one check on trunk for every merge it owes; a failure is traced to its merge, then Fix on that job"},
    # Every session the wave's Jobs need starts at assign, so each later step goes to one that exists.
    "Wave": {"steps": "plan → assign ⇢ Jobs → Batch", "trigger": "the owner's yes on a rig wave, or a live grant's holder's",
             "controls": "one scope at most; its sessions start on that word; one batch check"},
    "Release": {"steps": "check → release → push → publish", "trigger": "the owner's word",
                "controls": "refused until a complete check ran everything; push and publish only on the owner's word, never a grant's"},
    "Survey": {"steps": "survey ⇢ spec ⇢ Jobs", "trigger": "`/jig:survey`, `/jig:adopt`, `/jig:update`",
               "controls": ""},
    "Redocument": {"steps": "spec ⇢ Jobs ⇢ Batch ⇢ Job", "trigger": "`/jig:adopt`",
                   "controls": "the spec is the remap; the last job is the cleanup"},
}
# Whatever the config says. Everything else the hubnode may propose to change, with a reason,
# and applies only on the owner's yes.
FIXED_RULES = [f"{MERGE_WORD} before merge, the owner's alone before push, release and publish",
               "a fresh context for every review",
               "a complete check before a release, in a repo with a check.sh"]
# A worker's blocking reviews (strikes), its first review-work counted, before Bug runs and the
# next review is refused: the owner counts failures, not the fix rounds between them.
STRIKES = 3

# A private repo's release when it exports: the publisher exports between the tag and any push,
# and the owner reads the export first (rules-export.md).
EXPORT_RELEASE = "check → release ⇢ export → push → publish"


def flows_for(exports: bool = False) -> dict:
    """The workflows as a repo runs them: a private repo that exports holds the export in Release."""
    if not exports:
        return FLOWS
    return {**FLOWS, "Release": {**FLOWS["Release"], "steps": EXPORT_RELEASE}}


def flow_steps(flow: str, exports: bool = False) -> list[tuple[str, str]]:
    """FLOW's steps in order, each with the link that leads to it ("" for the first)."""
    parts = re.split(r"\s+(→|⇢)\s+", flows_for(exports)[flow]["steps"])
    return [("", parts[0])] + list(zip(parts[1::2], parts[2::2]))


def step_owner(step: str) -> str:
    """The node or role that does STEP; "" for a nested workflow (Job, Jobs, Batch)."""
    if step in HUBNODE_STEPS:
        return "hubnode"
    for role, r in ROLES.items():
        if step in r["steps"]:
            return role
    return ""


def role_overrides(config: dict) -> tuple[str, dict, list[str]]:
    """The config's overrides as (key, {role: entry}, problems): `roles` only, an old role's
    key read as its new name. Both names for one role is refused: which one stands is unsaid."""
    over = config.get("roles") or {}
    if not isinstance(over, dict):
        return "roles", {}, ['roles: must map role names to {"tier": N, "effort": N, "reason": "..."}']
    out, bad = {}, []
    for k, v in over.items():
        new = k
        out[new] = v
    return "roles", out, bad


def role_settings(config: dict) -> tuple[dict, list[str]]:
    """Each role's tier and effort in effect, and every way the override breaks the rules. Work
    is judged against the spec it builds from; review needs a model at least as good as the one
    whose work it judges (its effort is the owner's call); a bug investigation writes a spec, so
    it gets at least the spec's budget. A `roles` entry says why it departs from the default."""
    roles = {k: {"tier": v["tier"], "effort": v["effort"]} for k, v in ROLES.items()}
    key, over, bad = role_overrides(config)
    for role, vals in over.items():
        if role not in roles:
            bad.append(f"{key}.{role}: no such role; the roles are {', '.join(roles)}")
            continue
        if not isinstance(vals, dict):
            bad.append(f"{key}.{role}: must be {{\"tier\": N, \"effort\": N, \"reason\": \"...\"}}")
            continue
        if key == "roles" and not (isinstance(vals.get("reason"), str) and vals["reason"].strip()):
            bad.append(f"roles.{role}: no reason: say why this repo departs from the default")
        for k, v in vals.items():
            least = {"tier": 1, "effort": 0}.get(k)
            if k == "reason":
                continue
            if k in ("fresh", "session", "steps", "then"):
                why = FIXED_RULES[1] if k == "fresh" or (role == "reviewer" and k == "session") else \
                    "where a role runs and which steps it owns are jig's, not a repo's"
                bad.append(f"{key}.{role}.{k}: fixed whatever the config says: {why}")
            elif least is None:
                bad.append(f"{key}.{role}.{k}: only tier, effort and reason are set")
            elif type(v) is not int or v < least:
                bad.append(f"{key}.{role}.{k}: {v!r} is not a whole number from {least} up")
            else:
                roles[role][k] = v
    # A raised drafter raises the investigator with it: an investigation that writes a spec
    # never gets less.
    for k in ("tier", "effort"):
        if k not in (over.get("investigator") or {}):
            roles["investigator"][k] = min(roles["investigator"][k], roles["drafter"][k])
    sp, bg, wk, rv = roles["drafter"], roles["investigator"], roles["worker"], roles["reviewer"]
    lower = " (a higher number is a lower effort)"
    if bg["tier"] > sp["tier"]:
        bad.append(f"{key}.investigator: tier {bg['tier']} is below the drafter's tier {sp['tier']}")
    if bg["effort"] > sp["effort"]:
        bad.append(f"{key}.investigator: effort {bg['effort']} is lower than the drafter's "
                   f"effort {sp['effort']}{lower}")
    if wk["tier"] < sp["tier"]:
        bad.append(f"{key}.worker: tier {wk['tier']} is above the drafter's tier {sp['tier']}")
    if wk["effort"] <= sp["effort"]:
        bad.append(f"{key}.worker: effort {wk['effort']} is not below the drafter's "
                   f"effort {sp['effort']}{lower}")
    if rv["tier"] > wk["tier"]:
        bad.append(f"{key}.reviewer: tier {rv['tier']} is below the worker's tier {wk['tier']}")
    return roles, bad


def settings_or_refuse(root: Path) -> dict:
    # The working tree's config, so the hubnode sees a refusal before committing the edit.
    data = Board.load(root, working_tree=True).data
    roles, bad = role_settings(data)
    # Refused, nothing goes to stdout: a skill copying the roles into a spec must get none.
    for b in bad:
        print(b, file=sys.stderr)
    if bad:
        sys.exit(1)
    return roles


def read_tiers(path: str | None) -> dict:
    """The tool's tiers map (`--tiers FILE`): `model` and `effort` by number, and optionally
    `family`, the vendor of each tier's model. {} with no file: what a number means is the tool's."""
    if not path:
        return {}
    try:
        data = json.loads(read_text(path))
    except (OSError, ValueError) as e:
        die(f"--tiers {path}: {e}", 2)
    if not (isinstance(data, dict) and all(isinstance(data.get(k, {}), dict) for k in ("model", "effort", "family"))):
        die(f"--tiers {path}: `model`, `effort` and `family` each map a number to a name", 2)
    return data


def ran_as(setting: dict, tiers: dict) -> tuple[str, str]:
    """The (model, effort) names of a role's setting, or its numbers with no tiers map."""
    if not tiers:
        return f"tier {setting['tier']}", f"effort {setting['effort']}"
    out = []
    for key, n in (("model", setting["tier"]), ("effort", setting["effort"])):
        if not (name := tiers.get(key, {}).get(str(n))):
            die(f"the tiers map has no {key} {n}: change the config or the map")
        out.append(name)
    return out[0], out[1]


def unversioned(model: str) -> str:
    """A model's id with its version dropped: a newer version of a model is at its tier."""
    return re.sub(r"(?:[-.@]\d+|\[[^\]]*\])+$", "", model.strip())


def tier_family(tiers: dict, tier: int) -> str:
    """The vendor family of TIER's model; "" unless the map names two or more, as with one there is
    no other family a review could run in."""
    fams = tiers.get("family", {})
    return fams.get(str(tier), "") if len(set(fams.values())) > 1 else ""


def model_family(tiers: dict, ran: str) -> str:
    """The vendor family of the model a review RAN on (`<model> at <effort>`); "" when the map
    doesn't name the model."""
    model = ran.split(" at ")[0].strip()
    models = tiers.get("model", {})
    tier = next((t for t, m in models.items() if m == model), None) or \
        next((t for t, m in models.items() if unversioned(m) == unversioned(model)), None)
    return tier_family(tiers, int(tier)) if tier else ""


def spec_settings(text: str, roles: dict) -> dict:
    """ROLES with each line of the spec's `## Roles` section over it."""
    sec = spec_section(text, "Roles") or ""
    out = {k: dict(v) for k, v in roles.items()}
    for k in out:
        if m := re.search(rf"^{k}: tier (\d+), effort (\d+)", sec, re.M):
            out[k] = {"tier": int(m.group(1)), "effort": int(m.group(2))}
    return out


def role_lines(roles: dict) -> str:
    return "\n".join(f"{k}: tier {v['tier']}, effort {v['effort']}" for k, v in roles.items())


def flow_lines(exports: bool = False) -> str:
    def label(step: str) -> str:
        return f"{step} ({step_owner(step)})" if step_owner(step) else step

    def labels_of(part: str) -> str:
        return "".join(label(w) if i % 2 == 0 else w for i, w in enumerate(re.split(r"( \+ | \| )", part)))
    out = []
    for name, f in flows_for(exports).items():
        steps = " ".join(f"{link} {labels_of(part)}".strip()
                         for link, part in flow_steps(name, exports))
        out.append(f"{name}: {steps}")
        out.append(f"  trigger: {f['trigger']}" + (f"; controls: {f['controls']}" if f["controls"] else ""))
    return "\n".join(out)


def setting_pair(text: str) -> dict:
    """`--from TIER,EFFORT`: a session's own settings, as numbers from the tool's tiers map."""
    try:
        tier, effort = (int(x) for x in text.split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"{text!r} is not TIER,EFFORT, two whole numbers")
    if tier < 1 or effort < 0:
        raise argparse.ArgumentTypeError(f"{text!r}: tier counts from 1, effort from 0")
    return {"tier": tier, "effort": effort}


def ranks_below(a: dict, b: dict) -> bool:
    """A below B: tier first, then effort, so a better tier at any effort ranks above a worse
    one. Lower numbers are better for both."""
    return (a["tier"], a["effort"]) > (b["tier"], b["effort"])


def start_from(role: dict, own: dict) -> str:
    """How a session at OWN starts a ROLE session. The tool clamps a new session's model and
    its effort to the starter's one at a time, so each is compared apart: a better model never
    excuses a lower effort."""
    raise_ = [k for k in ("tier", "effort") if role[k] < own[k]]
    if not raise_:
        return "start with its settings"
    return "start, then raise " + " and ".join("model" if k == "tier" else k for k in raise_)


def cmd_roles(root: Path, args) -> int:
    """Print each role's tier and effort in effect; refuse an override that breaks a rule.
    With --from, the starting session's own settings: how to start each role from them."""
    roles = settings_or_refuse(root)
    own = getattr(args, "from_", None)
    if own is None:
        print(role_lines(roles))
        return 0
    for k, v in roles.items():
        print(f"{k}: tier {v['tier']}, effort {v['effort']}")
        print(f"  {start_from(v, own)}")
    if ranks_below(own, HUBNODE_FLOOR):
        print(f"tier {own['tier']}, effort {own['effort']} is below the hubnode floor "
              f"(tier {HUBNODE_FLOOR['tier']}, effort {HUBNODE_FLOOR['effort']})")
    return 0


def cmd_flows(root: Path, args) -> int:
    """Print each workflow's steps, the node or role that does each, and its links."""
    # The checkout's own config, as `jig roles` reads it: a repo with no board yet is on no side.
    print(flow_lines((main_root() / EXPORT).is_file()))
    print("→ goes to a session that exists; ⇢ starts a new one, or a reviewer's fresh context")
    return 0
