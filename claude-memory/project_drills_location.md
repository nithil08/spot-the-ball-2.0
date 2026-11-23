---
name: project-drills-location
description: DRILLS drill-clip workspace now lives inside the git repo and syncs to GitHub
metadata: 
  node_type: memory
  type: project
  originSessionId: 15abbaa5-26fc-4940-ba8e-e22f821d19f0
---

The `DRILLS/` workspace (small-sided spot-the-ball drill clips: `drills.py`,
`generate_drills.py`, per-drill folders, ground-truth CSVs) was moved on 2026-08-08
from the workspace root into the git repo at `code/spot-the-ball-2.0/DRILLS/` so it
syncs to GitHub. Before that it sat at the root, which is NOT a git repo — nothing
there synced.

- Repo remote (actual): `https://github.com/nithil08/spot-the-ball-2.0.git` (branch `main`).
  Note: the older [[project-directory-structure]] memory says `nehabalamurugan/...` — the
  live remote is `nithil08`.
- Committed to git: the drill scripts, README, all `ground_truth.csv` + `ALL_GROUND_TRUTH.csv`,
  and the rendered `.mov` clips (force-added past the repo's `*.mov` ignore; ~27 MB total).
- NOT committed (gitignored / intentionally excluded): `_frames/` (the ~2.2 GB regenerable
  numpy frame cache — `*.npz`), `__pycache__/`, `.DS_Store`, `*.zip`, and the `framerate_test/`
  side experiment. `_frames` is rebuilt every run of `generate_drills.py`, so it never belongs in git.

Other sibling git repos under `code/`: `spot-the-ball-video/`, and `SPOT_THE_BALL_PRESENTATION/`
at the root — each independent. The workspace root itself has no git repo.
