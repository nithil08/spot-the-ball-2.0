---
name: reference_gfootball_engine_facts
description: "Measured gfootball engine facts: render is free vs step, GM_KICKOFF never fires, corner rate, per-team GK kits need an engine patch"
metadata: 
  node_type: memory
  type: reference
  originSessionId: be2847d1-15fc-4e21-b323-8eee7ef8d49f
  modified: 2026-08-26T23:52:00.991Z
---

Four things about the patched gfootball engine that cost a full run each to establish
(measured 2026-08-26 while building [[project_gen3_batch]]).

**1. Rendering is free; STEPPING is the whole cost.** `env.render("rgb_array")` costs
~0.1 ms against `env.step` at ~8.3 ms — the engine renders every step anyway and render()
just grabs the frame. Consequences: probing ONE frame costs the same as probing every
frame, so always probe a whole range; and replay length, not frame count, is what to
optimise. One 2750-frame match = ~39 s wall, ~27 s CPU (so ~8 shards parallelise well on
the 10-core machine).

**2. `GM_KICKOFF` never fires** in these custom scenarios — 0 awards across 120 matches
(330,000 frames), while goal kicks (1.54/match) and free kicks (2.6/match) fire constantly.
Kick-offs exist only as BEHAVIOUR: the ball respotted on the centre mark with both sides
behind halfway. That happens at frame 0 and after every goal (a 1.017 single-frame ball
jump, then all 22 back in their own halves). Detect the behaviour geometrically, not the
mode. Only push=0 formations can produce one — a shape pushed 0.55 up the pitch restarts
with five players already in the opponent's half.

**3. Corners are ~0.03 per match** under coherent team strength (difficulty gap <= 0.40,
offsides ON) — 4 in 120 matches. Under v2's crippled shapes they were common, which is
exactly why v2 looked wrong (see [[project_gen2_v2_incoherent_play]]). The only legitimate
answer is to sweep more matches. Rates for the rest: goalkeeper throws ~0.09/match,
kick-offs ~2/match (opening + post-goal), open play ~47/match.

**4. The goalkeeper kit is ONE GLOBAL TEXTURE** — `team.cpp:108` hard-codes
`media/objects/players/textures/goalie_kit.png` for both keepers, so no texture edit can
tell them apart. Per-team keeper kits need an engine patch; GEN3 added
`GFOOTBALL_TEAM_GK_KITS`, which derives the kit from the team's own `kit_url`
(`<kit_url>_gk_kit.png`). Keep it **opt-in**: `IMG_LoadBmp` dereferences the decoded
surface with no null check, so requesting a texture a bundle lacks is a segfault, not an
error. Note `.png` in engine source is a convention — `IMG_LoadBmp` rewrites the extension
to `.bmp` before touching disk.

**Also worth keeping:** the engine leaks — a process dies at roughly its 46th
`FootballEnv` with no traceback. Every phase must do bounded work and exit, driven by a
shell loop, with exit codes that distinguish "shard empty" (3) from "died" (anything
else). Using 1 for "nothing left" was a real bug: indistinguishable from a crash.

Related: [[reference_player_invisible_feasibility]], [[project_camera_framing_offset]],
[[reference_ball_ground_truth_diff]].
