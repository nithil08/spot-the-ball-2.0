# GEMINI_TRACES — tracing the ball from Gemini's reasoning

Started 20 Dec 2026. Question: Gemini explains *why* it puts the hidden ball where it does.
If we take the cells and timestamps it names as a path, how close is that path to where
the ball actually went during the 4 s it was hidden?

## Inputs (local only, not committed)

`data/` is copied from the **private** lab repo `cicl-stanford/soccer` (commit in
`data/SOURCE_COMMIT`). This repo is public, so `data/` and `out/` are gitignored.

| file | from |
|---|---|
| `data/gemini/*.csv` | `soccer/data/gemini/` — Divya's runs, pushed 16 Dec 2026 (`code/gemini/predict_ball_prompt.py`) |
| `data/gen3_hard_two_ground_truth.csv` | `soccer/gen3_hard_two/clips/ground_truth.csv` |
| `data/gen3_hard_two_ball_by_frame.csv` | `Nithil Research/GEN3_HARD_TWO_ground_truth/` — exact ball pixel, 125 frames x 24 clips |

To refresh: re-clone the lab repo, copy the same files in, run `python3 trace_reasoning.py`.

## Method

`trace_reasoning.py` turns each reasoning into waypoints: every cell it names (`B7/B8` ->
midpoint), timed by the nearest timestamp in the same sentence. Sentences about the final
frame are skipped (they list player positions, not the ball path) and the model's answer
(`Point`, else `Cell`) is pinned at 4.96 s. Untimed waypoints are spaced evenly between
timed ones. Cells are screen cells on a panning camera, same as the ground truth.

Each trace is labelled **full** (>= 3 waypoints, >= 2 timed), **partial** (>= 2 waypoints),
or **endpoint** (answer only). It is scored on the hidden window (1.0–4.96 s):

* `mean_err_cells` — mean distance from the trace to the truth, frame by frame;
* `waypoint_to_path_cells` — how far each waypoint is from *anywhere* on the true path
  (ignores timing);
* `straight_line_err_cells` — baseline: a straight line from where the ball vanished to
  the model's own answer. A trace that beats it adds information through its waypoints.

Outputs: `out/summary.csv`, `out/scores.csv`, `out/traces.csv`,
`out/plots/<run>/clip_XX.png` (truth in black, each call coloured).

## Findings (first pass, 20 Dec 2026)

**Most reasoning is not enough to trace the ball.** It depends on the model:

| run | calls | full | partial | endpoint only |
|---|---|---|---|---|
| gemini-4-neon, video, 12 clips | 60 | 31 | 11 | 18 |
| gemini-2.5-flash, video, prompt v1 | 20 | 17 | 3 | 0 |
| gemini-2.5-flash, video, prompt v2 | 20 | 15 | 3 | 2 |
| gemini-3.8-flash, video, 24 clips | 240 | 11 | 61 | 168 |
| gemini-3.8-flash, final frame only | 117 | 0 | 53 | 64 |

* **gemini-3.8-flash** mostly describes the final frame (median 1 cell, ~60 words) — 70%
  of its video calls give nothing but the endpoint. Not traceable.
* **gemini-4-neon** writes timestamped play-by-play ("around 00:03.000 ... near B8") and
  half its calls are fully traceable. Its waypoints sit **0.67 cells** from the true path
  on average, so it is following the real play. But the frame-by-frame error (1.28 cells)
  is *worse* than the straight-line baseline (0.88): it has the right places but the
  wrong times.
* **gemini-2.5-flash** gives the longest traces, but its waypoints are **2.5–3.2 cells**
  from the true path, and its final answers are 4–5 cells off. The detail is invented.

Caveats: waypoints come from regexes, not human annotation. Mentions such as "row E" with
no column, or "the left wing", are lost. Spot-check a few plots before quoting numbers.
The neon run is only the 8 worst + 4 easy clips, so it is not comparable to the 24-clip run.

## Second-by-second maps (21 Dec 2026)

`by_second.py` draws one PNG per clip with five panels, one per second, each on that second's
own last frame: `out/by_second/1_ground_truth/` (24 clips), `2_gemini/` and `3_overlay/` (the 12
gemini-4-neon clips; truth blue, Gemini red). `errors_by_second.csv` covers all 60 calls.

* Gemini's positions come from `data/neon_ball_labels.json`, read by hand, **not** from the regex
  above: the regex also counts cells where the text only places a defender.
* Per clip the most detailed of the five calls is drawn, never the most accurate.
* Dashed red is interpolated by us between statements. Only the filled markers are Gemini's words.
* `truth_fixes.json` corrects the original truth CSV, whose first second slipped off the ball in 19
  clips (clip 19 until frame 36). Positions are exact, from the cached raw renders with and without
  the ball. Start cells, final cells and `ground_truth.csv` were right all along (the old trace had
  clip 05 starting in A3; the answer key's B3 is correct).

## Next steps

* Ask the model for the trace explicitly (e.g. `Trace: [t, cell]` at 1, 2, 3, 4, 5 s) so
  every call is traceable instead of relying on its narrative.
* Hand-label 20 reasonings to measure the parser's accuracy.
* Run neon on all 24 clips.
