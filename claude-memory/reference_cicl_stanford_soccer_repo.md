---
name: reference-cicl-stanford-soccer-repo
description: "the soccer github" = cicl-stanford/soccer (private lab repo), not cloned locally
metadata:
  type: reference
---

When the user says **"the soccer github"** / "the soccer repo" they mean
**`cicl-stanford/soccer`** — the private Stanford CICL lab repo. Find it with
`gh api "user/repos?affiliation=collaborator,organization_member"`; it does **not** show up
in `gh repo list` (that only lists `nithil08/*`) and there is **no local clone** anywhere
under `~/Desktop/Nithil Research`. Clone it to the scratchpad to work on it.

It is the *shared/published* counterpart to the personal
[[project-directory-structure]] repo `nithil08/spot-the-ball-2.0` — batches are built and
audited in the personal repo, then a cleaned-up subset is pushed here.

Layout follows the CICL lab template (`code/{R,bash,experiments,python}`, `data/`,
`figures/`, `papers/`, `presentation/`, `writeup/`, see the lab wiki link in its README) —
**leave that template alone**, including the root `README.md`. Batches go in their own
lowercase folder beside it. As of 1 Oct 2026:

```
gen3_hard/
  clips/{full_visibility,split_1s_4s}/clip_01..24.mp4
  clips/{ground_truth,clip_classification,clip_renumbering}.csv
  clips_nolabels/{full_visibility,split_1s_4s}/   same clips, no A-F / 1-16 captions
  final_frames/clip_01..24.png     last frame, ball absent
  final_frames_nolabels/           the same without captions
  intro_clips/                     the two 20 s clips — NOT 0.95, see
                                   [[project-intro-clips]]
  intro_clips/nolabels/            …and their uncaptioned versions
  prompts.md                       current + previous model prompt, side by side
  review/{CLIP_REVIEW.md,clip_review.csv,passes.csv,annotated/,3 charts}
  README.md                        adapted from GEN3_HARD/SHARE_README.md
```

**Everything ships in a labelled and an unlabelled version** — unlabelled for the
interactive human experiment (click a cell), labelled for models (name a cell). They are
the same clip and share one `ground_truth.csv`; see
[[reference-recompose-from-render-cache]]. The user's standing instruction is **additive**
— "don't delete the old clips, still keep them, add these in".

`review/` is deliberately trimmed to **three** charts — `ball_final_heatmap.png`,
`player_counts.png`, `passes.png`. The user asked for "the big 3" and specifically to drop
the four `gen3_*` situation contact sheets; `count_distribution.png` and
`player_counts_rebuild.png` went with them. Do not re-add them without being asked. When
removing a chart, grep `CLIP_REVIEW.md` for pointers to it — it referenced
`count_distribution.png` twice.

Two traps:

* Folders created through the GitHub **web UI** land as 1-byte *files* with the folder's
  intended name (`gen3_hard/clips`, `gen3_hard/review files`, `gen3_hard/.md` were all
  this). `git rm` them before creating the real directories.
* `experiments/exp_1/trials/` has its own self-contained `N.mp4` + `N.jpg` media on a
  *different* numbering (0, 2, 3, … 71) and does **not** reference `clips/`. Moving the
  clip tree does not break the experiment — but do not try to renumber or dedupe it.

Clips are shipped as `.mp4` — see [[feedback-mp4-not-mov]].

**Update 20 Dec 2026:** the lab repo now also has `gen3_hard_two/` (clips, `final_frame/`,
`review/` with `gen3_hard_two_ball_by_frame.xlsx` and `ball_paths/clip_01..24.png +
all_clips_overview.png` — the per-second ground-truth ball-path maps), `data/gemini/*.csv`
(Divya's Gemini runs) and `code/gemini/predict_ball_prompt.py`. The human experiment moved
from `experiments/exp_1/` to `docs/exp_1/`.
