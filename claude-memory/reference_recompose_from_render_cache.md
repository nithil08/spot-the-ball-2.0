---
name: reference-recompose-from-render-cache
description: "Change a clip's overlay without re-rendering — recompose from _cache, and verify byte-for-byte"
metadata: 
  node_type: memory
  type: reference
  originSessionId: ad48285e-10d6-4c92-831b-6887812287ad
  modified: 2026-10-02T18:49:10.965Z
---

**Any change that only touches the OVERLAY — grid, captions, start circle — is a
recompose, not a re-render.** The raw engine passes are cached and survive:

* `GEN3_HARD/_cache/renders/<match>_<start>_<end>_{vis,inv}.npz` — 20 GB, 82 pairs
* `INTRO/_cache/raw/<clip>_{vis,inv}.npy` — 3.4 GB, mmap these, they are 921 MB each

`cmd_compose` is just: load the pair -> `compose_pair` -> `write_clip`. So a variant costs
minutes of ffmpeg instead of an overnight engine run, and the frames are *the same pixels*
that produced the shipped clips. Done 2 Oct 2026 for the unlabelled grid (below).

**Always add a `verify` mode, and run it first.** Recompose with the ORIGINAL settings and
compare to the shipped clip with `read_bytes() ==`. `frames_to_mov` is deterministic, so
this passes **byte for byte** — it did on all 48 GEN3_HARD clips and all 4 intro clips.
That is what licenses "only X changed"; without it you are asserting it. See
`GEN3_HARD/gen3_nolabel.py` and `INTRO/intro_nolabel.py`.

**Do not try to prove the change by diffing decoded frames.** Two separate h264 encodes
differ by thousands of pixels spread over the whole frame, so a pixel diff shows nothing
useful. Diff a *targeted* quantity instead — for the captions, solid-yellow pixels in the
label gutters (6,079 -> 2 across 24 frames); for the ball, a box-sum peak at the
ground-truth position.

## The unlabelled grid

`build_grid(labels=False)` in `MATCH_SITUATIONS/grid.py` draws the lines with no A-F /
1-16 captions; `compose_pair(..., labels=False)` passes it through. Default is `True`, and
every other caller passes no argument, so nothing else moved.

It exists because the **interactive human experiment takes a click, not a typed cell
name** — nothing to read, so the captions are just occlusion over the top-left of the
pitch. Lines are unchanged, so `cell_of()` and `ground_truth.csv` score both versions and
the two are the same clip. Published alongside (never replacing) the labelled set — see
[[reference-cicl-stanford-soccer-repo]]. Model prompts still need the labelled clips,
since they ask the model to read the cell name off the frame
([[reference-model-prompts]]).
