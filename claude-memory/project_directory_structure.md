---
name: project-directory-structure
description: Top-level layout of Nithil Research workspace after July 2026 reorganization
metadata: 
  node_type: memory
  type: project
  originSessionId: 35c58fa6-c088-4a05-9851-ae49c4902190
  modified: 2026-08-21T16:26:35.958Z
---

Workspace root: ~/Desktop/Nithil Research/

**MOVED 2026-08-21: `spot-the-ball-2.0` is now at the workspace ROOT, not under `code/`.**
Path is `~/Desktop/Nithil Research/spot-the-ball-2.0/`. This broke a hardcoded
`EXP = ".../code/spot-the-ball-2.0/experiments"` line in 13 generator scripts; they now
resolve the repo root by walking up to the nearest ancestor containing `experiments/`, so
a future move will not break them. `code/` still holds `spot-the-ball-video/` and
`gfootball-dashboard/`. Note Desktop is iCloud-synced, so a second copy exists under
`~/Library/Mobile Documents/com~apple~CloudDocs/Desktop/`.

```
Nithil Research/
├── spot-the-ball-2.0/             # Main research git repo (GitHub: nithil08/spot-the-ball-2.0)
│   └── GEN2/                      # 2nd-gen classification batch — see [[project_gen2_batch]]
├── code/                          # Other source code projects
│   │   ├── data/                  # NEW organized clip library (2026-07-04)
│   │   │   ├── videos/            # All clip batches → batch/scenario/visibility_variants/
│   │   │   └── code/              # Generation scripts named <batch>_code.py
│   │   ├── docs/                  # Research notes (was Nithil/), incl. RESEARCH_LOG.md
│   │   ├── experiments/           # Experiment scripts + stimuli + asset_bundles
│   │   │   ├── lib.py             # Shared helper — all nithil_work scripts import this
│   │   │   ├── nithil_work/       # Nithil's personal scripts + results/
│   │   │   │   ├── gen_*.py       # Clip generation scripts (canonical source)
│   │   │   │   └── results/       # Generated clip batches (*.mov gitignored)
│   │   │   ├── stimuli/           # Generated stimuli by category
│   │   │   └── 20sCLIPS/          # 20-second raw gameplay clips
│   │   └── football/              # 3rd-party Google Football engine
│   └── gfootball-dashboard/       # Dashboard utility scripts (Python)
└── data/
    └── first_batch_clips/         # First batch of rendered scenarios (was First/)
                                   # 6 scenarios × 3 clips each (with/without ball)
```

## Clip batches (all in experiments/nithil_work/results/ + mirrored in data/videos/)

| Batch | Clips | Generator script |
|-------|-------|-----------------|
| first_batch | 6 scenarios × 3 clips (with/without/short ball) | gen_updated_deliverable.py |
| ball_hidden_4s | 2 still-frames at 4s | gen_ball_hidden_4s.py |
| ball_hidden_grid | 3 clips, 32×12 grid | gen_ball_hidden_grid_video.py |
| 5s_ball_visible_no_names | 4 clips, 5s | gen_5s_noname_clips.py |
| 5s_visibility_splits | 5 variants of clip_1 (0–4s visible then hidden) | gen_visibility_variants.py |
| 10s_ball_visible_no_names | 30 clips (6 scenarios × 5 seeds) | gen_10s_noname_clips.py |
| 10s_visibility_splits | 90 clips (30×3 variants: 3s/5s/8s visible) | gen_10s_visibility_splits.py |

**Why:** Reorganized 2026-07-04 to separate code from data, and again 2026-07-04 to add organized data/ folder inside the git repo with videos/ and code/ subfolders.

**How to apply:** When suggesting new file locations, follow this layout. Code goes in `code/`, new data/media in `data/`. The `nithil_work/` scripts must stay inside `experiments/` because they use `Path(__file__).resolve().parent.parent` to locate `lib.py`. The `data/code/` files are copies of the gen_ scripts for reference — canonical scripts live in `experiments/nithil_work/`.
