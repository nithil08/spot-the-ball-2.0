---
name: project-gemini-eval
description: "Gemini spot-the-ball eval script, target batch, grid + ground-truth remap"
metadata: 
  node_type: memory
  type: project
  originSessionId: 98ff9f64-dae1-447f-bf0c-250168e3e099
---

Testing Gemini (default `gemini-2.5-pro`) on the "spot the ball" benchmark via
`experiments/nithil_work/gemini_spot_ball.py` (added 2026-07-15). Uses the
`google-genai` SDK (Files API upload → generate_content), key from repo-root `.env`
(`GEMINI_API_KEY`). Sends the FULL .mov video per clip; prompt asks for a reasoning
explanation + `Ball position: <cell>`, scored exact-cell / within-1 / mean cell dist.

Canonical inference batch = `results/30_1s_visible_4s_invisible/` (the one the user
wants tested): **16x6 grid** (rows A-F, cols 1-16), ball VISIBLE ~1s with a RED
CIRCLE around its start, then INVISIBLE for 4s — model must infer the ball's FINAL
cell. Its own `ball_start_positions.csv` holds only START cells, so ground truth for
the FINAL frame is taken from `natural_30_5s_grid/ground_truth.csv` (same manifest/
seeds/deterministic render → identical final ball pixels) and remapped into 16x6.

Second (baseline) batch `natural_30_5s_grid`: 32x12 grid, ball visible throughout,
final cell read straight from its own ground_truth.csv. See [[reference-ball-ground-truth-diff]]
for how the pixel-diff ground truth is produced. [[project-directory-structure]]
