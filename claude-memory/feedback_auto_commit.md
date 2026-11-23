---
name: feedback_auto_commit
description: Always commit and push work automatically without asking for permission first
metadata: 
  node_type: memory
  type: feedback
  originSessionId: d28398ee-fa1f-4362-855a-376d711acfc5
  modified: 2026-08-21T15:43:50.880Z
---

Commit and push to git automatically as work completes — do not stop to ask
"want me to commit?". Stated 2026-08-21: "make sure everything auto commits
without me asking."

**Why:** The user treats git as a continuous backup of the research output, not
a review gate. Asking each time is friction.

**How to apply:** After finishing a unit of work (a batch of clips, a new
generator script, a fix), stage, commit with a descriptive message, and push.
Keep regenerable intermediates (frame PNGs, probe sheets, `_gt_debug/`,
`_work/`) out via `.gitignore` rather than committing multi-GB renders. See
[[project_directory_structure]].
