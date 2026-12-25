#!/usr/bin/env bash
# The project's check, at two levels. Exit 2 blocks the agent from finishing; stderr is shown
# to it.
#   check.sh          the quick part: runs on every stop and while working. Keep it FAST —
#                     the stop hook that calls it times out (300s by default). Lint,
#                     type-check, unit tests, doc checks.
#   check.sh --full   the quick part, then the complete part: the full suite, slow and
#                     end-to-end tests. Only the check step runs it: once per gate, in the
#                     checkout `jig gate` prints, or once on trunk after a batch of merges.
set -u

fail() { echo "check: $1" >&2; exit 2; }
full=0; [ "${1:-}" = "--full" ] && full=1
# Under `jig queue`, the cores this run holds of the machine's; pass it to the tests' own
# parallelism, or they use every core whatever the queue says. Outside it, every core.
jobs=${JIG_QUEUE_WIDTH:-$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)}

# --- quick ---------------------------------------------------------------
echo "check: quick"
# TODO: uncomment one build and the fast tests.
# idf.py build          >/dev/null 2>&1 || fail "build failed (idf.py build)"
# npm run build         >/dev/null 2>&1 || fail "build failed"
# cargo build -j "$jobs" >/dev/null 2>&1 || fail "build failed"
# Logic tests only; hardware checks live in skill: verify.
# npm test -- --maxWorkers="$jobs" >/dev/null 2>&1 || fail "tests failed"
# pytest -q -m "not slow" >/dev/null 2>&1 || fail "tests failed"
# cargo test --lib      >/dev/null 2>&1 || fail "tests failed"
# A database under jig's data rules (the config sets `data`): its schema, read at $DATABASE_URL.
# python3 .jig/jig.py schema check >&2 || fail "the schema breaks the data rules (jig schema check)"
# Firmware under jig's firmware rules (rules-firmware.md): the C files and the built image.
# NM=arm-none-eabi-nm python3 .jig/process/scripts/elf_ksf_check.py --elf build/app.elf --budget budget.json main || fail "the firmware breaks its rules"

# --- full ----------------------------------------------------------------
if [ "$full" = 1 ]; then
  echo "check: full"
  # TODO: the complete suite.
  # npm run test:e2e    >/dev/null 2>&1 || fail "end-to-end tests failed"
  # pytest -q -n "$jobs" >/dev/null 2>&1 || fail "tests failed"   # pytest-xdist
  # cargo test -j "$jobs" >/dev/null 2>&1 || fail "tests failed"
  :
fi

exit 0
