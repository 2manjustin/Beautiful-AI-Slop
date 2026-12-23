# Current state: local environment

### LOC-S-001: Production is paused
- source: read-only inventory of the PC, 2026-12-23
- topic: status
- stage: cross_stage
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: observed
- confidence: high
- evidence: originals/main/render_work/swarm/look4/REVIEW_LOG.md entry 2026-12-23 00:40 "USER: PAUSE everything"
- related_decisions: EXP-02-S-014

No render may start until the user says go. Nothing was started for this export.

### LOC-S-002: Episode 3 finishing steps still open
- source: read-only inventory of the PC, 2026-12-23
- topic: episode 3
- stage: editing
- scope: project_specific:brick-sitcom
- authority: unresolved
- behavior: observed
- confidence: high
- evidence: originals/main/render_work/swarm/look4/REVIEW_LOG.md entry 2026-12-23 00:40

After the go: look at the caption frames, notice that "DEGREES?!" stands alone for 1 s, make the phone copy again (half written), and copy the final from `studio/build/ep03/final/ep03.mp4` to `samples/ep3_final`. That folder still holds an older complete version.

### LOC-S-003: Episode 4 open shots
- source: read-only inventory of the PC, 2026-12-23
- topic: episode 4
- stage: generation
- scope: project_specific:brick-sitcom
- authority: unresolved
- behavior: observed
- confidence: medium
- evidence: originals/main/render_work/swarm/look4/REVIEW_LOG.md

Done: h1, h2, h3c. Open: h3a, h3b, c9_r2, c8a, c8c, c3a, c3b, c4 to c7, and the voices. Better screams are the goal.

### LOC-S-004: Episode 5 waits
- source: read-only inventory of the PC, 2026-12-23
- topic: episode 5
- stage: script
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: originals/main/memory-notes/episode-status.md
- related_decisions: EXP-02-S-006

The user's draft "County Booth Four" is saved and starts after Episode 4, script unchanged.

### LOC-S-005: Older projects are stopped
- source: read-only inventory of the PC, 2026-12-23
- topic: older projects
- stage: cross_stage
- scope: global
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: last messages in the conversations named in LOC-K-007 to LOC-K-012

Leo's Quest, Main Quest, Corner Booth pipeline, Kinora and AI SLOP TIME show no activity after 2026-12-21. A disabled daily task `CornerBoothToYale-Daily` is left over; it never ran.

### LOC-S-006: Parked laundry room
- source: read-only inventory of the PC, 2026-12-23
- topic: parked scene
- stage: environment_design
- scope: project_specific:the-last-dryer
- authority: unresolved
- behavior: observed
- confidence: medium
- evidence: originals/main/story_research/scripts; project_backup/parked_laundry_room on the PC

A first draft for "The Last Dryer" exists and was below the quality floor. The three pilots are unused proposals.

### LOC-S-007: What this export did not check
- source: read-only inventory of the PC, 2026-12-23
- topic: gaps
- stage: cross_stage
- scope: global
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: manifest.json coverage.gaps

The MacBook (`~/brick_render`) was not visible and needs its own export. Exported code was not run, and films were not watched.
