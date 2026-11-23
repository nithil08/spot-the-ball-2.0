# GEN3_HARD — 24 spot-the-ball clips

Twenty-four five-second clips of simulated football (gfootball), each in two variants, with
a ground-truth answer for where the ball is on the final frame.

## What is here

```
gen3_hard/
  clips/full_visibility/clip_01.mov … clip_24.mov    ball visible throughout
  clips/split_1s_4s/   clip_01.mov … clip_24.mov    ball visible 1 s, then invisible 4 s
  ground_truth.csv                                   the answers
  clip_classification.csv                            what happens in each clip, in words
  clip_renumbering.csv                               provenance — read this if you have
                                                     seen an earlier version of the batch
  review/player_counts.png                           people in shot, first frame to last
  review/passes.png                                  how often the ball changes hands
```

Every clip is **125 frames at 25 fps (5.0 s), 1280 × 480**, with a **16 × 6 grid** burned
in — columns 1–16 left to right, rows A–F top to bottom. A red circle marks the ball's
starting position for the first 8 frames of both variants.

The two variants are cut from **one render**, so they are the same play frame for frame.
In `split_1s_4s` the ball is visible for the first second and invisible for the last four:
that is the task — watch it disappear, say which cell it is in at the end.

## The task and the answer

`ground_truth.csv`, one row per clip:

| column | meaning |
|---|---|
| `ball_final_cell` | **the answer** — grid cell of the ball on the final frame |
| `final_px`, `final_py` | the ball's pixel position on the final frame |
| `ball_start_cell`, `start_px`, `start_py` | where the red circle is |
| `players_in_frame_last` | **people in shot on the final frame** (see below) |
| `situation` | `corner`, `gk_throw`, `kickoff` or `open` |
| `start_team`, `start_team_colour` | which side has the ball when the clip opens |
| `same_play_as` | other clips sharing this passage of play (empty for all 24 — see below) |
| `shape`, `seed`, `match`, `start_frame`, `end_frame` | provenance, enough to reproduce |

Teams wear **blue** (team A, defends the left goal) and **red** (team B, right). Keepers
wear a pale version of their own side's colour. Officials are rendered at 2% scale, so
they are effectively invisible — every person you can see is one of the 22 players.

## The batch is balanced on three things at once

* **People in shot on the final frame**: exactly 8, 9, 10 … 19, **two clips each**.
* **Situation**: 5 corners, 5 goalkeeper distributions, 5 kick-offs, 9 open play.
* **Starting team**: one blue-start and one red-start clip at every level, 12/12 overall.

And: one clip per distinct passage of play, final-frame ball cells spread over the grid
(23 of 24 distinct), and the ball inside the camera's view on **every frame of every clip**.

## How "people in shot" is measured, because it is not obvious

A person is in shot if at least 20 pixels of their **body** are inside the frame. Measured
by rendering the final frame 23 times — once with all 22 players hidden, then once per
player showing only that player — and diffing. A player's own pass differing from the
plate means they are in the frame.

Two things that rule out cheaper methods, both measured rather than assumed:

* **Shadows do not count.** A player standing outside the frame still casts a shadow into
  it. Body pixels are separated from shadow pixels, and only bodies count.
* **Resolution matters.** An earlier version of this measurement ran at half resolution
  and got **9 of 24 counts wrong** — it missed players clipped by the frame edge and
  counted shadows of players who were not in the frame at all.

Counting kit-coloured blobs does not work either: the advertising hoardings are saturated
blue and red.

## The charts

**`review/player_counts.png`** — for each clip, people in shot on the first frame, on the
final frame, and the range in between. The final count is the batch's level, so the orange
dots form a staircase; the blue dots show how much the number moves across five seconds
(it moves a lot — a clip can open with 3 people and close with 16).

**`review/passes.png`** — how often the ball changes hands during the four seconds it is
**hidden**, split into passes (to a team-mate) and turnovers. Over the whole batch: 4
passes and 8 turnovers, and in 16 of 24 clips the ball never leaves the player holding it.

That last number is a limitation worth knowing before designing an analysis around it: a
variable that is zero in two-thirds of the sample cannot be regressed against anything, so
**this batch cannot test whether passing affects where the ball can be inferred to be**.
Difficulty here is carried by how far the ball travels while hidden (rank correlation
+0.68 against the error of a constant-velocity guess) and how fast it is going when it
disappears (+0.64), rather than by touches (+0.48, and confounded with distance).

## If you have seen an earlier version of this batch

Nine clips were replaced on 23 Sep 2026 and all 24 were renumbered, so **clip numbers do
not mean what they did before**. `clip_renumbering.csv` maps every old number to its new
one, or records why the clip was dropped — the reasons were: the ball leaving the camera's
view mid-clip, a measured count outside the 8–19 range, the same passage of play appearing
more than once, and clips surplus to a level that already had two.
