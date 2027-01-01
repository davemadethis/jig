# Systems rules

## Systems

A repo is a tree of **systems** and their **subsystems**, what others call *components*,
*modules* or *packages*. Each system owns three things: its code, its tests and its page.
A fact with a rule for how it is written (a name, an id, a path's layout, an amount) has one owning
system, whose code is its only writer and whose page's body names that writer; other systems call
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
  "boards": [],
  "deep_subsystems": {},
  "not_docs": []
}
```

- `page`: the system's page, in either form (`rules-docs.md`, Documentation). A page is one system's.
- `code`: globs of the files it owns. Any file may be code here, config such as `sdkconfig` included.
- `tests`: the tests that guard it, as test files or globs, or the names of a suite's sections
  until the repo splits them into files. jig remembers each test by that name: its path, or its
  entry here. A glob here names test files, and a helper they share needs no entry:
  `tests/test_*.py`, not `tests/*.py`. A listed file that isn't code (a page, a fixture) is what a
  test reads, never a test to run. A test asserting a whole system's facts (a schema, a table's
  columns, a route table) is listed here, so a change to the system runs it.
  A page a test reads is listed here too, so a change to it runs these tests, and a system that lists
  only pages names no tests.
- `depends`: the systems whose change can break this one, by name. Tests that import a changed file
  run whatever this says. Write it where a tie shows in no import jig reads (What imports don't show).
- `subsystems`: the same shape, one level down.
- `frozen`: `true`, or no key: the code of the system and its subsystems changes only on the
  owner's waiver (`rules-jobs.md`, R9). Taking the key out, on the owner's word, unfreezes it.
- `tables`: in a repo whose config sets `data`, the database tables and views the system owns,
  each `{"shape": "table" | "dataset", "spec": "<spec name>" | "adopted"}`: the shape the owner
  gave it and the spec that added it, or `adopted` for one the database held when the repo took
  the data rules (`rules-data.md`, D10). The hubnode writes a table's line on the owner's answer.

`boards`, `deep_subsystems` and `not_docs` keep their meaning (`rules-docs.md`, Documentation).
In a metarepo, the optional `genres` lists its genre folders under `docs/` (`rules-docs.md`, Genre
folders); the hook refuses it in another kind's map. The optional `guides` lists
the guides that span systems, each `docs/<name>.md`: a guide covers no code, so it is no system
(`rules-docs.md`, Homes). The hook refuses a key jig doesn't know, a value of another shape, a
system without `page`, `code` and `tests`, and a page two systems claim.

## What follows from it

- `jig systems <system, page or path>` prints a system's page, code, tests, subsystems, what
  it depends on and what depends on it, or the systems claiming a path.
- `jig reading-list <files>` prints the systems those files belong to, with their pages and
  tests, then the pages to read first.
- `jig next` and `jig gate` name the tests of the parts a job changed that have no pass: the changed
  systems' tests, then each test file that imports a changed file. A change to a subsystem changes its
  system too. What only `depends` on them, and the complete suite, are trunk's (`rules-workflow.md`, Two levels of check).
- The handoff's fold-in asks each page whose system's code the change touched
  (`rules-handoff.md`).

## What imports don't show

jig reads the imports of the test files alone: Python's, a relative path in JavaScript and TypeScript,
and a quoted include in C. A test counts as importing each `conftest.py` above it. An import jig can't
read adds nothing and stops nothing. So list the test in the system it guards, and a gate runs it, or
write `depends`, and a change ends its kept pass, where a test leans on code by any of these:

- a shortened path a build tool resolves (`@/x`);
- a name loaded while the program runs;
- a program the test starts;
- a C source file behind the header the test includes;
- a language jig doesn't read.

## What the map leaves out

`jig survey` lists, and the hook refuses where a commit adds one:

- a code file in no system: a product source file no system's `code` or `tests` claims. What is
  code is declared, never guessed from a file's shape: a file a system's `code` claims is code,
  whatever its ending or folder; any other file is code when its ending is in the map's
  `code_endings` (`[".ts", ".css"]`), or, where the map has none, in jig's default list (`.c .h
  .cpp .ino .rs .ts .tsx .js .jsx .py .go .swift`). The repository's own tooling, its build, CI,
  release and dev scripts, lives in `scripts/`, `tools/` or `ci/` at the repo's root, where it is
  no product code and needs no system; so do tests, vendored and built files, at any depth.
  Fold-in asks about none of them;
- a system with no tests. A system is the code it claims: one whose name, page or any of whose
  `code` globs trunk's map holds is not new, so moving it under a parent, or moving its page,
  asks for no tests. A move that renames it and changes its globs in one commit reads as new.

An ending of product files no system claims that `code_endings` doesn't list is proposed by
`jig survey` as an `ending` finding (`ending:.css`), answered once (`rules-docs.md`, The findings
record): list the ending in `code_endings`, and from then on the hook refuses a new file with it
in no system; or record the owner's exception that it is not code. The key replaces the default
list once written, so a map with none writes the default endings that are code beside the new
one, as survey and fold-in print it. A page (`.md`), and any file under `docs/`, is the docs
tree's, never an ending. Fold-in asks about a changed file whose ending is unanswered, with an
`ENDING` line; the hook refuses nothing for it. The hubnode answers it on trunk, in
`systems.json` or the findings, and the line says which.

`jig survey` also lists the frozen systems, and a system's page covering no code: its `code`
globs match no file. The hook doesn't refuse it, so a new system is named on trunk before its code
exists: the hubnode adds it to `systems.json`, and the job that writes its code commits.

Survey lists a system whose tests are an empty list until the owner fills it, and the hook
refuses only a system the commit adds.
