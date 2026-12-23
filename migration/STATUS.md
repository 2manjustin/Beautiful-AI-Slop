# Migration status

Updated 2026-12-23 by the initializer. Short summary of `REGISTRY.json`, which wins if they differ. Master session only.

**Initialization commit:** `b9de296eee89987d82eb5062bc9992c994cdd1ac` (start of every extraction branch)

**Phase:** initialization done; waiting for extractions. Consolidation has not started.

| Export | Source | Status |
|---|---|---|
| EXP-01 to EXP-10 | Not assigned yet | pending |
| LOC | Local computer | pending |

**Next**

1. The user gives each relevant conversation a number and pastes the prompt from `EXTRACTION_PROMPT.md`.
2. The local-environment export runs early, because some production files are in a temporary folder.

**Open decisions for the user**

- Which conversations are in scope (candidates are listed in `REGISTRY.json`).
- Where large assets will live. Decide after the manifests show the total size.
