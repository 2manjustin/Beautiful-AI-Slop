# Assets: local environment

### LOC-A-001: What this package contains
- source: read-only inventory of the PC, 2026-12-23
- topic: asset overview
- stage: cross_stage
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: manifest.json

`originals/main` is the current project: memory notes, research, studio extras, episode look code, review helpers, comparison boards. `originals/older` is historical: Leo's Quest, Main Quest kit, Corner Booth pipeline, Kinora, AI SLOP TIME, Part 1 handoff. `originals/listings` has checksums and at-risk lists.

### LOC-A-002: Original clip
- source: read-only inventory of the PC, 2026-12-23
- topic: root reference
- stage: research
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: originals/older/quest-kit/kit/yale-quest-kit/clips/ep01/shot01.mp4 (hash equals the user's downloaded file)

`shot01.mp4` (4,054,240 bytes) is the clip the whole project started from. The older notes say to keep it unchanged.

### LOC-A-003: Episode 4 kit
- source: read-only inventory of the PC, 2026-12-23
- topic: episode kit
- stage: generation
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: originals/main/project_backup/current_kit_2026-12-23

Code and notes for the Episode 4 places and cast. The full 2.1 GB backup with Blender files and frames stays on the PC.

### LOC-A-004: Files changed before committing
- source: read-only inventory of the PC, 2026-12-23
- topic: redactions
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: manifest.json descriptions marked "Redacted copy"

Four files differ from the PC: `macbook-second-renderer.md` and `farm.py` (Mac address), `REVIEW_LOG.md` (name of a private recording), `autorun_state.json` (account ID and clip links). Files named CLAUDE.md or similar carry `.original` in the name so they are never loaded as instructions.

### LOC-A-005: Private or large files that are only referenced
- source: read-only inventory of the PC, 2026-12-23
- topic: references
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: manifest.json entries with storage "referenced"

The user's own voice recordings, finished films, Blender scenes, models and render folders stay on the PC. The manifest gives their location and, where measured, size and SHA-256.
