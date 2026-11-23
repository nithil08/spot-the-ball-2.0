---
name: feedback-referee-bw-striped
description: Standing rule — the referee/officials must ALWAYS wear a black-and-white striped jersey
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 15a6a77e-401c-4ca8-9a8f-769ba9e3262a
---

STANDING INSTRUCTION (applies to every clip generation from 2026-07-09 onward):
the match referee and linesmen must ALWAYS render in a **black-and-white striped
shirt with black shorts** — never the stock green officials kit.

**Why:** The green officials kit looks like a mystery green team on the pitch (see
[[feedback-natural-gameplay-clips]]); the user wants officials clearly distinguishable
as referees, striped every single time.

**How to apply:** The look is baked into the asset-bundle texture
`data/media/objects/players/textures/referee_kit.bmp` — bright-green shirt panels are
recolored to vertical B/W stripes, darker-green shorts to black; stock green is kept as
`referee_kit_green_backup.bmp`. Implemented + re-runnable via
`experiments/apply_bw_referee_kit.py` (idempotent, restripes from the backup, covers all
bundles). **After building ANY new asset bundle, re-run that script** so the striped ref
carries over. Existing batches rendered before this change still show a green ref and must
be regenerated to pick up the stripes.
