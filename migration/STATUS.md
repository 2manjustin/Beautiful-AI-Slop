# Migration status

Updated 2026-12-23 after the first verification. Short summary of `REGISTRY.json`, which wins if they differ. Master session only.

**Initialization commit:** `b9de296eee89987d82eb5062bc9992c994cdd1ac` (start of every extraction branch)

**Phase:** consolidated on 2026-12-23, on the user's order, from exports 01 to 04 and the recovered chats. The table below shows the state of the exports before that.
Where every entry went: [ledger/LEDGER.csv](ledger/LEDGER.csv). Result, gaps and rollback: [CONSOLIDATION_REPORT.md](CONSOLIDATION_REPORT.md).

**Still to come:** the Blender kit (branch `kit/blender-video-kit`) and the local package (branch `migration/local-environment`). Neither was on GitHub at the time of consolidation.

| Export | Source | Status | Class |
|---|---|---|---|
| EXP-01 | AI voice creation app | verified | READY |
| EXP-02 | Video rendering model selection | exported | REQUIRES REVIEW |
| EXP-03 | Continue brick sitcom renders | verified | READY |
| EXP-04 | Character creation refinement for brick-sitcom-studio | verified | READY |
| EXP-05 | Not assigned | pending | INCOMPLETE |
| EXP-06 | Not assigned | pending | INCOMPLETE |
| EXP-07 | Not assigned | pending | INCOMPLETE |
| EXP-08 | Not assigned | pending | INCOMPLETE |
| EXP-09 | Not assigned | pending | INCOMPLETE |
| EXP-10 | Not assigned | pending | INCOMPLETE |
| LOC | Local computer | verified | READY |

Evidence: [audit/verification-2026-12-23.md](audit/verification-2026-12-23.md), and the later reviews of [export 02](audit/export-02.md) and [export 04](audit/export-04.md). PC findings: [audit/pc-check-2026-12-23.md](audit/pc-check-2026-12-23.md). Local export: [audit/local-environment.md](audit/local-environment.md)

**Open points noted before consolidation**

0. Export 02 needs its last four missing look modules (`beauty`, `dress`, `farm3`, `post`), or a decision to reference them.
1. 27.3 GB of the Blender work folder has no backup found and sits in the Windows temporary folder. The user said "Not now" to copying it.
2. The MacBook is not covered by any export.
3. The user decides which other conversations count, and what happens to pull requests 1 and 2.
