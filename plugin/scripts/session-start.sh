#!/usr/bin/env bash
# Plugin hook, on SessionStart (startup, resume, compact). Prints one line naming this
# session's jig node (its role skill loads on assignment), so a session that loses its skill
# to compaction is told again: a node read once at the start is gone by the time the session
# drifts. Prints nothing where there is no hubnode or subnode work: no .jig/, or, in the trunk
# checkout, no open job, nothing staged and no unread message. Any other worktree holds a
# subnode. In a repo with stubnodes, the trunk checkout's session also gets what `jig watch --once`
# fetched and whether a watcher runs. A public export's session is told that nothing runs there.
# Always exits 0, so it can never stop a session from starting.
set -u
cat >/dev/null 2>&1   # the event's JSON: the role is the same for every source
repo="${CLAUDE_PROJECT_DIR:-$PWD}"
cd "$repo" 2>/dev/null || exit 0
top=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
[ -d "$top/.jig" ] || exit 0
common=$(git rev-parse --path-format=absolute --git-common-dir 2>/dev/null) || exit 0
main=$(dirname "$common")
branch=$(git branch --show-current 2>/dev/null)
. "$(dirname "$0")/python.sh"
if [ -z "$py" ]; then
  echo "jig: no Python 3.9+ runs here (tried python3, python and py -3), and jig needs one. Install Python, then start a new session."
  exit 0
fi
$py - "$top" "$main" "$branch" "$py" <<'PY' 2>/dev/null
import json, os, subprocess, sys
top, main, branch, py = sys.argv[1:]
# Named only where it isn't the `python3` every command line says (Windows' `py -3`, say).
here = "" if py == "python3" else f" Here jig is `{py} .jig/jig.py`."

def show(path):
    p = subprocess.run(["git", "-C", main, "show", f"{trunk}:{path}"], capture_output=True, text=True, encoding="utf-8")
    return p.stdout if p.returncode == 0 else ""

try:
    # At 0.17's path in a repo whose `/jig:update` hasn't moved it yet.
    cfg = os.path.join(main, ".jig", "process", "config.json")
    cfg = cfg if os.path.exists(cfg) else os.path.join(main, ".jig", "config.json")
    trunk = json.load(open(cfg, encoding="utf-8")).get("trunk", "main")
except Exception:
    trunk = "main"
# A public export (rules-export.md), a meso family's member, is written by its private repo's
# export: no jobs, no hubnode, no role. Its issues and pull requests are the owner's to read on the
# remote, never a session's. visibility public alone is any public repo, where jig runs.
try:
    conf = json.load(open(cfg, encoding="utf-8"))
    public = conf.get("visibility") == "public" and conf.get("type") == "meso" and bool(conf.get("head"))
except Exception:
    public = False
if public:
    print("jig: this is a public export, published from a private source. Nothing runs here.")
    sys.exit(0)
# The board as trunk has it: that is the one every rule reads.
try:
    jobs = json.loads(show(".jig/project/jobs.json") or show(".jig/jobs.json") or "{}")
except ValueError:
    jobs = {}
if os.path.realpath(top) != os.path.realpath(main):
    # Every subnode runs outside the trunk checkout: a job's worktree, a gate's checkout, or a
    # detached checkout of trunk for a check, a spec from files or a feedback group's bug.
    then = " Run /jig:subnode before anything else, then the role your brief names." + here
    for name, job in jobs.items():
        if (job or {}).get("branch", name) == branch:
            print(f"jig: this session is the subnode for job {name}.{then}")
            break
    else:
        print(f"jig: this session is a subnode, outside the {trunk} checkout.{then}")
    sys.exit(0)
staging = os.path.join(main, ".jig", "project", "staging")
staging = staging if os.path.isdir(staging) else os.path.join(main, ".jig", "staging")
staged = [f for f in (os.listdir(staging) if os.path.isdir(staging) else []) if not f.startswith(".")]
inbox = os.path.join(main, ".jig", "project", "inbox")
inbox = inbox if os.path.isdir(inbox) else os.path.join(main, ".jig", "inbox")
# A repo worked from two machines: what other nodes sent while no session ran, and whether a
# watcher will wake this one (rules-inbox.md, Inbox).
nodes = []
try:
    if json.loads(show(".jig/process/config.json") or "{}").get("stubnodes"):
        p = subprocess.run([*py.split(), ".jig/jig.py", "watch", "--once"], cwd=main, capture_output=True,
                           text=True, encoding="utf-8", timeout=8)
        nodes = [l for l in p.stdout.splitlines() if l.strip()]
except Exception:
    nodes = []
unread = [f for f in (os.listdir(inbox) if os.path.isdir(inbox) else []) if f.endswith(".md")]
for line in nodes:
    print(f"jig: {line}")
# A clone the owner made a stubnode (`jig node stubnode`) works its handed-over scopes as a hubnode.
try:
    node = json.load(open(os.path.join(main, ".git", "jig", "node.json"), encoding="utf-8")).get("node") or "hubnode"
except Exception:
    node = "hubnode"
who, skill = ("the hubnode", "hubnode") if node == "hubnode" else (f"stubnode {node}", "stubnode")
if jobs or staged or unread:
    print("jig: this is the trunk checkout, with " + " and ".join(
        filter(None, [f"{len(jobs)} open job{'s' if len(jobs) != 1 else ''}" if jobs else "",
                      f"{len(staged)} staged file{'s' if len(staged) != 1 else ''}" if staged else "",
                      f"{len(unread)} unread message{'s' if len(unread) != 1 else ''}" if unread else ""]))
          + f": this session is {who}. Run /jig:{skill} before anything else." + here)
PY
exit 0
