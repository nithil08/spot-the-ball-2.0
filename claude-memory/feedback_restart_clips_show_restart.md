---
name: feedback-restart-clips-show-restart
description: A clip labelled corner/kick-off/GK-throw must OPEN at or before the restart — never after it
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 30504ec9-03e0-40e4-88df-7f9bd7492682
  modified: 2026-09-21T17:02:07.191Z
---

A clip labelled with a restart has to show that restart happening. The user rejected GEN3
clip_09 on 21 Sep 2026: labelled `corner`, but it opened with the ball already bouncing in
the six-yard box — "it says it's a corner kick but fails to actually start from the
corner". They noted this had been hit and fixed before, so treat it as a standing rule,
not a one-off.

**Why:** the situation label IS the task for a classification clip; a corner whose corner
already happened is mislabelled data, not just an ugly cut.

**How to apply:**
- The rule in code: a picked window's `start` must be `<= anchor` (the delivery — the
  first frame the ball moves after the respot). `verify_gen3.py` now fails the batch on
  `start > anchor`, in both GEN3 and GEN3_HARD.
- The bug that caused it: `_candidates` based the window at `anchor - LEAD` and then slid
  it up to `SLIDE = 50` frames LATER. Sliding can only move the delivery earlier in the
  clip, so any slide past `LEAD` pushed the restart out of the front. Both batches were
  rebuilt 21 Sep 2026; see `GEN3/RESUME.md` "The slide-cap bug".
- Not the same thing, and still open: `GEN2/02_corner_kicks_v2` clips open 22-40 frames
  late BY DESIGN, to satisfy a 10-visible-players-in-every-frame occupancy floor that
  GEN3 does not have. Opening at the arc gives 4-7 visible players. If the user wants
  those corners re-cut too, that floor is the thing to renegotiate.
See [[project_gen3_batch]], [[project_gen3_hard_batch]].
