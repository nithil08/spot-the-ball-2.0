---
name: project-goal-clips
description: No shipped clip contains a goal (continuous() rejects them); GOALS/render_goal.py re-cuts goals from the cached GEN3 sweep
metadata: 
  node_type: memory
  type: project
  originSessionId: 30504ec9-03e0-40e4-88df-7f9bd7492682
  modified: 2026-09-20T19:24:21.018Z
---

Every batch — GEN3, GEN3_HARD, GEN2, DRILLS, MATCH_SITUATIONS — gates candidate windows
on a `continuous()` check that rejects the ball crossing a goal line between the posts
(`|x| > 1.0`, `|y| < 0.05`) or teleporting >= 0.35 in one frame. A goal does both, because
the engine respots the ball on the centre circle the frame AFTER the score ticks. So **no
shipped clip has a goal in it** (verified: score constant inside all 24 GEN3 + 24
GEN3_HARD scene graphs; a few are nonzero because the goal preceded the window).

The goals are in the sweep the clips were picked from: `GEN3/_cache/sweep/*.npz` holds 700
cached ~110 s matches, and their per-frame `score` arrays contain **621 goals in 409
matches** — catalogued in `GOALS/goals.csv` (20 Sep 2026).

**How to apply:** to get a goal clip, run `python3 GOALS/render_goal.py list` then
`render <shape> <seed> <score_frame>` — deterministic replay, ~20 s, no new sweep. Cut the
clip to END within a few frames of the crossing: one frame later the ball teleports to the
centre spot and it reads as a jump cut. Rendered picks: `goal_mid_push_s319_f146` (blue
from ~23 m, crosses at 2.0 m), `goal_countR_s317_f362`, `goal_wideR_s343_f332`. `.mov` is
gitignored repo-wide, so the clips stay local; script + CSV are committed.
See [[project_gen3_scene_graph]], [[reference_gfootball_engine_facts]].
