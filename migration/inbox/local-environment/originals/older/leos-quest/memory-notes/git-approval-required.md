---
name: git-approval-required
description: "Never change the user's Git/GitHub without explicit approval; never merge; let them write the submission notes"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 3ade8639-885f-4e92-bc7e-95c64085ab2c
  modified: 2026-12-21T04:13:16.871Z
---

Make no change to the user's Git or GitHub (commit, push, branch, PR, merge) until they explicitly approve that specific action. Never merge unless they ask. Before any upload, let them write their own submission notes (commit message and PR description).

**Why:** The user said (2026-12-20): "don't change anything in my Git unless I tell you so. Always ask for approval."

**How to apply:** Prepare the files locally, show exactly what would be uploaded and where, collect their notes, and wait for a clear yes before each Git action. Read-only checks (status, listing) are fine. They also asked for double- and triple-checked work and clear, accurate, condensed project context. See [[leos-quest-project]].
