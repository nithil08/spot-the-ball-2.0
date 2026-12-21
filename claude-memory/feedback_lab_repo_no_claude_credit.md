---
name: feedback-lab-repo-no-claude-credit
description: Commits to cicl-stanford/soccer must be by Nithil only, never credited to Claude
metadata:
  type: feedback
---

In [[reference-cicl-stanford-soccer-repo]] every commit is Nithil's: no `Co-Authored-By: Claude`
trailer, no Claude mention in commit messages or PRs. Commit as
`Nithil Joshi <192439775+nithil08@users.noreply.github.com>` (the identity already used there).

**Why:** user instruction, 20 Dec 2026 — "never say commit by claude, it always has to be by nithil".
**How to apply:** set `git config user.name/user.email` in the lab clone before committing; drop the trailer.

Scope: the lab repo AND, since 21 Dec 2026 (user asked for "the same credit"), the personal repo
`nithil08/spot-the-ball-2.0`. Neither gets a Claude trailer.
