---
name: project-intro-clips
description: "INTRO batch — two 20 s locked-format clips for the experiment intro, built 16 Sep 2026"
metadata: 
  node_type: memory
  type: project
  originSessionId: aaf7fdfb-075c-43fe-97d6-c8cf3bb991d8
  modified: 2026-10-02T07:39:18.685Z
---

`spot-the-ball-2.0/INTRO/` holds two 20.0 s (500 frame @ 25 fps) clips for the intro of
the experiment, built 16 Sep 2026: `intro_01` = flankR_s308 frames 1380-1880 (starts
blue), `intro_02` = boxL_s301 frames 340-840 (starts red). Full-visibility is the intro
clip; a `split_1s_19s` variant exists from the same render pair. Locked format per
[[feedback-locked-format-16x6-noname]], camera offset 0 (no count probe, no offset solve —
an intro clip has no answer to hit), pitch fraction 94-97%.

**Why:** the intro has to teach the viewer what the material looks like, so the selection
criterion is "most ordinary 20 s in the cache", the opposite of [[project-gen3-batch]]'s
end-state targeting. It is built from GEN3's sweep cache, excluding the 24 matches that
supply graded clips so the intro cannot preview a test item.

**These are the ONLY 20-second clips, and they are NOT difficulty 0.95.** The user has
twice referred to them as "the 20 s clips on the gen 3 hard version" — there is no such
thing. `intro_clips.py` does `GEN3 = HERE.parent / "GEN3"`, imports `GEN3/gen3_lib` and
reads `GEN3/_cache/picks.json`, so they are normal difficulty. Seed numbers do **not**
disambiguate: GEN3 and [[project-gen3-hard-batch]] both use seeds in 300-349 and both
name matches `<shape>_s<seed>`, so `flankR_s308` looks like either. The only other 20 s
`.mov`s in the repo are `experiments/20sCLIPS/`, which predate the locked format.
Published to the soccer repo under `gen3_hard/intro_clips/` with a README saying this
outright — see [[reference-cicl-stanford-soccer-repo]].

**How to apply:** ranking long windows by coherence alone surfaces a team holding the ball
in its own half for 20 s (mid_even2_s339: zero possession changes in 500 frames) — always
keep the watchability gate (>=3 possession changes, ball traverses >=0.5 of pitch length,
never hugs a touchline). Continuity is the binding constraint at this length: a third of
all 20 s windows have a restart awarded mid-window, versus almost none at 5 s. 549
matches still qualify, so a different pair is `python3 intro_clips.py pick`, not a
re-sweep. `_cache/raw` is 3.4 GB of raw render passes, gitignored and deletable.
