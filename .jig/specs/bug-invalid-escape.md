# Bug: jig.py prints a SyntaxWarning on every run under Python 3.12+

Source: jig hubnode session, Dave Seeman, 2026-11-23 (staged as feedback-jig-2026-11-23-windows-python.md, §3): "every run prints `jig.py:2933: SyntaxWarning: "\[" is an invalid escape sequence`"

## 1. Why
- Why does every run print it? `link_spans`'s docstring is a plain `"""` string that quotes a regex, so `\[` is read as an escape.
- Why does that warn? Since Python 3.12 an unknown escape is a SyntaxWarning at compile time, and `__main__` is compiled fresh on every run.
- Why did it ship? check.sh compiles jig.py with plain `py_compile`, which prints the warning and still exits 0. Root: the check passes on warnings.

## 2. Givens
- `[seen]` `plugin/templates/jig/jig.py:2932-2937` and `.jig/jig.py`, the same lines: the docstring holds `r"\[([^\]]*)\]\(([^)\s]*)\)"` inside `"""…"""`. It came in with every-copy (51b139d, f1ea44e, 2026-11-16).
- `[seen]` `py -3 .jig/jig.py status` on 3.14.10 prints `jig.py:2933: SyntaxWarning: "\[" is an invalid escape sequence…`, the report's line.
- `[seen]` 3.13.x prints it too (`SyntaxWarning: invalid escape sequence '\['`). The report's "under 3.14" is too narrow: any Python from 3.12 up warns. Nothing here is Windows-specific.
- `[seen]` It is the only invalid escape among the repo's tracked `.py` files. A compile of each under `warnings.simplefilter("always")` warned at `jig.py:2933` in both copies and nowhere else: not in `scripts/roles_svg.py`, not in the test fixtures. `plugin/hooks` and `plugin/scripts` hold no Python.
- `[seen]` `.jig/scripts/check.sh:12`: `python3 -m py_compile plugin/templates/jig/jig.py || fail …`. Plain, it prints the warning and exits 0 on 3.13 and 3.14. With `-W error` it exits 1 with `SyntaxError: … invalid escape sequence` on both.
- `[seen]` Sibling: `import_edges` (`jig.py:4341`, reached only by `jig survey --levels`) runs `ast.parse` on each of the repo's tracked `.py` files. In a throwaway repo with `a.py` = `X = "\["`, `survey --levels` printed `<unknown>:1: SyntaxWarning: "\[" …` for `a.py` and `<unknown>:2933: …` for `.jig/jig.py`. Both have no filename and both are about code jig only reads.
- `[seen]` `.jig/scripts/check.sh` belongs to this repo, not to jig's install: `check_levels_review` (`jig.py:1603`) leaves the split to the repo, and 053c844 changed the file inside a job. Editing it in this job is in scope.
- `[seen]` `import ast` is imported inside `import_edges` (`jig.py:4325`). jig.py has locals named `warnings` (`jig.py:12069` on), so a top-level `import warnings` would be shadowed there.
- `[assumed]` Before 3.12 the same escape is a DeprecationWarning, which `-W error` also fails on. Only 3.13 and 3.14 are installed here. Not load-bearing: the check runs on the owner's Python, which is 3.13 or newer here.
- `[assumed]` A later Python makes the escape a SyntaxError, per the warning's "will not work in the future". Not load-bearing: the fix removes the escape.

## 3. One layer up
- Sibling, `import_edges`: it prints the same warning class for any repo's `.py` file, unattributed (`<unknown>`), during `survey --levels`. The fix silences warnings around that one `ast.parse`. jig reads those files for their imports and has no business linting them.
- Sibling, the check: `check.sh`'s syntax check is the place that should have caught this, and it can't fail on a warning. It gets `-W error` and also covers `scripts/roles_svg.py`, the repo's other Python.
- Existing pattern: `import_edges` already skips a file that fails to parse (`except (SyntaxError, ValueError): continue`). Silencing its warnings extends the same stance: another file's faults are not jig's to report there.

## 4. Workaround or correction
A correction. The docstring becomes a raw string, so the source has no invalid escape. The check fails on any warning, so the next one can't land. A workaround would be a `-W ignore` in the hooks or the skills' command lines, and it would hide the warning only where jig is launched that way.

## Intent
jig.py compiles without warnings on Python 3.12+, `survey --levels` prints no warnings about the files it reads, and this repo's quick check fails on a compile warning in its own Python.

## Done when
- [ ] `python3 -W error -m py_compile plugin/templates/jig/jig.py` exits 0 with empty stderr (on this machine `py -3` for `python3`). That is the report's symptom gone: `python3 -W error::SyntaxWarning plugin/templates/jig/jig.py status` in a repo with this jig.py installed runs with no SyntaxWarning.
- [ ] The check fires: with `"\["` put back into a plain docstring in `plugin/templates/jig/jig.py`, `.jig/scripts/check.sh` exits 2 with `check: jig.py does not compile`. Revert it, and the check passes. Show both outputs.
- [ ] `.jig/scripts/check.sh` compiles `scripts/roles_svg.py` under `-W error` too.
- [ ] Smoke, `structure` section: a `.py` file in the fixture's `src/` holds `"\["`. `$J survey --levels` writes no `SyntaxWarning` to stderr, and the existing levels assertion (`smoke.sh:3880`) still passes, so that file's import edges are still found.
- [ ] `python3 .jig/jig.py queue -- .jig/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh structure` pass.

## Out of scope
- `.jig/jig.py`, the installed copy, keeps the warning until the next release and `/jig:update`. AGENTS.md: `.jig/` changes only by `/jig:update`.
- §1 (`python3` missing on Windows) and §2 (the cp1252 console) of the same report. Each is its own feedback group.
- The template `plugin/templates/jig/scripts/check.sh`: it is a placeholder for any project's language and names no Python.
- Linting the adopting repo's Python for its own invalid escapes. That is its check's job, not jig's.

## Touches
- `plugin/templates/jig/jig.py` (`link_spans` docstring, `import_edges`)
- `.jig/scripts/check.sh`
- `tests/smoke.sh` (`sec_structure`)
- `marketing/FEATURES.md` only if the check's `-W error` counts as a feature row. It is a fix, so most likely not.

## Alternatives considered
- Double the backslashes in the docstring (`\\[`), not `r"""`: rejected because the docstring then shows a regex that isn't the one in the code, and the raw string keeps it copyable. This reason is [seen]: the docstring quotes the call as written.
- Reword the docstring so it doesn't quote the regex: rejected because the quote is what the paragraph explains (why the plain regex is slow). This reason is [seen].
- `-W ignore::SyntaxWarning` in the hook script and the skills' `python3` lines: rejected because it hides the warning only where jig is launched that way and leaves the escape for the Python that makes it an error. This reason is [seen] (`jig.py:892` hook line; the warning text).
- Only fix the docstring, leave the check as it is: rejected because the check printed this warning and still passed for a week (51b139d, 2026-11-16, to now). This reason is [seen].
- Pass `filename=f` to `ast.parse` in `import_edges` so the warning at least names the file: rejected because jig would still lint a repo's code during a docs survey, which isn't its job. This reason is [assumed]: the owner may want it reported. If so, that is a survey finding, not a stderr warning.

## Decisions
- Silence warnings only around the `ast.parse` call, with `warnings.catch_warnings()` and `simplefilter("ignore")`, importing `warnings` inside `import_edges` like `ast` is. It must not be global: a global filter would hide jig's own warnings.
- `-W error`, not `-W error::SyntaxWarning`, in check.sh. It also catches the pre-3.12 DeprecationWarning and any other compile-time warning.

## Roles
spec: tier 2, effort 2
bug: tier 2, effort 1
work: tier 2, effort 3
review: tier 2, effort 2
check: tier 3, effort 4
