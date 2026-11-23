---
name: feedback-natural-gameplay-clips
description: "How the user wants gameplay/match clips to look — natural, continuous, not overdone"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 75ce89ec-9342-47bd-aec4-c30bac595d89
---

When generating football gameplay clips the user wants them to look **natural and normal**, not "OD" (overdone):

- **Continuous play, NO goal scoring** — just passing, players moving, and sometimes a player chasing a moving ball. Not everyone is dribbling; someone can be chasing a loose/passed ball.
- **Do NOT try to keep all 22 players on frame.** A real broadcast/tracking view shows only part of the pitch. Use the engine's standard ball-tracking camera (the "og" render), NOT wide full-field or zoomed half-field crops — those wide/zoomed crops are what made a prior batch feel OD and unnatural.
- Prefer **moderate-movement windows** (steady passing/possession), not the frantic end-to-end counterattacks and not near-static windows.
- **Green-shirted figures are the MATCH OFFICIALS, not players and not goalkeepers.** The engine renders an `Officials` object = 1 referee + 2 linesmen, all wearing `referee_kit` which is genuinely green (RGB≈(41,141,25); distinct from the teal grass ~RGB(48,108,84) because it has almost no blue). The **referee follows the ball around midfield**, so it shows up as a green shirt among the outfield players; the two **linesmen** patrol the touchlines (top/bottom edges, reset y≈±36.5). Officials are NOT in the 22-player observation arrays. Verified in `results/clip_variants/` clip30 frame (green ref figure near the centre circle). (Earlier notes wrongly said green = goalkeepers, then green = tinted white kit — both wrong; it's the referee/officials.)
- The two outfield teams are **dark-red/maroon** vs **white** (white shirt, red shorts). The real GKs wear their own kit and stay at the goals (obs: left GK x≈-0.82, right GK x≈+0.98), normally off the edges of the ball-tracking view.

**Why:** The prior `gen_match_clips.py` batch (full_field + half_field variants, forcing all players in frame, 29x9 grid) was judged a poor job for being unnatural/overdone.

**How to apply:** Use `11_vs_11_stochastic`, pick goal-free windows (seed 42 stays 0-0), standard tracking camera, `noname` bundle (ball visible, no names). See `gen_natural_passing_clips.py`. Relates to [[project-directory-structure]].
