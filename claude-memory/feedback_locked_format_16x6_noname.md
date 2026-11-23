---
name: feedback_locked_format_16x6_noname
description: Benchmark format is LOCKED to 16x6 grid + noname (no player names) — never revert
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 46220f26-c7a6-4b0b-9e1b-e7ac1fe2c2b7
---

The spot-the-ball benchmark format is locked: **16×6 grid** (rows A–F, cols 1–16) and the
**noname bundle** (no player-name captions). Do NOT use the old 32×12 grid or any named
rendering — that era is over.

**Why:** The project moved to 16×6 + noname as the final format; reintroducing 32×12 or
player names is wrong and wastes a regeneration cycle.

**How to apply:** For any new clips (drills or 11v11), set `GRID_COLS=16 GRID_ROWS=6` and
`use_bundle("noname")`, and set `GFOOTBALL_FONT` to the bundle's blanked font BEFORE the
first gfootball import (setting it after import lets names leak in). Related: [[project_directory_structure]], [[feedback_natural_gameplay_clips]].
