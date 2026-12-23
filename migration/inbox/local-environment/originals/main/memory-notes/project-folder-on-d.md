---
name: project-folder-on-d
description: Since 2026-12-22 the project folder lives at D:\AI slop for claude; the old C Desktop path is meant to be only a link
metadata:
  node_type: memory
  type: project
  originSessionId: 30842ca1-9271-49fc-8e3e-07c603366ac7
  modified: 2026-12-22T16:45:32.917Z
---

On 2026-12-22 the user asked to move the whole project folder to the D drive and to delete the C copy. The real folder is `D:\AI slop for claude`; the old OneDrive Desktop path should be only a junction to it.

**Why:** the user wants everything on D, and Windows reports "Full Repair Needed" for the C volume.
**How to apply:** write new files to the D path. Keep the junction until the scripts that use the old path are changed. Check first that the move finished (the old path is a link, no `AI slop for claude_OLD` left). See [[handoff-new-chat]].
