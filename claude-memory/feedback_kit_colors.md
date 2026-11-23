---
name: feedback_kit_colors
description: "Standing kit palette — team A blue, team B red; goalkeepers wear a PALE version of their OWN team's colour (changed 2026-08-26, was yellow)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: d28398ee-fa1f-4362-855a-376d711acfc5
  modified: 2026-08-26T23:52:14.607Z
---

- **Team A = blue**, **Team B = red** (unchanged since 2026-08-21).
- **Goalkeepers wear a PALE version of their own team's colour** — team A keeper pale sky
  blue, team B keeper pale coral.

**CHANGED 2026-08-26.** The old rule was one shared yellow for both keepers. The user
reversed it: "for the color of the goalie jerseys make it similar to whichever team they
are on so it is easy to identify instead of hard." Yellow made "goalkeeper" obvious but
"which side is he on" a puzzle; the user wants the opposite trade.

**Why pale-same-hue rather than a different hue:** hue carries team identity at a glance,
lightness carries keeper-vs-outfield. Both survive being read at the size a keeper
occupies in a tracking shot. Measured by hide-and-diff on the `gen3` bundle:

| | outfield | keeper |
|---|---|---|
| team A | RGB (72, 94, 250) | (134, 188, 241) |
| team B | RGB (253, 57, 59) | (230, 137, 134) |

**How to apply:** `experiments/apply_gen3_kits.py` builds `gen3` / `gen3_ball_invisible`.
It needs the `GFOOTBALL_TEAM_GK_KITS` engine patch — the stock keeper kit is one global
texture, so this is NOT achievable by editing textures alone; see
[[reference_gfootball_engine_facts]]. Set the env var on EVERY engine pass, including
probes: a pass that forgets it renders a different keeper, which shows up in the
visible/invisible diff as a false ball. The engine reads kit .bmp as BGR, so write colours
reversed. Officials are invisible ([[feedback_referee_invisible]]) so they do not compete
for colour space. Used by [[project_gen3_batch]].
