---
name: project_camera_framing_offset
description: "Engine reads GFOOTBALL_CAM_OFFSET_X/_Y to frame the ball off-centre, breaking the grid centre bias"
metadata: 
  node_type: memory
  type: project
  originSessionId: caf3a16e-a5aa-4720-9a18-bca84c26d26e
  modified: 2026-08-09T04:20:32.319Z
---

`match.cpp / UpdateIngameCamera()` (in `~/gfootball_src`, outside the research
repo) reads `GFOOTBALL_CAM_OFFSET_X` / `_Y` in world units and shifts the camera's
framing target, so the ball no longer renders dead-centre in every clip. Added
2026-08-08; `libgame.dylib` rebuilt (backup: `libgame.dylib.backup_pre_camoffset`).
Same kind of engine change as [[feedback_referee_invisible]].

Why it exists: the stock camera centres on the ball, so grid answers collapsed to
the middle — the original 30-clip benchmark used 15/96 cells, 3/6 rows, 20/30 in
row C. This is camera geometry, **not** scenario design; adding drills or moving
play around the pitch does not help, because the camera follows it.

Key facts that are easy to get wrong:
- Unset ≠ `0`. Unset skips the branch and is byte-identical to stock (verified).
  `0` still applies the branch's pitch bound, which is wider than the stock clamp.
- Response is linear only INSIDE the pitch clamp: -26.58 px per world unit in x,
  ~+13.6 px/unit in y. Once the clamp bites, the engine's yaw term couples the
  axes and the ball lands far from the solve (333px out vs 13px for interior).
- Row A is not reachable with natural framing — the camera has to aim from beyond
  the touchline and fills the shot with hoardings.

Generator: `code/spot-the-ball-2.0/data/code/gen_30_spread_code.py` (batch
`data/videos/spread_30_5s_grid_16x6/`). Related: [[reference_ball_ground_truth_diff]],
[[feedback_natural_gameplay_clips]], [[feedback_locked_format_16x6_noname]].
