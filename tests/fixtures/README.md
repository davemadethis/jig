# Fixtures

Files `tests/smoke.sh` reads as they are.

- `roadmap-show/`: a metarepo's `roadmap.json` with two products, and the charts
  `jig roadmap show` draws of it, at the default width (one band per phase) and at
  `--width 200`, compared byte for byte.
- `check/`: the `check.sh` templates of past releases that repos still hold, which `jig update` removes unfilled.
- `data/`: the config, schema and table lists the `data` section checks, a clean set and one
  holding each fault.
