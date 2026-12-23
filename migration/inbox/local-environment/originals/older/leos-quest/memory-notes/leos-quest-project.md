---
name: leos-quest-project
description: "User's animated vertical series \"Leo's Quest\" — style goals, setup, where the context lives"
metadata:
  node_type: memory
  type: project
  originSessionId: 3ade8639-885f-4e92-bc7e-95c64085ab2c
  modified: 2026-12-21T04:13:16.934Z
---

The user is making "Leo's Quest", a multi-part 9:16 animated entertainment series (started 2026-12-20). Its look follows a reference short they supplied: a blocky 3D toy character, a centered 16:9 shot with blurred fill above and below, and game "MAIN QUEST / SIDE QUEST" cards. Part 1 is done in 2D (Pillow) and 3D (Blender 5.3, EEVEE). Leo is saved as leo_character.blend. Visuals only so far; audio comes later. The full context is in the project's README.md (story timeline, files, rig controls, render commands).

**Why:** They want to build episodes iteratively ("see it first, then build from here") and prefer the 3D look.

**How to apply:** Reuse leo_character.blend and the scripts for new parts, and keep README.md current. The machine has Blender 5.3, an RTX 3070, FFmpeg and Python 3.12; no GitHub CLI (`gh`) as of 2026-12-20. Git rules: [[git-approval-required]].
