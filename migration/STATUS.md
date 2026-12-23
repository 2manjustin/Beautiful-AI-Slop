# Migration status

Updated 2026-12-23 after the first verification. Short summary of `REGISTRY.json`, which wins if they differ. Master session only.

**Initialization commit:** `b9de296eee89987d82eb5062bc9992c994cdd1ac` (start of every extraction branch)

**Phase:** consolidated on 2026-12-23, on the user's order, from exports 01 to 08, the local package and the recovered chats. The table below shows the state of the exports before that.
Where every entry went: [ledger/LEDGER.csv](ledger/LEDGER.csv). Result, gaps and rollback: [CONSOLIDATION_REPORT.md](CONSOLIDATION_REPORT.md).

**Added after the consolidation, same day:** the Blender kit (`TOOLBOX.md`) and the records of the MacBook render folder. Exports 09 and 10 were never used.

| Export | Source | Status | Class |
|---|---|---|---|
| EXP-01 | AI voice creation app | verified | READY |
| EXP-02 | Video rendering model selection | exported | REQUIRES REVIEW |
| EXP-03 | Continue brick sitcom renders | verified | READY |
| EXP-04 | Character creation refinement for brick-sitcom-studio | verified | READY |
| EXP-05 | First Corner Booth to Yale pipeline chat (local session 61cb4925) | verified | READY |
| EXP-06 | Video tutorial with Higgsfield connector (local session 751a10c1) | verified | READY |
| EXP-07 | Open Skydive video creation, Leo's Quest (local session 3ade8639) | verified | READY |
| EXP-08 | Higgsfield clone for video generation, Kinora (local session c12d2b26) | verified | READY |
| EXP-09 | Not assigned | pending | INCOMPLETE |
| EXP-10 | Not assigned | pending | INCOMPLETE |
| LOC | Local computer | verified | READY |

Evidence: [audit/verification-2026-12-23.md](audit/verification-2026-12-23.md), and the later reviews of [export 02](audit/export-02.md) and [export 04](audit/export-04.md). PC findings: [audit/pc-check-2026-12-23.md](audit/pc-check-2026-12-23.md). Local export: [audit/local-environment.md](audit/local-environment.md)

Older conversations: [audit/exports-05-to-08.md](audit/exports-05-to-08.md)

**Open points noted before consolidation**

0. Export 02 needs its last four missing look modules (`beauty`, `dress`, `farm3`, `post`), or a decision to reference them.
1. 27.3 GB of the Blender work folder has no backup found and sits in the Windows temporary folder. The user said "Not now" to copying it.
2. The MacBook: `~/brick_render` was added on 2026-12-23 (LOC-S-008, GitHub release `macbook-brick-render-2026-12-23`). Nobody has graded those frames.
3. The user decides which other conversations count, and what happens to pull requests 1 and 2.
