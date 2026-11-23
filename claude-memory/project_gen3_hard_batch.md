---
name: project-gen3-hard-batch
description: GEN3_HARD — the 24-clip GEN3 spec rebuilt with both teams at difficulty 0.95 (started 17 Sep 2026)
metadata: 
  node_type: memory
  type: project
  originSessionId: 1accab7e-72ef-4686-8e8b-32ad80c0aa8d
  modified: 2026-09-18T06:17:07.008Z
---

`spot-the-ball-2.0/GEN3_HARD/` rebuilds the [[project-gen3-batch]] 24-clip pilot with
**both sides at difficulty 0.95** — gfootball's `11_vs_11_hard_stochastic` value, what
`DIFFICULTY_CLIPS` labels "hard". The user asked for "the best caliber I can extract".
Everything else is held identical: same 14 shapes, ball positions, push values, offsides
ON, seeds 300-349, `gen3` bundles, counts 8-19 twice each, 5/5/5/9 situations, 12/12
blue/red starts, 16x6 noname locked format.

**The clips are not the same plays.** Difficulty is a scenario parameter, so the match
diverges from frame 0 and every measurement had to be re-derived. There is no way to hold
a play fixed and change how good the teams are.

Scenarios are emitted as `g3h_*`, NOT `g3_*`. `write_scenario` writes into the shared
`~/gfootball_src/gfootball/scenarios/`, so reusing the old names would overwrite GEN3's
scenarios with hard-difficulty ones and silently invalidate its `reproducibility.csv`
shas. GEN3 itself is untouched.

**Measured 17 Sep 2026: hard-v-hard does NOT suppress set pieces.** 700-match sweep gave
29 corner matches against GEN3's 17, at an identical 0.030/match rate. So GEN3's
asymmetric `(1.00, 0.60)` final-third shapes were never what produced corners — the ball
start position and the push values were. No extra seeds needed.

Run it with `run_overnight.sh` (probe -> ballpix -> select/render/audit loop -> compose ->
verify -> scene graphs, resumable at every stage). Launch it per
[[reference-launchd-tcc-desktop]] — scheduled jobs cannot run it.

**REPAIRED 23 Sep 2026 — the batch now meets its spec.** 15 clips kept, 9 rebuilt, all
24 renumbered by level (`clips/clip_renumbering.csv` maps every old number; numbers are
never recycled). `verify_gen3.py` passes everything: 8..19 twice, 5/5/5/9, one blue-start
and one red-start per level, 12/12, 24 distinct passages of play, ball in the camera's
view on every frame. Driven by `fill_gaps.py` (one min-cost flow over existing clips +
1,185 candidates, existing priced below new so the rebuild is minimal) plus
`finish_repair.sh` / `after_repair.sh`. Two traps worth remembering: `ball_absent.json`
was written by the original audit and never read again when candidates were re-derived,
and installing a repaired `picks.json` corrupts a re-solve because the new numbers index
the old measurement cache — `existing()` reads a pinned pre-repair snapshot.

**The state it was repaired FROM (22 Sep 2026): the counts were wrong and the levels did
not hold.** 9 of the
24 published final-frame counts were off (see
[[reference-player-count-probe-resolution]]); the key now carries the measured column and
the distribution is 7x1, 8x2, 9x1, 10x1, 11x2, 12x2, 13x3, 14x2, **15 empty**, 16x4, 17x2,
18x2, 19x2. Also: `mid_bal`, `mid_even` and `mid_even2` are ONE scenario spec under three
names, so clips 06, 15 and 19 are the same kick-off at three camera offsets — fix the
shape table before building another batch. `verify_gen3.py` used to read
`picks.json["count"]` (the selector's target) and match NAMES, so it passed on both; it
now reads the shipped key and the logged ball track, and fails.
