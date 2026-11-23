---
name: reference-player-count-probe-resolution
description: "The solo player-count probe must run at FULL resolution and count body pixels, not shadow — half-res got 9 of 24 GEN3_HARD counts wrong"
metadata: 
  node_type: memory
  type: reference
  originSessionId: c6a732c9-b1fb-455e-8b62-9bd98be00729
  modified: 2026-09-23T06:11:18.131Z
---

The 23-pass solo probe (plate with all 22 hidden, then one pass per player, diffed) is
exact only if it runs at **full resolution** and separates **body pixels from shadow**.

GEN3_HARD's `probe`/`trace` ran at `down=2` with a 40-changed-pixel floor — about 160
pixels at full size. Re-measured on 22 Sep 2026, **9 of its 24 published final-frame
counts were wrong**, in both directions:

* too low (6 clips): a body clipped by the frame edge leaves fewer than 160 px, so a
  player who is plainly in shot was not counted;
* too high (clip_04 9→7, clip_13 14→12): a player standing OUTSIDE the camera frustum
  still casts a shadow INTO the shot, and that shadow clears the threshold.

`GEN3_HARD/verify_final_frame.py` is the corrected measurement: full resolution, keeps a
per-player pixel mask, splits body from shadow (shadow = strictly darker than the plate
with max channel delta < 60). Cost is the replay, not the render, so it is ~2 h for 24
clips across 3 shards. `review_gen3_hard.py` turns it into `_review/clip_review.csv`,
`CLIP_REVIEW.md`, the counts chart and `annotated/clip_XX.png` — the final frame with a
numbered box on every person counted, which is what makes a count checkable by eye.

Two definitions exist and the difference is real (a 16×9-px sliver of a keeper at the top
edge): **people in shot** = any body pixels (the chosen answer-key rule), **clearly
visible** = ≥120 body pixels. State which one a batch uses. See
[[project-gen3-hard-batch]].
