---
name: feedback-mp4-not-mov
description: "Ship clips as .mp4, never .mov — remux with stream copy, it is lossless"
metadata: 
  node_type: memory
  type: feedback
  originSessionId: ad48285e-10d6-4c92-831b-6887812287ad
  modified: 2026-10-02T01:55:34.599Z
---

**Clips must ship as `.mp4`, not `.mov`.** Asked for on 1 Oct 2026 while reorganizing
[[reference-cicl-stanford-soccer-repo]], and explicitly scoped as a standing rule
("keep this in mind for future and make them all mp4"), not a one-off.

**Why:** `.mov` does not play reliably in a browser, and the clips are stimuli for web
experiments (`experiments/exp_1/` serves its trials as `.mp4` already). The renders are
the thing people have to watch.

**How to apply:** The pipeline writes `.mov` (`G.write_clip` -> `frames_to_mov` in
`lib.py`), and the renders are **already H.264 High / yuv420p**. So converting is a
*remux*, not a re-encode:

```
ffmpeg -i clip_NN.mov -c copy -movflags +faststart clip_NN.mp4
```

Never re-encode with `-c:v libx264` — that throws away quality for nothing. Verify with
`ffmpeg -i X -map 0:v -f framemd5 -`: the decoded frames should hash identical before and
after. All 48 GEN3_HARD clips did.

`+faststart` matters — it moves the moov atom to the front so a browser can start playing
before the whole file arrives.
