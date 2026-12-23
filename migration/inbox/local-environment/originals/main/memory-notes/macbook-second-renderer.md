---
name: macbook-second-renderer
description: User has an M4 Pro MacBook and wants it to render alongside the RTX 3070 PC
metadata:
  node_type: memory
  type: project
  originSessionId: 30842ca1-9271-49fc-8e3e-07c603366ac7
  modified: 2026-12-22T01:52:00.094Z
---

The user has a MacBook with an M4 Pro and (2026-12-21) wants it to share the brick sitcom render with this PC (RTX 3070).
**Why:** they want the fastest possible rendering, but with no quality loss.
**How to apply:** split by whole shots, never within one shot; compare the same frames from both machines before relying on the Mac. Test kit: `mac_render_test/` in the project folder. See [[handoff-new-chat]] and [[samples-before-renders]].

Set up 2026-12-21: the PC reaches the Mac by SSH key (`ssh <REDACTED:MAC_SSH_TARGET>`); Blender 5.3.1 on both; Mac files live only in `~/brick_render`. Measured 1.6 s/frame on the PC, 2.5 s on the Mac; frames match (0.15/255). Queue: `render_farm/farm.py` in the project folder.
