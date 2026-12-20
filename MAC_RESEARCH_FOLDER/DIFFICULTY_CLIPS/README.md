# Difficulty clips — 9 x 5 s, every skill pairing

A quick look at what the engine's skill levels look like playing each other.
Nothing hidden, no grid, no ground truth — just the football.

**BLUE = left team, RED = right team.** Difficulty numbers are gfootball's own
presets, lifted from the stock scenarios:

| label | value | stock scenario it matches |
|---|---|---|
| easy | 0.05 | `11_vs_11_easy_stochastic` |
| medium | 0.60 | `11_vs_11_stochastic` |
| hard | 0.95 | `11_vs_11_hard_stochastic` |

```
clips/blue_easy_vs_red_easy.mov      clips/blue_medium_vs_red_easy.mov    clips/blue_hard_vs_red_easy.mov
clips/blue_easy_vs_red_medium.mov    clips/blue_medium_vs_red_medium.mov  clips/blue_hard_vs_red_medium.mov
clips/blue_easy_vs_red_hard.mov      clips/blue_medium_vs_red_hard.mov    clips/blue_hard_vs_red_hard.mov
```

125 frames @ 25 fps = 5.0 s, 1280x480 (HUD cropped), H.264. Each clip carries a
small corner caption saying which pairing it is; regenerate with `LABEL=0` to drop it.

## What is held constant

Same formation, same seed (42), same camera, offsides on, and every clip is cut from
the same point in the match (frame 50, i.e. 2 s in, past the kick-off formation). The
only thing that varies between two clips is how good the two sides are, so they are
directly comparable side by side.

Each window is one continuous passage of play: no goal, no restart awarded mid-clip,
and ball movement inside the usual moderate band. The match is played once for the
observations only, the window is chosen, then the match is replayed to render it.

## Rebuild

```
python3 gen_difficulty_clips.py
```

Reads `manifest.json` and skips clips already on disk, so a rerun is cheap. Delete a
clip's `.mov` and its manifest entry to rebuild just that one. Takes ~3 minutes for all
nine. Depends on the engine at `~/gfootball_src` and on `experiments/{lib,scenario_factory}.py`
in `../spot-the-ball-2.0`, plus the `gen3` asset bundle (blue/red kits, no player names).
The generated scenario modules land in `~/gfootball_src/gfootball/scenarios/dm_*.py`.
