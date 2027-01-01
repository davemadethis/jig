# Systems rules

## Systems

A repo is a tree of **systems** and their **subsystems**, what others call *components*,
*modules* or *packages*. Each system owns three things: its code, its tests and its page.
A fact with a rule for how it is written (a name, an id, a path's layout, an amount) has one owning
system, whose code is its only writer and whose page names that writer; other systems call
it. It becomes an invariant (`rules-docs.md`, Promises) only once a test or a step of the check
script holds it. A change is described, tested and documented by the systems it touches, and by nothing else.

A subsystem is a system inside a system (`rules-docs.md`, Documentation, says when a part is one).
The tree is two levels deep unless the owner approves a deeper one in `deep_subsystems`.

## The map

`.jig/product/systems.json` maps the tree. It is the board's, written on trunk only (R5):

```json
{
  "systems": {
    "storage": {
      "page": "docs/storage/storage.md",
      "code": ["server/storage.py", "server/migrations/**"],
      "tests": ["tests/test_storage.py", "tests/test_schema.py"],
      "subsystems": {
        "migrations": {"page": "docs/storage/migrations.md", "code": ["server/migrations/**"], "tests": ["migrations"]}
      }
    },
    "api": {"page": "docs/api.md", "code": ["server/api/**"], "tests": ["tests/api/**"], "depends": ["storage"]}
  },
  "test_files": [{"files": ["tests/**/test_*.py"], "run": "pytest -n \"$JIG_QUEUE_WIDTH\" {files}"}],
  "boards": [], "deep_subsystems": {}, "not_docs": []
}
```

- `page`: the system's page, in either form (`rules-docs.md`, Documentation). A page is one system's.
- `code`: globs of the files it owns. Any file may be code here, config such as `sdkconfig` included.
- `tests`: the tests that guard it, as test files or globs (`tests/test_*.py`, not `tests/*.py`: a
  shared helper needs no entry), or the names of a suite's sections until they are split into
  files. jig remembers a test by its path, or its entry here. A test asserting a whole system's facts
  (a schema, a route table) is listed here. So is a page or a fixture a test reads: a change to it runs
  these tests, and it is never one to run, so a system that lists only pages names no tests.
- `check`: a command that guards it and isn't a test file (a firmware build, a simulator), or
  `{"cmd": "<command>", "timeout": <seconds>}`. It runs beside the test files, never in their place.
- `depends`: the systems whose change can break this one, by name. Tests that import a changed file
  run whatever this says. Write it where a tie shows in no import jig reads (What imports don't show).
- `subsystems`: the same shape, one level down.
- `frozen`: `true`, or no key: the code of the system and its subsystems changes only on the
  owner's waiver (`rules-jobs.md`, R9). Taking the key out, on the owner's word, unfreezes it.
- `tables`: in a repo whose config sets `data`, the tables and views it owns, each `{"shape": "table" | "dataset", "spec": "<spec name>" | "adopted"}`: the shape the owner
  gave it and the spec that added it, or `adopted` for one held when the repo took the data rules
  (`rules-data.md`, D10). The hubnode writes a table's line on the owner's answer.

The optional `test_files` says where the repo's test files are and what runs them, for `jig check`
(`rules-workflow.md`, What a run records). Each entry is one runner: `files`, globs; `run`, its command from
the repo's root, which gets the files due where `{files}` stands; and a `timeout` in seconds, two hours
when unset. A file two entries match is the first's. jig trusts a runner to run each file it is handed:
one that reads them as patterns needs its by-path option (`jest --runTestsByPath`). A `tests` entry no runner takes is run by hand; where one takes
some of an entry's files, the others are helpers and owe nothing. `check.sh --full` runs every file
`test_files` matches and every `check`, by the repo's own command: a release counts nothing else.

`boards`, `deep_subsystems` and `not_docs` are in `rules-docs.md`, Documentation. The optional `genres`
lists a metarepo's genre folders (Genre folders there), and `guides` the guides that span systems, each
`docs/<name>.md` (Homes there). The hook refuses a key jig doesn't know, a value of another shape, a
system without `page`, `code` and `tests`, a page two systems claim, `genres` in another kind's map, and
`test_files` or `check` in a repo with no `check.sh`.

## What follows from it

- `jig systems <system, page or path>` prints a system's page, code, tests, subsystems, what
  it depends on and what depends on it, or the systems claiming a path.
- `jig reading-list <files>` prints the systems those files belong to, with their pages and
  tests, then the pages to read first.
- `jig next` and `jig gate` name the tests of the parts a job changed that have no pass: the changed
  systems' tests and `check`, then each test file that imports a changed file. What only `depends` on them is trunk's (`rules-workflow.md`, Two levels of check).
- The handoff's fold-in asks each page whose system's code the change touched
  (`rules-handoff.md`).

## What imports don't show

jig reads the imports of the test files alone: Python's, a relative path in JavaScript and TypeScript,
and a quoted include in C. A test counts as importing each `conftest.py` above it. An import jig can't
read adds nothing and stops nothing. A test outside `test_files`, or one neither the map nor an import
ties to the change, is left to a later complete check. So list the test in the system it guards, and a
gate runs it, or write `depends`, and a change ends its kept pass, where it leans on code by any of these:

- a shortened path a build tool resolves (`@/x`);
- a name loaded while the program runs;
- a program it starts;
- a C source file behind the header the test includes;
- a language jig doesn't read.

## What the map leaves out

`jig survey` lists, and the hook refuses where a commit adds one:

- a code file in no system's `code` or `tests`. A file a system's `code` claims is code, whatever its
  ending or folder; any other is when its ending is in the map's `code_endings` (`[".ts", ".css"]`),
  or, where the map has none, in jig's default list (`.c .h .cpp .ino .rs .ts .tsx .js .jsx .py .go
  .swift`). The repo's own tooling, in `scripts/`, `tools/` or `ci/` at its root, needs no system, nor
  do tests, vendored and built files, at any depth. Fold-in asks about none of them;
- a system with no tests and no `check`. One whose name, page or any of whose `code` globs trunk's map
  holds is not new, so moving it under a parent, or moving its page, asks for none.

An unclaimed product file's ending that `code_endings` doesn't list is an `ending` finding of `jig
survey` (`ending:.css`), answered once (`rules-docs.md`, The findings record): list it in `code_endings`,
and the hook refuses a new file with it in no system; or record the owner's exception that it is not
code. The key replaces the default list, so write the full list survey prints. No file
under `docs/` is one. Fold-in asks about an unanswered one with an `ENDING` line; the hubnode
answers it on trunk.

`jig survey` alone lists the frozen systems, a page covering no code (trunk names a system before a job
writes its code), and where `test_files` and `tests` don't meet.
