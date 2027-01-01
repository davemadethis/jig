# Survey

The survey compares a repo with the shape jig expects, and prints where they differ. It is how you see
what bringing a repo onto jig would take, and later how you catch what has drifted. It refuses nothing, and changes nothing but a missing [roadmap](roadmaps.md#what-a-roadmap-holds), whose empty structure it commits on trunk.

## What it lists

- Documents that aren't in their [home](pages.md#homes), with where each goes, and the commit and job
  that added it.
- An always-loaded file that has grown too long, and pages off the
  [page contract](pages.md#the-page-contract) or on the wrong level.
- Code in no [system](systems.md), systems with no tests and no `check`, and pages that cover no code.
- Where the map names the repo's [test runners](systems.md#what-runs-the-tests): test files no system names, globs
  that match no file, and `tests` entries no runner takes, or takes only some files of.
- Paths a page names that trunk no longer has.
- A missing one of the [three folders](interoperability.md#three-folders), and a required key the config
  lacks.
- Checks the repo's config asks for and its `check.sh` doesn't run, such as `jig schema check`.
- Each line of `check.sh` that goes on when its tool is missing, so a check that ran less would pass.
- With no `check.sh`, the systems whose tests nothing runs.
- The last two complete checks each using about one of the cores they held.
- How parallel work is coordinated today, and what each part of that becomes in jig.

It reads a page's place from the repo itself: the files it covers, a structure map, CODEOWNERS, the
package manifests and the imports. What the evidence doesn't settle it lists for you to
answer, and an answer is [kept](pages.md#findings), so the next survey doesn't list it again.

## Commands

- `python3 .jig/jig.py survey` inventories the repo against the jig shape, says which commit and job added each file it asks you to place, and lists each path a page names that trunk no longer has.
