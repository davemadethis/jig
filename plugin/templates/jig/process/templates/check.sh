#!/usr/bin/env bash
# The project's check. Copy it to .jig/process/scripts/check.sh once there is a command to put
# in it: a repo with nothing to check has no check.sh, and jig then starts none. It has two
# levels. Exit 2 blocks the agent from finishing; stderr is shown to it.
#   check.sh          the quick part: runs on every stop and while working. Keep it FAST —
#                     the stop hook that calls it times out (300s by default). Lint,
#                     type-check, unit tests, doc checks.
#   check.sh --full   the quick part, then the complete part: the full suite, slow and
#                     end-to-end tests. Only the check step runs it, as `jig queue --full`: once on
#                     trunk for the merges since the last. A job's gate runs the quick part and
#                     the tests the job touches.
set -u

fail() { echo "check: $1" >&2; exit 2; }
# A step names the tool it runs, so a missing one fails the check instead of passing it by.
#   need <tool> "<how to install it>"
#   if need --optional "<step>: <reason>" <tool> "<how to install it>"; then <the step> || fail "<step> failed"; fi
# The second may be skipped: jig records the step and reason, and only a release refuses such a run.
need() {
  local step=
  if [ "$1" = --optional ]; then step=$2; shift 2; fi
  command -v "$1" >/dev/null 2>&1 && return 0
  [ -n "$step" ] || fail "$1 isn't installed: ${2:-}"
  echo "check: not run: $step ($1 isn't installed: ${2:-})" >&2
  [ -z "${JIG_SKIPPED:-}" ] || printf '%s\n' "$step" >> "$JIG_SKIPPED"
  return 1
}
full=0; [ "${1:-}" = "--full" ] && full=1
# Under `jig queue`, the cores this run holds of the machine's; pass it to the tests' own
# parallelism, or they use every core whatever the queue says. Outside it, every core.
jobs=${JIG_QUEUE_WIDTH:-$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)}
# Under `jig queue --full` or `--part`, the file that says which tests passed: a runner leaves out
# each test it holds, and adds each as it passes, by the name .jig/product/systems.json gives it.
#   each_test <command> <test file>…
each_test() {
  local run=$1 t rc=0
  shift
  for t in "$@"; do
    grep -qxF -- "$t" "${JIG_PASSED:-/dev/null}" && continue
    if $run "$t"; then printf '%s\n' "$t" >> "${JIG_PASSED:-/dev/null}"; else echo "failed: $t" >&2; rc=1; fi
  done
  return $rc
}

# --- quick ---------------------------------------------------------------
echo "check: quick"
# Uncomment or write at least one command here: the build, a lint, or the language's own syntax
# check. Then the fast tests.
# need idf.py "run ESP-IDF's install.sh, then . export.sh"; idf.py build >/dev/null 2>&1 || fail "build failed (idf.py build)"
# need npm "install Node.js"; npm run build >/dev/null 2>&1 || fail "build failed"
# need cargo "install Rust with rustup"; cargo build -j "$jobs" >/dev/null 2>&1 || fail "build failed"
# Logic tests only; hardware checks live in skill: verify.
# need npm "install Node.js"; npm test -- --maxWorkers="$jobs" >/dev/null 2>&1 || fail "tests failed"
# need pytest "pip install pytest"; pytest -q -m "not slow" >/dev/null 2>&1 || fail "tests failed"
# need cargo "install Rust with rustup"; cargo test --lib >/dev/null 2>&1 || fail "tests failed"
# A database under jig's data rules (the config sets `data`): its schema, read at $DATABASE_URL.
# need python3 "install Python 3.9 or newer"; python3 .jig/jig.py schema check >&2 || fail "the schema breaks the data rules (jig schema check)"
# Firmware under jig's firmware rules (rules-firmware.md): the C files and the built image.
# need arm-none-eabi-nm "install the Arm GNU toolchain"; NM=arm-none-eabi-nm python3 .jig/process/scripts/elf_ksf_check.py --elf build/app.elf --budget budget.json main || fail "the firmware breaks its rules"

# --- full ----------------------------------------------------------------
if [ "$full" = 1 ]; then
  echo "check: full"
  # The complete suite, when there is more than the quick part. Give the test runner "$jobs" by its
  # own option for running side by side: -n, -j, --maxWorkers.
  # need npm "install Node.js"; npm run test:e2e >/dev/null 2>&1 || fail "end-to-end tests failed"
  # need pytest "pip install pytest pytest-xdist"; pytest -q -n "$jobs" >/dev/null 2>&1 || fail "tests failed"
  # if need --optional "browser tests: only on a machine with Chrome" google-chrome "install Chrome"; then npm run test:browser >/dev/null 2>&1 || fail "browser tests failed"; fi
  # need cargo "install Rust with rustup"; cargo test -j "$jobs" >/dev/null 2>&1 || fail "tests failed"
  # need node "install Node.js"; each_test node tests/*.test.js || fail "tests failed"
  :
fi

exit 0
