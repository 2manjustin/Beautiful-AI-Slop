---
name: no-c-drive
description: "Never write project work to the C drive; everything goes to D, even if slower"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 30842ca1-9271-49fc-8e3e-07c603366ac7
  modified: 2026-12-22T19:49:44.768Z
---

On 2026-12-22 the user said "DO NOT use the C drive" and "Use the D drive even if it is slower". Renders, tests, scratch files, caches and temp files all go to `D:\AI slop for claude\` (render work: `render_work\`, temp: `render_work\tmp\`).

**Why:** C was 96% full.
**How to apply:** set TMP/TEMP to D in scripts; put scratch work in `D:\AI slop for claude\render_work\`; move folders with `render_work\tools\to_d.py`, which leaves links at the old C paths, so never delete the link targets. See [[project-folder-on-d]].
