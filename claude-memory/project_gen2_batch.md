---
name: project_gen2_batch
description: "GEN2 classification batch — 100 clips across headers, corners, GK throws, player-delta; player-delta must NOT hide players"
metadata: 
  node_type: memory
  type: project
  originSessionId: d28398ee-fa1f-4362-855a-376d711acfc5
  modified: 2026-08-22T02:00:20.285Z
---

`spot-the-ball-2.0/GEN2/` is the second-generation benchmark, organised by SITUATION CLASS
so results break down per class instead of averaging over one pile.

**Target: 100 clips.** 10 situations each of headers / corner kicks / goalkeeper throws
(cut down from 20 on request 2026-08-21), plus 20 player-delta (5 each ending with 6, 10,
12, 16 players in frame). Every situation ships twice — `full_visibility/` and
`split_1s_4s/` — cut from ONE visible + ONE invisible render, so the pair is the same play
frame for frame. All clips exactly 50 frames (5.0 s at 10 fps) on the locked 16x6 grid
(see [[feedback_locked_format_16x6_noname]]). Kits blue/red/yellow per
[[feedback_kit_colors]].

**THE BIG CONSTRAINT — never hide players.** The first 20 player-delta clips hit their
target count by hiding players (renderScale) and the user rejected ALL of them, giving
four reasons: the ball sat stranded in empty grass, frames were too empty to read as a
match, windows opened on kickoff clumps, and — decisively — "hiding players is the wrong
approach entirely". The count now comes from SELECTION: all 22 players render, and windows
are searched for ones the camera naturally frames at the target. `verify_batch.py` asserts
`players_hidden == 0` so this cannot creep back.

**Counting players must be exact — two shortcuts failed, do not retry:** fitting the camera
frustum geometrically (93.6% per player but per-frame COUNT exact only 36% of the time —
geometry cannot see occlusion), and counting kit-coloured blobs (bias +5.8, some frames off
by 40+, because the advertising hoardings are saturated blue/red and one player's shirt and
shorts split into two blobs). Only the solo probe (plate + 22 single-player passes, diffed)
is exact.

**Engine bug worth remembering:** the probe process dies at roughly its 46th `FootballEnv`
— four independent shards each completed exactly 2 matches (23 envs apiece) and died with
no traceback. It is a resource leak in gfootball, not a logic bug. Run one match per
process from a shell loop (`probe_one`, which exits 1 when its shard is empty).

**Why seeds, not shapes:** GEN1 used `deterministic=True`, which makes the engine ignore
`game_engine_random_seed` so every seed replayed one identical match. With
`deterministic=False` the same seed still replays bit-identically (all the visible/invisible
ball diff needs) while a different seed gives a different match.

**Status 2026-08-21:** headers/corners/GK throws DONE (60 clips, reviewed and good).
Player-delta rebuilding. See `GEN2/RESUME.md` in the repo for live state and commands —
read it rather than re-deriving.

**Why:** The user wants per-class results, and the GEN1 batch had no situation labels.

**How to apply:** Clips are gitignored (`*.mov`); ground truth, code and `_review/*.png`
contact sheets are tracked. Commit and push as you go per [[feedback_auto_commit]].
