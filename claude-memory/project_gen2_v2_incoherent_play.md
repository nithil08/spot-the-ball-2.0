---
name: project_gen2_v2_incoherent_play
description: "GEN2 v2 clips look illogical/bouncy — cause is lopsided shape difficulty + offsides off + occupancy gate, NOT engine physics"
metadata: 
  node_type: memory
  type: project
  originSessionId: 80f16427-838e-4dfa-a91c-18a8577978ff
  modified: 2026-08-26T15:54:38.800Z
---

The user rejected the GEN2 v2 clips (2026-08-26) as "very bouncy" and "the game lacks
logic, balls are just moving to move", pointing at `data/first_batch_clips/` and the
GEN1 `natural_30_5s_grid` lineage as the standard to return to.

**The engine physics is NOT the cause — measured and ruled out.** `physics_steps_per_frame`
(PSF 10 -> 4, for 10 -> 25 fps) only changes the observation/action rate: `game_env.cpp`
calls `do_step(steps_to_do)` with a fixed 10 ms physics tick, and the PSF divisions in
`match.cpp` GetState are observation scaling only. Ball-height distributions over the two
cached sweeps are statistically identical (airborne-time ratio 1.000x, mean-height 0.974x,
p50 z 0.132 vs 0.131). Do not re-investigate this.

**Three real causes, all in v2's selection design:**

1. *Lopsided difficulty + offsides off* — the root cause of "lacks logic". `gen2_lib.SHAPES`
   uses difficulty gaps of 0.70-0.95 (`pressL` 1.00/0.15, `pressR2` 0.05/1.00, `boxL`
   1.00/0.10) with `offsides=False`, to manufacture set pieces. All 25 shipped v2 clips come
   from those four shapes. The weak side sits at or below gfootball's own `11_vs_11_easy_stochastic`
   preset (0.05), so it does not press, track runners or hold a line. GEN1 used stock
   `11_vs_11_stochastic`: 1.00 vs 0.60, gap 0.40, offsides ON.
2. *The situation classes are aerial by definition* — headers/corners/GK throws give median
   ball apex 3.16 / 2.62 / 4.14 against GEN1's 1.41, and headers are loose-ball (nobody in
   possession) 65% of frames vs GEN1's 40%. That is the "bouncy".
3. *The MIN_ONSCREEN occupancy gate* — added after the player-delta rejection (see
   [[project_gen2_batch]]) — selects the most congested, least legible frames (headers ship
   at 20-27 players on screen; the reference first-batch clip has ~5).

**What GEN1 did that v2 dropped:** `data/code/natural_30_5s_grid_code.py` selected windows
by a *moderate ball-movement band* (`MOVE_LOW=0.33, MOVE_HIGH=0.95` on ball path length),
explicitly for "steady passing/possession, not frantic, not static". v2 has no
ball-coherence criterion at all — only a situation detector and a player-count floor.

**How to apply:** any v2 rebuild must narrow the difficulty gap toward GEN1's ~0.40, restore
offsides, and re-add a ball-engagement/movement gate. Do not chase the player count at the
expense of ball coherence.
