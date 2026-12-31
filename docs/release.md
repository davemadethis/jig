# Release

A release turns trunk into a version someone can install. Every repo ships its own way, so jig runs the
repo's own script, and keeps to itself what must hold for any release: that nothing is left undecided,
that the promised files came out, and that a tag names one commit.

## Building one

`python3 .jig/jig.py release` runs the repo's
own `.jig/process/scripts/release.sh`. That could build a plugin file for one repo, or a `.dmg` and an
`.exe` for another. jig checks that the files it promised came out, then tags `vX.Y.Z`. After
the tag, `.jig/process/scripts/publish.sh` sends it out.

The first time, `/jig:release` asks what the repo builds and writes the script with you.

What a release changed is the changelog at the repo's root, in Keep a Changelog's shape: a line per
change under `## Unreleased`, which the release turns into the version's heading.

## What it waits for

A release runs in the trunk checkout with nothing uncommitted. A release is refused while anything
is still [staged](staging.md), until a complete check that ran everything has passed on trunk's tip, and while a
`.jig/product/cites.json` row is changed, missing, behind or not reached, or the file has the wrong shape.
A check that [carried a test over](reviews.md#trunks-check) or skipped an optional step didn't run everything:
`jig queue --full --again` does. Pages changed since don't matter, and a repo with no `check.sh` owes none. The
[privacy search](privacy.md) runs before the build, so a push it would refuse is known before the tag is made.

## The retro

While deferred findings wait, or a milestone finds workarounds in the code, `jig release` also waits for
the version's retro, `.jig/process/retros/vX.Y.Z.md`. `/jig:retro` writes it with you: it settles each
finding, deletes its file, and for each workaround says keep, with why, or fix.

## Hazards

The config lists what the product could harm and who relies on it ([Data](data.md#the-config)). When a
release would reach more people than the last one did, each listed hazard has to be answered first: the
privacy search has to find nothing in trunk's history, a database has to have been
[restored](data.md#releases-and-restores) since the last release, and you sign off each of the others.
On your word `--force` releases past a hazard, a staged file or an owed check, and the release commit
names each hazard and check passed over.
