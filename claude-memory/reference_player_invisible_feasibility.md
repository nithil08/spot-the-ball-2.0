---
name: reference-player-invisible-feasibility
description: "How to hide field players but keep them in play (renderScale via GFOOTBALL_HIDE_SLOTS) — IMPLEMENTED + built"
metadata: 
  node_type: memory
  type: reference
  originSessionId: 15abbaa5-26fc-4940-ba8e-e22f821d19f0
---

IMPLEMENTED + BUILT 2026-08-12 (investigated then built the same day). Making chosen field
players **present in the simulation but invisible on-frame** works and reuses the mechanism
from [[feedback-referee-invisible]].

**As-built control — `GFOOTBALL_HIDE_SLOTS` env var:** comma list of tokens `L<i>`/`R<i>`
(team + index-within-team, matching the scenario's AddPlayer order), e.g. `"L0,R0,L4"`.
Added in `team.cpp` right after `player->Activate(...)` in the team-load loop (keyed on
`GetID()` and loop index `i`): if the player's token is listed, sets
`player->CastHumanoid()->renderScale = 0.02f`. Read live via `getenv` on every `env.reset()`,
so the hidden set can change between render passes in ONE process. Empty/unset = nobody
hidden (opt-in, no effect on other clips). Rebuilt with `make game`; pre-change binary
backed up as `libgame.dylib.backup_pre_playerhide`. Verified: hiding changes pixels while
ball-motion drift across hide-sets = 0.0 (render-only, sim untouched).

**Time-varying counts via splice:** since hiding is render-only and play is deterministic,
render the SAME (scenario, seed) twice with different HIDE_SLOTS and splice frames at a
transition point — players pop in/out at their real positions, motion perfectly continuous.
Built into `DRILLS/gen_player_count_clips.py` -> `DRILLS/player_count_clips/`: 15 plain demo
clips (5 each of 4->6, 6->8, 8->4 visible players; 5v5 midfield bases, splice at frame 25/50,
GKs kept hidden so shown counts stay balanced per team). All rendered with 0.0 motion drift.

Original feasibility notes below still hold:

**Mechanism:** `HumanoidBase::renderScale` (default `1.0f`) is RENDER-ONLY — it affects
only the drawn body mesh (`humanoidbase.cpp:597`, guarded by `GetGameConfig().render`) and
parks the hair mesh off-screen (`humanoidbase.cpp:443`). It does NOT touch position, AI,
collisions, possession, or ball physics — so a shrunk player still passes/defends/moves
normally (proven by the refs at `0.02f`). This is why it satisfies "still in the game but
not visible."

**Where to apply for field players:** `Player::Activate` in
`~/gfootball_src/third_party/gfootball_engine/src/onthepitch/player/player.cpp:88` currently
never sets renderScale (stays 1.0 = full size). Add a conditional
`CastHumanoid()->renderScale = 0.02f;` there — the analog of `playerofficial.cpp:58`.

**Selecting which/how many** (available in Player::Activate): `team->GetID()` (0=left,1=right),
`GetFormationEntry().role` (e.g. e_PlayerRole_GK), `GetStableID()` (unique per player).

**Chosen design (for when implemented): env-var selectable.** Mirror the existing
`getenv("GFOOTBALL_CAM_OFFSET_X")` pattern at `match.cpp:544` — e.g.
`GFOOTBALL_HIDE_PLAYERS = none|all|outfield|left|right|<id-list>`, default `none` (no change
unless requested). Hiding "N of a team" needs the spec to encode ids/roles since Activate
fires once per player.

**Cost:** one edit + `make game` in `gfootball_engine/` (~1 min, relinks `libgame.dylib`);
back up the binary first (precedent: `libgame.dylib.backup_pre_refshrink`). Does NOT disturb
the ball ground-truth diff (same players hidden in both visible/invisible-ball renders; if
anything it reduces diff noise). NOT a scenario edit — removing players from ScenarioSpec
would take them OUT of play, which is the wrong behaviour.
