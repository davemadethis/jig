# Deferred: bug-firmware-check-misses

Every finding the job's review rounds didn't take, written by `jig handoff`. The release's retro
settles each with the owner and deletes this file.

| Round | Rank | Finding | Where | Reason [seen/assumed] |
|---|---|---|---|---|
| 1 | optional | `uint8_t g[4] SECTION(ROWS * COLS);`, `WEAK CB(int) g;` and `WEAK CB(int) *g;` count 0, where they counted 1 before | `plugin/templates/jig/process/scripts/elf_ksf_check.py`, `is_prototype` | The text reads the same as a prototype's, `int F(void) WEAK;`, and the spec's rule for parameters decides it [seen] |
| 2 | optional | A trailing upper-case macro holding a cast, an `offsetof`, an alignof times a name, or a `sizeof` of a function pointer reads as a prototype, so its global counts 0, where it counted 1 before | `plugin/templates/jig/process/scripts/elf_ksf_check.py`, `is_prototype` | None appeared in the 6970 C files the reviewer searched, and each needs its own exception [seen] |
| 2 | optional | A call used as a type after another macro and a qualifier, `A(x) volatile CB(int) g;`, counts 0, as before this job | `plugin/templates/jig/process/scripts/elf_ksf_check.py`, `FIRST_CALL` | The spec asks for a call that starts the statement, and this one doesn't [seen] |
