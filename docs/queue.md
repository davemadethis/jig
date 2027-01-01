# Queue

The queue keeps test runs from fighting for the machine's cores. It belongs to the machine, not to a
repo: every run on it, from any repo or worktree, stands in one line. A few runs go at once, and the
cores go to the earliest, so the first result comes soon and nothing sits idle.

## Runs

`python3 .jig/jig.py queue -- <command>` runs a test or check in one of the machine's slots, and waits
for one when all are taken. The command finds the slot its run holds in `JIG_QUEUE_SLOT`, for a build
cache per slot. With no command, `jig queue` prints the settings and every run, running or waiting.
Each run's file sits in the queue's own folder under `~/.local/state/jig/`, held by a
[lock](base.md#locks), so a killed run gives its slot back.

## Tokens

A token is one core. Inside a run, `queue --token -- <command>` holds one of the machine's tokens while
one section runs. Every run is sure of a minimum, and what is left goes to the earliest run that can
use it.

## Cores

A run of a minute or more ends with a line such as `held 10 cores, used 1.0 on average`. Held is what
`JIG_QUEUE_WIDTH` told the command at its start. Used is the processor time of the command and what it
started, over the time it took. `jig status` shows both for the last complete check, and `jig survey` says
when the last two each held three or more and used about one. Then the test runner most likely runs one
test at a time: give it `$JIG_QUEUE_WIDTH` by its own option, `pytest -n`, `cargo test -j` or
`--maxWorkers`. jig splits no suite itself.

The number leaves out what jig can't see: work in a container, a build daemon or a server, and a program
its parent didn't wait for. On Windows nothing is printed, since the system reports no such time.

## What a run records

[`jig check`](reviews.md#jig-check) saves a record of each command it starts. Two forms of `jig queue` do too:

- `queue --full` runs the repo's `check.sh --full`, the complete check. It takes no command, and runs only
  in the checkout `jig checkout check` makes. After a check that failed it starts from what still counts;
  `--again` runs everything.
- `queue --part <name>… -- <command>` runs the tests of the systems or test files you name, with your
  command. A name that is both a test's and a system's means the test. A system's own `check` is `"<system> check"`.

Each adds a line to `.git/jig/checks.log` when it starts and one when it ends: the command, the exit code,
the seconds, the tests, those that passed, the cores, and the exact files it ran on. A run with no second
line was stopped, and didn't pass. The output and the list of passed tests stay in `.git/jig/checks/`.

`jig checked` reads the newest run on HEAD's files, a complete one first, and records how it went. It believes the record
and nothing else, so there is nothing to type in.

### The quick check

`queue -- .jig/process/scripts/check.sh` saves its result for the files it ran on, and so does the
[stop hook](hooks.md). The hook runs nothing when the newest result for the same files is a pass.

### Saying which tests passed

A run names a file in `JIG_PASSED`, which starts with the tests whose [pass still counts](reviews.md#what-a-gate-asks-for).
A test runner that uses it leaves out each test the file holds, and adds each test as it passes, by its path
from the root or its entry in the system's `tests`. Without that, jig knows only that all of them passed or
that some didn't, and one failure costs a rerun of everything. Under `jig check` the file starts empty, since the runner is given only what is due.

A `check.sh --full` that calls `jig check --system <name>…` needs none of this: `jig check` leaves out what the file holds
and adds what passes. It misses the test files no system names, so run those beside it.

In a shell loop:

```bash
for t in tests/*.test.js; do
  grep -qxF -- "$t" "${JIG_PASSED:-/dev/null}" && continue
  if node "$t"; then echo "$t" >> "${JIG_PASSED:-/dev/null}"; else failed=1; fi
done
```

Side by side, each test adds its own line as it ends:

```bash
one() { node "$1" && echo "$1" >> "${JIG_PASSED:-/dev/null}"; }
export -f one
ls tests/*.test.js | grep -vxFf "${JIG_PASSED:-/dev/null}" | xargs -P "${JIG_QUEUE_WIDTH:-4}" -I{} bash -c 'one {}'
```

In pytest, with or without `pytest-xdist`, in the `conftest.py` at the root. A file counts as passed when
every test collected from it ran and none failed:

```python
import os
from pathlib import Path

PASSED = os.environ.get("JIG_PASSED")
DONE = set(Path(PASSED).read_text().splitlines()) if PASSED and os.path.exists(PASSED) else set()
want, ran, bad = {}, {}, set()

def pytest_ignore_collect(collection_path, config):
    if collection_path.is_file() and collection_path.relative_to(config.rootpath).as_posix() in DONE:
        return True

def collected(ids):
    for i in ids:
        want.setdefault(i.split("::")[0], set()).add(i)

def pytest_collection_finish(session):
    collected(i.nodeid for i in session.items)

def pytest_configure(config):
    if config.pluginmanager.hasplugin("xdist"):
        config.pluginmanager.register(Workers())

class Workers:
    def pytest_xdist_node_collection_finished(self, node, ids):
        collected(ids)

def pytest_runtest_logreport(report):
    f = report.nodeid.split("::")[0]
    if report.failed:
        bad.add(f)
    if report.when == "teardown":
        ran.setdefault(f, set()).add(report.nodeid)

def pytest_sessionfinish(session, exitstatus):
    if DONE and exitstatus == 5:   # nothing collected: every file passed already
        session.exitstatus = 0
    if PASSED and not hasattr(session.config, "workerinput"):
        with open(PASSED, "a") as out:
            out.writelines(f"{f}\n" for f in sorted(ran) if f not in bad and ran[f] == want.get(f))
```

## Settings

`~/.config/jig/queue.json` holds two, both optional:

| Key | What it sets |
|---|---|
| `width` | how many runs go at once: 3 when unset |
| `reserve` | how many cores the queue leaves alone: none when unset |

The tokens are the cores less the reserve, and each run's minimum is the tokens divided by the width.
