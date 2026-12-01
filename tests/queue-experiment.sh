#!/usr/bin/env bash
# Is a queue worth it? (.jig/specs/queue-machine-wide.md, the first box.) Three reruns of the
# same nine smoke sections, from three throwaway clones of trunk's tip:
#   (a) all three started together, each JIG_SMOKE_JOBS = every core: the OS shares the machine
#   (b) the same three one after another, each with every core: a first-come line
# For each, when the first and last runs finish, and how the machine answers meanwhile: every
# 5 seconds it times `git -C <repo> status` and `python3 -c pass`. Then one rerun at 2, 4 and
# every core, for the queue's default width. One table at the end.
#   bash tests/queue-experiment.sh [repo] [trunk]   repo: this checkout's repo; trunk: main
# Run it alone on the machine (on jig's own repo: `python3 .jig/jig.py queue -- bash
# tests/queue-experiment.sh`), since anything else running skews every number.
# Portable bash for macOS and Linux (WSL included): no GNU-only flags, bash's own `time`.
set -u
REPO=$(cd "${1:-$(dirname "$0")/..}" && git rev-parse --show-toplevel) || exit 2
TRUNK=${2:-main}
# Picked from one timed pass of every unit, ten at once (2026-11-30, a 10-core Mac): each of
# these took 135 to 175s there, so a rerun at every core takes about 3 minutes and the whole
# experiment about half an hour. Each is a unit of its own, so a rerun runs exactly these nine.
SECTIONS=${QX_SECTIONS:-"glossary glossary_form update sweep rig rules check_levels consolidate boundary"}   # QX_SECTIONS: a quick dry run
CORES=$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 4)
SAMPLE=5

TMP=$(mktemp -d "${TMPDIR:-/tmp}/jig-qx.XXXXXX") || exit 2
# Smoke's own temp folders land here too, so the cleanup takes everything a run left.
export TMPDIR="$TMP" JIG_CONFIG="$TMP/cfg/repos.json" XDG_CONFIG_HOME="$TMP/cfg/config"
mkdir -p "$TMP/cfg" "$TMP/log"
cleanup() {
  trap - EXIT INT TERM
  kill $(jobs -p) 2>/dev/null; wait 2>/dev/null
  rm -rf "$TMP"
}
trap cleanup EXIT
trap 'echo "queue-experiment: stopped" >&2; exit 130' INT TERM

now() { python3 -c 'import time; print("%.1f" % time.time())'; }
since() { python3 -c "print('%.0f' % ($(now) - $1))"; }

sha=$(git -C "$REPO" rev-parse --short "$TRUNK") || { echo "no branch $TRUNK in $REPO" >&2; exit 2; }
echo "queue-experiment: $CORES cores, trunk $TRUNK at $sha, in $TMP"
echo "sections: $SECTIONS"
for i in 1 2 3; do
  git clone -q --no-hardlinks --branch "$TRUNK" "$REPO" "$TMP/c$i" || exit 2
done

# sampler <file>: every SAMPLE seconds, one line "<git status s> <python s>", until killed.
sampler() {
  TIMEFORMAT=%R
  while :; do
    g=$( { time git -C "$REPO" status >/dev/null 2>&1; } 2>&1 )
    p=$( { time python3 -c pass; } 2>&1 )
    echo "$g $p" >> "$1"
    sleep $SAMPLE
  done
}
# stats <file> <column>: "median/worst" of that column, in seconds.
stats() {
  [ -s "$1" ] || { echo "-"; return; }
  awk -v c="$2" '{print $c}' "$1" | sort -n | awk '{v[NR]=$1} END {printf "%.3f/%.3f", v[int((NR+1)/2)], v[NR]}'
}
# run <clone> <jobs> <tag> <t0>: one rerun; writes its finish time (s after t0) and exit code.
run() {
  ( cd "$TMP/$1" && JIG_SMOKE_JOBS=$2 bash tests/smoke.sh $SECTIONS > "$TMP/log/$3.out" 2>&1 )
  echo "$? $(since "$4")" > "$TMP/log/$3.end"
}
# row <label> <tags...>: the table's line for a phase whose runs wrote those tags.
ROWS=""
row() {
  label=$1; shift
  ends=$(for t in "$@"; do awk '{print $2}' "$TMP/log/$t.end"; done | sort -n)
  passed=$(for t in "$@"; do awk '$1 == 0' "$TMP/log/$t.end"; done | wc -l | tr -d ' ')
  s="$TMP/log/$label.samples"
  ROWS="$ROWS$(printf '%-22s %10s %10s %7s %20s %20s' "$label" "$(echo "$ends" | head -1)" \
    "$(echo "$ends" | tail -1)" "$passed/$#" "$(stats "$s" 1)" "$(stats "$s" 2)")
"
}
# phase <label> <together|line> <jobs> <clones...>
phase() {
  label=$1 mode=$2 jobs=$3; shift 3
  echo "$label: started $(date +%H:%M:%S)"
  sampler "$TMP/log/$label.samples" & sp=$!
  t0=$(now); tags=""; pids=""
  for c in "$@"; do
    tag="$label-$c"; tags="$tags $tag"
    if [ "$mode" = together ]; then run "$c" "$jobs" "$tag" "$t0" & pids="$pids $!"; else run "$c" "$jobs" "$tag" "$t0"; fi
  done
  for p in $pids; do wait $p; done   # a bare `wait` would wait on the sampler too, forever
  kill $sp 2>/dev/null; wait $sp 2>/dev/null
  row "$label" $tags
  echo "$label: done after $(since "$t0")s"
}

# The machine at rest, for scale: the same samples with nothing running.
echo "idle: sampling $((SAMPLE * 6))s"
sampler "$TMP/log/idle.samples" & sp=$!; sleep $((SAMPLE * 6)); kill $sp; wait $sp 2>/dev/null
ROWS="$(printf '%-22s %10s %10s %7s %20s %20s' idle - - - "$(stats "$TMP/log/idle.samples" 1)" "$(stats "$TMP/log/idle.samples" 2)")
"

phase "a-together" together "$CORES" c1 c2 c3
phase "b-line" line "$CORES" c1 c2 c3
for w in 2 4 "$CORES"; do phase "one-run-$w-jobs" line "$w" c1; done

fails=$(grep -l '^FAIL' "$TMP"/log/*.out 2>/dev/null)
echo
echo "queue-experiment: $CORES cores, trunk $sha, $(echo $SECTIONS | wc -w | tr -d ' ') sections: $SECTIONS"
echo "times in seconds from each phase's start; git status and python3 -c pass sampled every ${SAMPLE}s, median/worst"
printf '%-22s %10s %10s %7s %20s %20s\n' phase "first done" "last done" passed "git status" "python3 -c pass"
printf '%s' "$ROWS"
[ -z "$fails" ] || { echo "runs with failing cases:"; for f in $fails; do echo "  $(basename "$f" .out): $(grep -c '^FAIL' "$f") FAIL"; grep '^FAIL' "$f" | head -3 | sed 's/^/    /'; done; }
