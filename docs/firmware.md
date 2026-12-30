# Firmware

Firmware runs on a board jig can't see, in memory that runs out without warning. So a repo that builds it
gets three things: a page for each board, rules for the code, and a check of the built image.

## Board pages

`/jig:hardware` writes a board's page from a definition you give it, a spec sheet or a wiring doc, and
never from the code: a page copied from the code would always agree with it and catch nothing. The page
lists the board's parts, and says for each whether code has driven it on the real board. The map lists
each board's page under `boards`, and the gate refuses a branch that changes a board's build files when
no board page covers them.

## The firmware check

`.jig/process/scripts/elf_ksf_check.py` reads the repo's C files and the built image. It fails on an image
over its flash or RAM budget, on the call the heap grows by, on `double` arithmetic where the
hardware has only single precision, and on a C file too tangled to test. What it can't judge it prints
as not checked, and that is the reviewer's to read. It runs once its step in `check.sh` is uncommented.
The rules, each with its reason, are in `.jig/process/rules/rules-firmware.md`.
