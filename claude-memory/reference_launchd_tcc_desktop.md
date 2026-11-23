---
name: reference-launchd-tcc-desktop
description: Scheduled jobs (launchd/cron/at) cannot touch this repo because it lives under ~/Desktop — use nohup from the already-privileged session instead
metadata: 
  node_type: memory
  type: reference
  originSessionId: 1accab7e-72ef-4686-8e8b-32ad80c0aa8d
  modified: 2026-09-18T06:16:54.703Z
---

A LaunchAgent cannot run anything in this workspace. The repo is under `~/Desktop`, a
macOS TCC-protected folder, and a launchd-spawned process holds no TCC privileges of its
own, so it fails before it starts:

```
shell-init: error retrieving current directory: getcwd: ... Operation not permitted
/bin/bash: .../run_overnight.sh: Operation not permitted     # exit 126
```

`cron` and `at` fail identically. Fixing it properly means granting `/bin/bash` Full Disk
Access in System Settings (broad, interactive) or moving the repo off the Desktop.

**How to schedule long unattended runs instead:** `nohup` the script from a terminal that
already has Desktop access (Terminal, iTerm, the Claude Code session). TCC responsibility
is inherited from the spawning app, so the detached process keeps the access and survives
the parent shell exiting. For a timed start, sleep to the wall-clock time *inside* that
already-privileged process — the pattern `spot-the-ball-2.0/GEN3/resume_at.sh` uses.

Cost of rediscovering this: one wasted overnight window on the [[project-gen3-hard-batch]]
run, 2026-09-17.
