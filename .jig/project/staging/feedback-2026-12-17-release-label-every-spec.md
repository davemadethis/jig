---
id: 01MA2DFMDGPN3RK8BPN8Z3PACE
target: jig
kind: feedback
change: new
destination: a fix in jig
source: the hubnode / 2026-12-17
from: jig
jig_version: 43ba06efd0a0
---

# Rig marks every waiting spec as maybe built after a release, and so shows no waves

The owner, 2026-12-17, on the hubnode's account of both effects (every waiting spec labelled, and those specs kept out of waves): "that is not the behavior we want". On reporting it: "agreed it's a bug that needs reported and fixed, you can stage it for the next scope, quality-of-life". It is held in 1.0.0/quality-of-life. It belongs with the other staged feedback reports, for `/jig:fix` to group.

## Symptom

`jig rig` in the jig repo on 2026-12-17, after v0.22.0, listed 26 specs under Can start now. Every one carried the label "in v0.22.0, and no handoff note names it: if it was built, delete it", and every one was its own group. `jig rig --json` gave `waves: 0`, though the 1.0.0/build scope holds 11 specs.

## Why

"In the release" here is no roadmap hold and no wait. It means only that the spec's file is in the newest release tag's tree. Rig reads that as a hint the spec may already be built: it labels the spec and keeps it out of waves. But a spec is committed on trunk before it is built, so every spec waiting at release time is in the tag's tree, and the hint fires on all of them.

## Done when

- After a release, a spec that is merely waiting carries no "maybe built" label and is not kept out of waves: a scope holding two or more of them is a wave.
- Interpreted (the hubnode's, not the owner's): whether rig keeps any "maybe built" warning at all, and what signal it would read, is for the fix to decide. Today's signal (the file is in the tag's tree) cannot tell a built spec from a waiting one, so it cannot be kept as it is.
- Interpreted: a smoke test runs rig after `jig release` in a repo with two waiting specs in one scope and finds one wave and no label.
