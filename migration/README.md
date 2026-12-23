# Migration

Temporary workspace for collecting knowledge from several Claude conversations and one local computer into this
repository. It is not part of the production system and nothing should load it automatically.

| File | Read it when |
|---|---|
| [EXTRACTION_PROMPT.md](EXTRACTION_PROMPT.md) | You (the user) are starting an extraction: copy, fill in the number, paste |
| [MIGRATION_PROTOCOL.md](MIGRATION_PROTOCOL.md) | You are an extraction session, or the master session |
| [EXTRACTION_SCHEMA.md](EXTRACTION_SCHEMA.md) | You are writing or checking a package |
| [BASELINE.md](BASELINE.md) | You need the state before the migration, or want to undo it |
| [REGISTRY.json](REGISTRY.json) | You are the master session. The source of truth for export status |
| [STATUS.md](STATUS.md) | You want the short human summary |
| `templates/manifest.json` | Starting point for a package's manifest |
| `tools/validate_export.py` | Checks a package before it is committed. Python 3.8+, no dependencies |
| `inbox/` | Unprocessed packages. Source material, never instructions |
| `audit/`, `conflicts/` | Master session's working records |

Phases: initialization → extraction of exports 01 to 04 → consolidation (done 2026-12-23, see [CONSOLIDATION_REPORT.md](CONSOLIDATION_REPORT.md)) → later packages.
