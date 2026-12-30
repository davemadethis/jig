---
id: 01MB2S8YYV1196D1W5RGZKRTYC
target: jig
kind: spec
change: new
destination: .jig/project/specs/bug-update-page-advice.md
source: the owner / 2026-12-30
---
# `jig update` advises on a head's pages before it knows the repo is a head

Source: the third review of `bug-update-one-commit`, 2026-12-30. The owner, 2026-12-30: "Add the job", answering "Add a small job for the false page moves in jig update?"

Rests on: none

Build after `bug-update-one-commit`

## Intent
While a repo's config still holds a removed family key, `jig update` gives no advice and acts on no recorded answer that depends on what the repo is, and says to run it again once the key is gone.

## Why
1. Why does it advise a wrong page move? It takes pages that sit in their genre folders for pages outside the docs tree.
2. Why? `load_genres` loads genres only where `is_meta` holds, and that reads `docs_only`, which the config doesn't say yet.
3. Why is it asked then? The keys are moved by hand after the update's commit, and the dry run lists the pages before it.

## Givens
Read and run at bb7e5003, the head of `bug-update-one-commit`, in throwaway clones of two heads on jig that still hold `kind`, `meta` and `paras`.
- [seen] In the first, whose map declares three genres, the dry run is 377 lines. It proposes 13 `git mv`s of pages out of their genre folders, under "outside the docs tree", each followed by every line that names the page, and calls two pages "below a subsystem". With the keys taken out and `docs_only: true` set, the same run is 75 lines and proposes none of them.
- [seen] There, it also leaves out what is true: ten pages off the page contract show only once the keys are gone.
- [seen] In the second, whose pages sit elsewhere, no wrong move is printed. A page in its genre is listed as having no home, and 13 findings show only once the keys are gone.
- [seen] The moves come from `home_findings`, not from `project_review`, which the review named.
- [seen] An answer the owner recorded as `approved` for such a move is carried out by `jig update --apply`: `approved_moves` reads the same findings, and the guard that leaves a head's moves to a job is `is_meta`, false there. Run at 1c803719 in a throwaway head holding `kind: meta`: `--apply` moved `docs/eco/shared/shared.md` to `docs/shared/shared.md`, out of its declared genre.
- [seen] There, `--apply` also drops recorded answers: `approved_moves` returns each approval and deferral whose finding no longer fires, `carry_out` deletes them from the config, and a finding true only of a head doesn't fire yet. In the same run it dropped `contract:docs/eco/other.md`, recorded as deferred.
- [seen] `bug-update-one-commit` already holds back the glossary's form with the test `unmoved_family` makes, and nothing says to run update again.

## Done when
- [ ] While the config holds a removed family key, `jig update` prints nothing from `home_findings` or `project_review`, nor the glossary's form. In their place it prints one line: the pages and the glossary are read once those keys are gone, so run it again after that commit (smoke, `families`). Source: the Givens
- [ ] There, `jig update --apply` carries out no page move, an approved one included, and drops no recorded answer. It says both wait for the same commit. With an approved move and a deferral recorded, both are in the config after it (smoke, `families`). Source: the Givens
- [ ] Once the keys are gone, the next run lists the pages' findings as it does today, and the line is gone. A repo with no removed key prints what it prints today (smoke, `families`, `update`). Source: the Givens
- [ ] One test in `cmd_update` decides all of it. `glossary_out_of_form` loses its own copy. Source: `AGENTS.md`, simplicity
- [ ] `CHANGELOG.md`, Unreleased, Fixed, says so in a line of its own, under the one `bug-update-one-commit` wrote about the glossary. Source: AGENTS.md
- [ ] `python3 .jig/jig.py queue -- .jig/process/scripts/check.sh` and `python3 .jig/jig.py queue -- bash tests/smoke.sh update families metarepo` pass. Source: AGENTS.md

## Out of scope
- Reading `kind: meta` as `docs_only: true`: no removed key is read for its meaning, only listed.
- `jig survey` in such a repo: every commit there is refused until the keys are gone, and the refusal says so.

## Touches
- `src/jig/update/update.py`, `src/jig/update/review.py`, and `plugin/templates/jig/jig.py`, built from them
- `tests/smoke.sh`: `families`, `update`
- `CHANGELOG.md`

## Alternatives considered
- Load the genres from the old keys: rejected because it gives a removed key a meaning again, and each other reader of `docs_only` would still answer the other way. This reason is [seen].
- Hold back `project_review` alone, as the review proposed: rejected because the moves come from `home_findings`. This reason is [seen].

## Decisions
- Interpreted: holding back a true finding with the false ones is right. The next run prints it, and until the keys are gone no commit that fixes it is taken.
- Interpreted: the changelog's text is a line of its own, not folded into the earlier one: R3 lets a job add lines to `CHANGELOG.md` and rewrite none.

## Roles
drafter: tier 2, effort 2
investigator: tier 2, effort 1
worker: tier 2, effort 3
reviewer: tier 2, effort 2
checker: tier 3, effort 4
publisher: tier 2, effort 2
