"""The machine's queue for test runs."""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Callable, NamedTuple

from jig.base.git import die, git
from jig.base.files import bash, read_text, script_cmd, write_text
from jig.base.locks import held, remove_file, stamp, try_lock

# The queue is the machine's, not a repo's: every jig run on it shares one line and one pool of
# tokens, whichever repo or worktree started it. The 2026-11-30 experiment: three reruns at once
# finished the batch sooner than a strict line, but the line gave the first result 1.75 to 2.7
# times sooner, and a lone rerun can't use every core. So: at most `width` runs, in arrival
# order, and a token per core that goes where it finishes work earliest.
QUEUE_WIDTH = 3          # the experiment's ruling: three runs at once kept git status under 0.25s
QUEUE_SETTINGS = ("reserve", "width")
LONG_RUN = 60            # seconds from which a run says how many cores it used (JIG_QUEUE_LONG, a test's)
POLL = 0.2               # seconds between a waiter's looks; a section takes minutes
TIME_LIMIT = 2 * 60 * 60  # seconds a bounded run may take where nothing sets its own
GRACE = 5                # seconds a stopped command has to end by itself


def queue_settings_file() -> Path:
    """The machine's settings, beside repos.json: a core count is one machine's, never a repo's."""
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config") / "jig" / "queue.json"


