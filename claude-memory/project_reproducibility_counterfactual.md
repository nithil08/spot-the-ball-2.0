---
name: project-reproducibility-counterfactual
description: GEN3 clips verified bit-exact reproducible; counterfactuals must branch at frame 0 (engine refuses mid-play intervention)
metadata: 
  node_type: memory
  type: project
  originSessionId: c270b66e-48fa-4922-880d-4a275beabdd1
  modified: 2026-09-16T18:52:46.240Z
---

Verified 9 Sep 2026 over all 24 [[project_gen3_batch]] clips, 81,180 replayed steps
(`GEN3/verify_reproducible.py`, results in `GEN3/clips/reproducibility.csv`).

**Play is a pure function of `(scenario source, game_engine_random_seed,
physics_steps_per_frame)`.** Camera offset, `GFOOTBALL_HIDE_SLOTS` and the asset bundle
are provably render-only — replaying at a different offset with two players hidden gives a
bit-identical observation log. So hide-slots is NOT a counterfactual knob (see
[[reference_player_invisible_feasibility]]).

**Counterfactuals must branch at frame 0.** Measured (`GEN3/counterfactual_probe.py`):
- 11 v 10 roster removal works and is deterministic, but diverges from the factual at step 8.
- Rebuilding a scenario from logged positions is far too lossy to restart mid-play —
  `AddPlayer` carries no velocity/ball-height/possession; 22.4% possession agreement.
- `get_state`/`set_state` restores bit-exactly and is **50x faster than replaying the
  prefix** (0.5 s vs 25.4 s to frame 2310) — useful as a fast-forward — but rejects any
  changed scenario *or* env config with a **fatal abort (signal 11, uncatchable)**.

**Why:** counterfactual study design has to be "two matches from one seed, compared from
kick-off", not "the same clip minus a player".

**Whole-clip rebuild, not just the play (16 Sep 2026).** `GEN3/reproduce_clip.py <clips>`
rebuilds a clip end to end from the two tracked recipe files only (`ground_truth.csv` +
`reproducibility.csv`) — re-emits the scenario from `SHAPES`, replays from frame 0, takes
both render passes fresh, re-burns grid/circle/split — and diffs it against what shipped
at three levels: play sha, raw frames pre-encode, and both `.mov`s decoded back to RGB.
Clips 01-03: identical at every level, ground truth included, and the `.mov` files come
out **byte-identical** (this ffmpeg build stamps no creation time). Report in
`GEN3/_repro/COMPARISON.md`. The vis and inv passes MUST be separate processes —
`use_bundle` only bites before the engine loads.

**How to apply:** run `python3 verify_reproducible.py check` after any engine rebuild or
edit to `SHAPES` — a changed scenario is otherwise invisible. Probe `set_state` only in a
throwaway process.
