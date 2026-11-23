---
name: feedback-referee-invisible
description: Standing rule — the referee/officials must be shrunk to ~2% (invisible to the naked eye) in every clip
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 15a6a77e-401c-4ca8-9a8f-769ba9e3262a
---

STANDING INSTRUCTION (from 2026-07-09): the match officials (referee + 2 linesmen)
must be **shrunk so small they are not visible to the naked eye** in every clip —
consistent with [[feedback-invisible-definition]] (shrink, NOT pipeline removal).

**Why it needed an engine change:** officials share the exact same body model
(`fullbody.object`) as the 22 players — only the kit texture differs — so there is NO
data/asset-only way to shrink just the referee. It required modifying the C++ engine.

**How it's implemented (already done + built):** in `~/gfootball_src/third_party/gfootball_engine/`:
- `src/onthepitch/player/humanoid/humanoidbase.hpp` — added `float renderScale = 1.0f;`
- `src/onthepitch/player/humanoid/humanoidbase.cpp` — TWO edits:
  (1) in `UpdateFullbodyModel`, the RENDER mesh vertex write is scaled by `renderScale`
  (source cache left full-size so it doesn't compound frame-to-frame);
  (2) in `UpdateFullbodyNodes`, when `renderScale != 1.0f` the `hairStyle` node is parked
  off-screen (Vector3(1000,1000,-1000)) — the hair is a SEPARATE mesh not affected by the
  body vertex scale, so without this a full-size floating head/hair remains above the tiny
  body. Both edits are required.
- `src/onthepitch/player/playerofficial.cpp` — officials set `renderScale = 0.02f`.
Rebuilt with `make game` (in that dir; ~1 min) → relinks `libgame.dylib` (the active
engine via the `_gameplayfootball.so` symlink). Pre-change binary backed up as
`libgame.dylib.backup_pre_refshrink`. This is engine-level, so EVERY clip from any
generator now renders officials invisible automatically — no per-clip step.

**How to apply / gotchas:** if the engine is ever rebuilt from clean source or reinstalled,
re-apply these 3 edits and `make game`. To tweak size, change the `0.02f`. The B&W striped
referee kit ([[feedback-referee-bw-striped]]) is now moot (ref isn't visible) but stays in
the bundles harmlessly. Example clips: `results/ref_invisible_examples/` (2 clips, 5s, 16x6
grid, ball visible, ref invisible).
