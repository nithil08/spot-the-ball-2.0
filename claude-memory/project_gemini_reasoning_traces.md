---
name: project-gemini-reasoning-traces
description: GEMINI_TRACES/ turns Gemini's reasoning text into a ball path and scores it against GEN3_HARD_TWO per-frame truth (started 20 Dec 2026)
metadata:
  type: project
---

Gemini runs on GEN3_HARD_TWO are produced by Divya in the lab repo
[[reference-cicl-stanford-soccer-repo]]: `code/gemini/predict_ball_prompt.py` -> `data/gemini/*.csv`
(columns: video, fps, iteration, reasoning, cell, Point x/y in 0-1000, true_cell/px/py, ...).
Prompt asks for `Reasoning / Cell / Point [y, x]`. Exact per-frame ball truth is
`Nithil Research/GEN3_HARD_TWO_ground_truth/gen3_hard_two_ball_by_frame.csv` (1280x480, 80px cells,
ball hidden from t=1.0 s, last frame 4.96 s).

`spot-the-ball-2.0/GEMINI_TRACES/trace_reasoning.py` regex-parses cells and timestamps out of
the reasoning, builds a trace, and scores it. See its README for numbers.

**This repo is public and the Gemini CSVs are from the private lab repo**, so `GEMINI_TRACES/data`
and `out/` are gitignored. Never commit them here.

First result (20 Dec 2026): only gemini-4-neon and gemini-2.5-flash write traceable play-by-play;
gemini-3.8-flash mostly gives the endpoint only. Neon's waypoints sit near the true path (0.67
cells) but are mistimed; 2.5-flash's are invented (~2.5-3 cells off). Proposed fix: ask for an
explicit timed trace in the prompt. Relates to [[project-gemini-eval]], [[reference-model-prompts]].

**21 Dec 2026:** `by_second.py` draws second-by-second maps (truth blue, Gemini red, five panels per
clip) into `out/by_second/`. Uses hand-read ball labels (`data/neon_ball_labels.json`, gitignored)
because the regex parser counts defenders' cells as ball positions, so the regex numbers above are
suspect.

**Truth trace fixed 21 Dec 2026:** the original per-frame CSV/xlsx slipped off the ball in second 1 of
19 clips (clip 19 to frame 36). Exact positions come from the raw vis/inv renders in WSL
`~/stb_cache/GEN3_HARD_TWO/renders` (diff works for ALL 125 frames, never track by blob). Fixed in
the lab repo (`gen3_hard_two/review/`) and in `GEMINI_TRACES/truth_fixes.json`; the copies in
`Nithil Research/` and `MAC_RESEARCH_FOLDER/` are still the old ones. `ground_truth.csv` was never wrong.
