---
name: reference_people_in_frame_counts
description: "Exact per-frame player headcounts exist for the 30_1s_visible_4s_invisible batch, via a per-slot hide-and-diff render"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 4f6a2e60-7bfe-4752-8742-6f214272db28
  modified: 2026-08-26T20:20:52.243Z
---

Per-frame "how many players are on screen" is solved exactly for the
`30_1s_visible_4s_invisible` batch — median 16 of 22, middle half 15-18, range 7-20,
flat across the 5 s. Outputs in that batch dir: `people_in_frame.png`,
`people_per_frame.csv`, `people_per_second.csv`, `people_in_frame_summary.json`,
`people_in_frame_check.png`, raw `_people_counts/vis_seed*.npz` (gitignored).
Scripts: `experiments/nithil_work/count_people_{render,report,check}.py`.

Method (extends [[reference_ball_ground_truth_diff]]): replay each seed once per player
slot with that slot at 2% render scale via `GFOOTBALL_HIDE_SLOTS`
([[reference_player_invisible_feasibility]]) and diff against the normal render — the
changed pixels are exactly that player's. Colour/jersey segmentation was tried first and
does NOT work: night-lit clips hide dark kits, and clips showing the stands count ad
boards as people (counts above the 22 ceiling).

Two gotchas worth keeping:
- The engine alternates the kick-off side on every `env.reset()`, so a second reset in
  the same process replays a DIFFERENT match. Use a fresh env per render pass.
- Name captions come from the `GFOOTBALL_FONT` env var, not from the bundle's
  `media/fonts`. Set `GFOOTBALL_FONT` to the noname bundle's blank font or renders will
  not match the cached frames ([[feedback_locked_format_16x6_noname]]).

Interactive version: https://claude.ai/code/artifact/0b3c3628-38df-452b-b532-4e048c70e0e2