def queue_settings() -> dict:
    """The cores, the reserve, the budget (tokens), the width (runs at once) and the minimum
    each run is guaranteed, from queue.json and its defaults."""
    f = queue_settings_file()
    raw = {}
    if f.exists():
        try:
            raw = json.loads(read_text(f) or "{}")
        except ValueError as e:
            die(f"{f} is not JSON: {e}")
        if not isinstance(raw, dict):
            die(f'{f}: must be {{"reserve": R, "width": W}}, both optional')
    for k, v in raw.items():
        if k not in QUEUE_SETTINGS:
            die(f"{f}: `{k}` is no setting; the settings are {', '.join(QUEUE_SETTINGS)}")
        low = 0 if k == "reserve" else 1
        if type(v) is not int or v < low:
            die(f"{f}: {k} {v!r} is not a whole number from {low} up")
    cores = os.cpu_count() or 1
    reserve, width = raw.get("reserve", 0), raw.get("width", QUEUE_WIDTH)
    budget = max(1, cores - reserve)
    return {"cores": cores, "reserve": reserve, "budget": budget, "width": width,
            "minimum": max(1, budget // width)}


def queue_dir() -> Path:
    """Machine state, so outside ~/.config/jig/, which holds settings and which smoke checks is
    unchanged by a run."""
    return Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local" / "state") / "jig" / "queue"


class PoolLock:
    """The one lock every change to the token pool is made under, so two sections never take
    the last token, and the rule that picks a run reads one state."""
    def __init__(self, qdir: Path):
        self.path = qdir / "pool.lock"

    def __enter__(self):
        while (f := try_lock(self.path)) is None:
            time.sleep(0.01)
        self.f = f
        return self

    def __exit__(self, *_):
        self.f.close()


def live_locks(paths, keep: bool = False) -> list[tuple[Path, dict]]:
    """(path, stamp) for each lock file a live process holds. A free one is a dead holder's, and
    is removed, unless KEEP or it is new: its maker opens it a moment before locking it, and a
    file removed in that moment would hide its maker from every other process."""
    out = []
    for p in sorted(paths):
        h = held(p)
        if h is not None:
            out.append((p, h))
        elif not keep:
            try:
                if time.time() - p.stat().st_mtime > 5:
                    remove_file(p)
            except OSError:
                pass
    return out


def pool_state(qdir: Path) -> dict:
    """The runs holding a slot (by run id, arrival order), the runs waiting for one, each run's
    tokens, how many of them are its block, and the open asks for a token, oldest first. Read
    under PoolLock."""
    # Slot files stay: one is a fixed name every waiter opens, so removing a free one could
    # leave two runs each locking its own file of the same name.
    runs = {h.get("run", p.stem): h for p, h in live_locks(qdir.glob("slot-*.lock"), keep=True)}
    tokens = {r: 0 for r in runs}
    blocks = {}
    for p in [*qdir.glob("block-*"), *qdir.glob("taking-*")]:
        r = p.name.partition("-")[2]
        if r not in runs:
            remove_file(p)       # its run ended
        elif p.name.startswith("block-"):
            blocks[r] = int(read_text(p) or 0)
            tokens[r] += blocks[r]
    for p, h in live_locks(qdir.glob("tok-*.lock")):
        if h.get("run") in tokens:
            tokens[h["run"]] += 1
    asks = [(h.get("run", ""), p) for p, h in live_locks(qdir.glob("ask-*.lock"))]
    waiting = [h for _, h in live_locks(qdir.glob("wait-*.lock"))]
    return {"runs": dict(sorted(runs.items())), "tokens": tokens, "blocks": blocks, "asks": asks,
            "waiting": waiting}


def free_below_minimum(state: dict, budget: int, minimum: int) -> int:
    """The tokens free to a run below its minimum: what a block holds past its own doesn't count
    against it. A section's token is back in minutes, but a block's only when its command ends,
    so a run behind one would hold a slot and wait for all of it."""
    return budget - sum(state["tokens"].values()) + \
        sum(max(0, n - minimum) for n in state["blocks"].values())


def next_token_to(state: dict, budget: int, minimum: int) -> Path | None:
    """The ask the next free token goes to: the earliest run under its minimum that asks, or
    else the earliest run that asks; within a run, its oldest ask. None when no token is free
    to it: only a run under its minimum passes the budget, and only behind a block."""
    asking = sorted({r for r, _ in state["asks"] if r in state["runs"]})
    under = [r for r in asking if state["tokens"][r] < minimum]
    if under and free_below_minimum(state, budget, minimum) > 0:
        run = under[0]
    elif asking and sum(state["tokens"].values()) < budget:
        run = asking[0]
    else:
        return None
    return min(p for r, p in state["asks"] if r == run)


def run_id() -> str:
    """Sorts by arrival: the order runs take slots and are handed tokens in."""
    return f"{int(time.time() * 1000):013d}-{os.getpid()}"


def take_token(qdir: Path, run: str, s: dict, block: bool = False, size: bool = False):
    """Wait for one token for RUN, in the pool's order. A section's token is a lock file it
    holds, returned, however it ends, when the lock frees; a run's block of tokens (block=True)
    is a count in block-<run>, which lives as long as the run's slot, and which a run that
    asks for its own tokens (taking-<run>) stops adding to. With SIZE, the block's first take,
    it returns the block's size and how many of it are still to come: every free token when no
    other run waits for a slot or a token, else the minimum, and never less. What is free of it
    is taken under the lock that sizes it, so the next run is sized by what this one was told."""
    ask = try_lock(qdir / f"ask-{run_id()}.lock")
    stamp(ask, {"run": run, "pid": os.getpid()})
    try:
        while True:
            with PoolLock(qdir):
                st = pool_state(qdir)
                if run not in st["runs"]:
                    die(f"run {run} holds no slot: its `jig queue` ended", 1)
                if block and (qdir / f"taking-{run}").exists():
                    return None
                if next_token_to(st, s["budget"], s["minimum"]) == Path(ask.name):
                    if block:
                        want = got = 1
                        if size:
                            others = any(r != run and r in st["runs"] for r, _ in st["asks"])
                            want = s["minimum"] if st["waiting"] or others else \
                                max(s["minimum"], s["budget"] - sum(st["tokens"].values()))
                            got = min(want, free_below_minimum(st, s["budget"], s["minimum"]))
                        write_text(qdir / f"block-{run}", str(st["blocks"].get(run, 0) + got))
                        return (want, want - got) if size else None
                    tok = try_lock(qdir / f"tok-{run_id()}.lock")
                    stamp(tok, {"run": run, "pid": os.getpid()})
                    return tok
            time.sleep(POLL)
    finally:
        # Closed before it is removed: Windows refuses to remove a file still open.
        ask.close()
        remove_file(Path(ask.name))


def run_line(h: dict, tokens: int | None = None) -> str:
    age = int(time.time()) - int(h.get("since") or time.time())
    return (f"{h.get('cmd', '?')}  in {h.get('where', '?')}"
            + (f"  tokens {tokens}" if tokens is not None else "") + f"  for {age}s"
            + ("  [complete check]" if h.get("full") else ""))


def where_run() -> str:
    """The repo a run is from, so a listing of the machine's queue says whose run it is."""
    return git("rev-parse", "--show-toplevel") or Path.cwd().as_posix()


class Tee:
    """Passes one of a command's streams on as it comes, and adds it to the run's kept output."""
    def __init__(self, source, to, keep):
        self.source, self.to, self.keep, self.waiting = source, to, keep, False
        self.thread = threading.Thread(target=self.copy, daemon=True)
        self.thread.start()

    def copy(self) -> None:
        while True:
            self.waiting = True
            data = os.read(self.source.fileno(), 65536)
            self.waiting = False
            if not data:
                return
            self.keep.write(data)
            try:
                self.to.write(data)
                self.to.flush()
            except (OSError, ValueError):
                pass        # whoever read it has gone (`| head`); the run's kept output has it all

    def finish(self) -> None:
        """Wait for what the command wrote. A process it left behind holds the stream open long
        after, so a second with nothing to read is the end."""
        quiet = time.monotonic()
        while self.thread.is_alive() and time.monotonic() - quiet < 1:
            self.thread.join(0.05)
            if not self.waiting:
                quiet = time.monotonic()


def exit_code(rc: int) -> int:
    """A command's exit code from what the system gave, the shell's way for a signal."""
    # Git for Windows' sh, killed, exits with the signal in the second byte (15 << 8),
    # which a shell taking the low byte would read as 0, a success.
    if os.name == "nt" and rc > 0 and not rc & 0xFF and (rc >> 8) < 65:
        rc = -(rc >> 8)
    return 128 - rc if rc < 0 else rc


class Bounded(NamedTuple):
    """How a bounded run ended."""
    exit: int
    late: bool       # past its limit, and ended for it
    stopped: bool    # by a stop sent to jig


def run_bounded(line: str, out: Path, limit: int, env: dict | None = None) -> Bounded:
    """Run LINE in a shell for at most LIMIT seconds, adding what it prints to the file OUT and showing
    it as it comes. Past the limit, or on a stop sent to jig, the command and all it started are ended.
    The output goes to a file, never a pipe: a process the command leaves behind would hold a pipe
    open, and jig would wait for it."""
    import signal
    # In a group of its own, so a test's children end with it. The terminal's Ctrl-C then reaches
    # jig alone, which passes it on.
    windows = os.name == "nt"
    own = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if windows else {"start_new_session": True}

    def end_all(force: bool) -> None:
        if windows:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
            return
        try:
            os.killpg(proc.pid, signal.SIGKILL if force else signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            pass        # every process in it has ended already

    stops: list[int] = []
    names = [s for s in (signal.SIGINT, signal.SIGTERM, getattr(signal, "SIGHUP", None)) if s is not None]
    was = {s: signal.signal(s, lambda sig, _frame: stops.append(sig)) for s in names}
    try:
        with open(out, "ab", buffering=0) as to, open(out, "rb") as shown:
            shown.seek(0, os.SEEK_END)

            def show() -> None:
                try:
                    sys.stdout.buffer.write(shown.read())
                    sys.stdout.buffer.flush()
                except (OSError, ValueError):
                    pass        # whoever read it has gone (`| head`); OUT has it all

            sys.stdout.flush()
            proc = subprocess.Popen([bash(), "-c", line], env=env, stdin=subprocess.DEVNULL, stdout=to,
                                    stderr=subprocess.STDOUT, **own)
            end, late = time.monotonic() + limit, False
            while proc.poll() is None and not stops and not late:
                time.sleep(0.05)
                late = time.monotonic() >= end and proc.poll() is None
                show()
            if stops or late:
                end_all(force=False)
                try:
                    proc.wait(GRACE)
                except subprocess.TimeoutExpired:
                    pass
                end_all(force=True)     # what the command started may outlive it
            rc = proc.wait()
            show()
    finally:
        for s, handler in was.items():
            signal.signal(s, handler)
    # Past its limit it failed, whatever it then exited with: 124, as the `timeout` command says it.
    return Bounded(128 + stops[0] if stops else 124 if late else exit_code(rc), late and not stops, bool(stops))


def run_command(cmd: list[str], env: dict | None = None, keep: Path | None = None) -> int:
    """Run CMD and return its exit code, the shell's way for a signal; with KEEP, add what it
    prints to that file too. The command never inherits a lock: a process it leaves behind would
    hold a slot or token long after the run. The trade is that a jig killed outright frees them
    early."""
    # Windows starts no .sh itself, and a bare `bash` there is found in System32 first, WSL's:
    # bash() is Git's.
    run = cmd if os.name != "nt" else (script_cmd(cmd[0]) + cmd[1:] if cmd[0].endswith(".sh")
                                       else [bash(), *cmd[1:]] if cmd[0] == "bash" else cmd)
    pipe = subprocess.PIPE if keep else None
    try:
        proc = subprocess.Popen(run, env=env, stdout=pipe, stderr=pipe)
    except OSError as e:
        die(f"cannot run {cmd[0]}: {e.strerror}", 127)
    # A stop sent to jig reaches the command too, so nothing is freed under a run still going.
    import signal
    def forward(sig, _frame):
        proc.send_signal(sig)
    for sig in (signal.SIGTERM, getattr(signal, "SIGHUP", None)):
        if sig is not None:
            signal.signal(sig, forward)
    kept = open(keep, "ab", buffering=0) if keep else None
    tees = [Tee(proc.stdout, sys.stdout.buffer, kept), Tee(proc.stderr, sys.stderr.buffer, kept)] if kept else []
    while True:
        try:
            rc = proc.wait()
            for t in tees:
                t.finish()
            return exit_code(rc)
        except KeyboardInterrupt:
            continue        # the terminal sent it to the command as well; wait for its exit


def run_section(cmd: list[str]) -> int:
    """Run CMD, one section of a run, holding one of the run's tokens, and return its exit code."""
    s, qdir = queue_settings(), queue_dir()
    qdir.mkdir(parents=True, exist_ok=True)
    run = os.environ.get("JIG_QUEUE_RUN", "")
    if not run:
        die("--token takes one of a run's tokens: run it inside `jig queue -- <command…>`, "
            "which sets JIG_QUEUE_RUN", 2)
    # A run whose command asks for tokens gives back the block it took at its start: its
    # sections take theirs one at a time from here.
    with PoolLock(qdir):
        (qdir / f"taking-{run}").touch()
        # Emptied before it is removed: a block file Windows won't remove yet would still
        # count its tokens while the run holds its slot, and no token would be granted again.
        block = qdir / f"block-{run}"
        if block.exists():
            write_text(block, "0")
        remove_file(block)
    tok = take_token(qdir, run, s)
    try:
        return run_command(cmd)
    finally:
        tok.close()
        remove_file(Path(tok.name))


def show_queue() -> int:
    """Print the machine's settings and every run, holding a slot or waiting for one."""
    s, qdir = queue_settings(), queue_dir()
    qdir.mkdir(parents=True, exist_ok=True)
    with PoolLock(qdir):
        st = pool_state(qdir)
    print(f"budget: {s['budget']} tokens ({s['cores']} cores, reserve {s['reserve']})")
    print(f"width: {s['width']} runs at once")
    print(f"minimum: {s['minimum']} tokens a run")
    print(f"settings: {queue_settings_file()}")
    print(f"running: {len(st['runs'])}")
    for r, h in st["runs"].items():
        print(f"  {run_line(h, st['tokens'][r])}")
    print(f"waiting: {len(st['waiting'])}")
    for h in st["waiting"]:
        print(f"  {run_line(h)}")
    return 0


def children_time() -> float:
    """The processor seconds of every command this process started and waited for, and of what
    those waited for in turn."""
    t = os.times()
    return t.children_user + t.children_system


def in_a_run() -> bool:
    """Whether this process runs inside a queued run, which holds a slot already."""
    return bool(os.environ.get("JIG_QUEUE_RUN"))


def run_here(cmd: list[str], full: bool = False, begin=None, keep: Path | None = None) -> dict:
    """run_in_slot for a command started inside a queued run: it runs in that run's slot. A second one
    would wait for the first to end."""
    held = int(os.environ.get("JIG_QUEUE_WIDTH") or 1)
    env = {**os.environ, **(begin(held) if begin else {})}
    return measured(held, lambda: run_command(cmd, env, keep))


def measured(held: int, run: Callable[[], int]) -> dict:
    """What RUN took: its exit code and seconds, the cores HELD and how many it used on average."""
    start, busy = time.monotonic(), children_time()
    rc = run()
    took = time.monotonic() - start
    busy = children_time() - busy
    # Windows gives a process no time of its children's: always 0 there.
    used = None if os.name == "nt" else round(busy / max(took, 0.001), 1)
    if used is not None and took >= float(os.environ.get("JIG_QUEUE_LONG") or LONG_RUN):
        print(f"held {held} cores, used {used} on average", file=sys.stderr)
    return {"exit": rc, "seconds": round(took), "held": held, "used": used}


def run_in_slot(cmd: list[str], full: bool = False, begin=None, keep: Path | None = None) -> dict:
    """Run CMD holding one of the machine's slots and its tokens, and return its exit code, its
    seconds, the cores it held at its start and how many it used on average, None where the system
    doesn't say. BEGIN is called with the cores held once the run has its slot, just before CMD
    starts, and returns variables to add to its environment. FULL marks the run in the listing.
    jig holds slots and tokens; it never chooses what runs."""
    s, qdir = queue_settings(), queue_dir()
    qdir.mkdir(parents=True, exist_ok=True)
    me = run_id()
    info = {"cmd": shlex.join(cmd), "where": where_run(), "pid": os.getpid(),
            "since": int(time.time()), "full": full, "run": me}
    wait = try_lock(qdir / f"wait-{me}.lock")
    stamp(wait, info)
    slot = None
    said = False
    try:
        # Strictly in arrival order: only the earliest waiter looks for a free slot, so a later
        # run never starts before an earlier one that still waits.
        while slot is None:
            waiters = live_locks(qdir.glob("wait-*.lock"))
            if waiters and waiters[0][0].name == f"wait-{me}.lock":
                for number in range(s["width"]):
                    if (slot := try_lock(qdir / f"slot-{number}.lock")) is not None:
                        break
            if slot is None:
                if not said:
                    with PoolLock(qdir):
                        st = pool_state(qdir)
                    print(f"waiting for a slot: {len(st['runs'])} running, {len(st['waiting'])} waiting",
                          file=sys.stderr, flush=True)
                    said = True
                time.sleep(POLL)
        # Its time in the listing is the run's, not the wait's before it.
        stamp(slot, dict(info, since=int(time.time())))
    finally:
        wait.close()
        remove_file(Path(wait.name))
    try:
        # A command that never asks for a token still uses cores: it holds a block of them from
        # its start to its end. It starts on what is free of its block; behind sections the rest,
        # up to its minimum, arrives as they end, and stops arriving once the command asks for
        # tokens itself.
        want, due = take_token(qdir, me, s, block=True, size=True)
        threading.Thread(target=lambda: [take_token(qdir, me, s, block=True) for _ in range(due)],
                         daemon=True).start()
        env = dict(os.environ, JIG_QUEUE_RUN=me, JIG_QUEUE_WIDTH=str(want),
                   JIG_QUEUE_SLOT=str(number))
        env.update(begin(want) if begin else {})
        return measured(want, lambda: run_command(cmd, env, keep))
    finally:
        with PoolLock(qdir):
            for f in (f"block-{me}", f"taking-{me}"):
                remove_file(qdir / f)
        slot.close()
