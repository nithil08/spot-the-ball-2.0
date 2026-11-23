---
name: reference-ball-ground-truth-diff
description: How to get EXACT ball pixel/grid-cell ground truth for a rendered gfootball clip
metadata: 
  node_type: memory
  type: reference
  originSessionId: 15a6a77e-401c-4ca8-9a8f-769ba9e3262a
---

To get exact ground-truth ball location on any rendered gfootball frame (not a VLM
guess): render the identical simulation state twice — once with the `noname` bundle
(ball visible) and once with `noname_ball_invisible` (ball minimised to invisible) —
then diff the two frames. The ball is the only thing that changes, so the changed
pixels give its exact pixel position; map pixel -> grid cell.

Determinism: `11_vs_11_stochastic` with fixed `game_engine_random_seed` and empty
actions `env.step([])` (no reset mid-run) is fully deterministic, and the asset
bundle only changes rendering, not physics — so the two passes line up frame-for-frame.
Bundle must be selected (use_bundle) BEFORE importing gfootball, so the two passes are
separate processes/mode flags.

Detection detail: within the diff mask, prefer bright (near-white) pixels so you pick
the ball highlight, not its dark shadow. Works even at ~5 changed pixels.

Reference impl: `experiments/nithil_work/gen_natural_30_clips.py` (modes visible /
invisible / groundtruth). Batch: `results/natural_30_5s_grid/`. Relates to
[[feedback-natural-gameplay-clips]] and [[feedback-invisible-definition]].
