---
name: project_gen3_batch
description: "GEN3 = the 24-clip Stanford pilot batch (exact counts 8-19, 15 special situations, spread ball) — BUILT and verified 2026-08-30"
metadata: 
  node_type: memory
  type: project
  originSessionId: be2847d1-15fc-4e21-b323-8eee7ef8d49f
  modified: 2026-08-30T10:02:23.645Z
---

`spot-the-ball-2.0/GEN3/` is the batch for the Stanford piloting programme. The user's
framing was "do not mess this up" — quality is the deliverable, not a nice-to-have.

**Status 2026-08-30: BUILT.** 24 situations, 48 clips in `GEN3/clips/`,
`verify_gen3.py` passes every check, and `recheck` re-probed 3 clips end to end with the
published counts confirmed. Read `GEN3/RESUME.md` rather than re-deriving — it is now a
record of what shipped, with the measurements that each cost an engine run.

**Spec, confirmed with the user 2026-08-26 (do not reinterpret):**
- 24 clips = 12 levels x 2. A level is an **exact** end-frame player count: 8, 9, 10 ... 19.
- "Player" **includes goalkeepers**. Officials render at 2% and never count.
- **15 special situations**: 5 corner, 5 goalkeeper throw, 5 kick-off, plus 9 open play.
- Ball final-frame cell roughly uniform over the 16x6 grid — not the old centre pile-up.
  Achieved: 24 distinct cells, all 6 rows, 15 of 16 columns (GEN1 managed 15 cells with
  20 of 30 finals in one row).
- Format per [[feedback_locked_format_16x6_noname]]: 125 frames @ 25 fps,
  full_visibility + split_1s_4s from ONE render pair.

**Pipeline:** sweep -> shortlist -> plan -> probe -> ballpix -> **select -> render ->
audit (loop until clean)** -> compose -> verify. Selection is a min-cost flow
(`gen3_assign.py`), not greedy, because corners run ~0.03 per match against open play's
~47 and greedy spends the scarce ones on counts open play could have covered.

**Three things that only surfaced when the pipeline was finally run end to end:**
1. The camera offset can push the ball out of the picture entirely (~26.6 px per unit, so
   +-24 puts a centred ball on the frame edge). `detect_ball` divided by zero there;
   ballpix now drops those end frames.
2. Everything before `audit` measures the ball on a PLATE with all 22 players hidden, so
   it is blind to occlusion. The `audit` phase measures the shipped render pair instead
   and requires the ball at both ends, GEN2's rule and GEN2's 3-pixel floor.
3. The spread reweighting oscillated instead of converging because it recomputed the
   penalty from the last solution alone. Accumulated multipliers fixed it.

**How to apply:** clips are gitignored (`*.mov`), as is `GEN3/_cache/`; code, ground truth
and `_review/` contact sheets are tracked. Commit and push as work completes per
[[feedback_auto_commit]]. Supersedes the paused [[project_gen2_batch]]; the coherence
fixes it depends on are in [[project_gen2_v2_incoherent_play]].
