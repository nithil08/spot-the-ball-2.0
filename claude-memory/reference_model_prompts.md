---
name: reference-model-prompts
description: "Where the spot-the-ball model prompts live, v1 vs v2, and the forced-answer change"
metadata: 
  node_type: memory
  type: reference
  originSessionId: ad48285e-10d6-4c92-831b-6887812287ad
  modified: 2026-10-02T07:39:37.917Z
---

The prompts that ask a model for the ball's final cell are published side by side at
`gen3_hard/prompts.md` in [[reference-cicl-stanford-soccer-repo]].

**v1 (previous)** is not stored as prose anywhere — it is *built in code* as
`grid_legend(cols, rows) + Q_SPLIT` in
`spot-the-ball-2.0/experiments/nithil_work/gemini_spot_ball.py` (~line 65 / 75). To quote
it accurately, render it rather than retyping:

```
python3 -c "import re; src=open('gemini_spot_ball.py').read(); ns={}; \
exec(re.search(r'def grid_legend.*?\n\n\n', src, re.S).group(0), ns); \
exec(re.search(r'Q_SPLIT = \(.*?\n\)\n', src, re.S).group(0), ns); \
print(ns['grid_legend'](16,6) + ns['Q_SPLIT'])"
```

`gemini_spot_ball.py --dry-run` also prints it, but imports gfootball. There are two
questions, `Q_SPLIT` (hidden-ball batches) and `Q_VISIBLE`, picked per batch in `BATCHES`.

**v2 (current, given 1 Oct 2026)** differs substantively in one way: it **forces an
answer** — "always give exactly one cell, even if you are unsure" — so every clip yields a
datapoint instead of a hedge. The rest is a softening of v1's capitals and "nothing else",
which were there to hold the output format; if v2 produces off-format replies, restore
that pressure first.

**Both prompts hardcode "5-second" and "four seconds"**, so neither is valid as written
against the 20 s [[project-intro-clips]] (`split_1s_19s`). Edit the durations first.
