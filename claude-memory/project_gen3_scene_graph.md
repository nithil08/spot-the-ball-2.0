---
name: project-gen3-scene-graph
description: "GEN3 ships per-frame JSON scene graphs (world-space, free); pixel-space \"who is in shot\" is NOT derivable without a 23-pass probe"
metadata: 
  node_type: memory
  type: project
  originSessionId: 7ce3ab26-6aff-493b-bfd5-118f276da630
  modified: 2026-09-09T22:25:08.249Z
---

`GEN3/scene_graph.py` exports every clip's full game state per frame to
`GEN3/clips/scene_graphs/clip_01..24.json` (~400 KB each, 9.4 MB total). All 22 players
(id, team, slot, role, keeper flag, x/y, vx/vy), ball xyz + velocity, possession, game
mode, score, nearest player to ball, team centroids, plus the seed/hashes from
[[project_reproducibility_counterfactual]]. It slices the cached sweep log, so **no engine
run** and exact rather than inferred. `--hide-ball-after 1.0` withholds the ball at the
same cut `split_1s_4s` uses — needed so a symbolic eval doesn't hand over the answer.

**Why:** intended for testing models on scene-graph input vs video, to separate perception
from reasoning.

**How to apply:**
- Player PIXEL positions, and therefore *which players are in shot*, are NOT in the JSON
  and cannot be derived — the camera tracks the ball and `solve_offsets` calibrates the
  BALL only. That needs the 23-pass hide-and-diff probe widened from end frames to all
  frames (~23 replays/clip, ~30 min sharded). Not built yet.
- **Frame indexing:** loop index i carries `log[i]`; a clip's first frame is `log[start]`,
  last is `log[end-1]`. Reading `log[start-1]` is the bug that mislabelled clip_23's
  starting team — invisible except at a possession change on the cut.

Also locked into the spec (see [[feedback_locked_format_16x6_noname]]): of the two clips at
each count, **one starts with blue (team A) and one with red (team B)**, 12/12 overall —
enforced inside the `gen3_assign` flow, checked by `verify_gen3.py`.
