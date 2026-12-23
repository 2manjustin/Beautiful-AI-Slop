# Conflicts

### EXP-04-C-001: Two project folders with different contents
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

Notes from other chats say the C: Desktop folder is only a link to `D:/AI slop for claude`. On 2026-12-23 it was an ordinary folder without `studio/`, `VoiceStudio/` or `render_work/`, and with an older HANDOFF_new_chat.md. Scripts such as pack.py still write to C:. **Risk:** a session may read stale instructions or save to the wrong place. **Treat D: as current.** Nothing was changed.

### EXP-04-C-002: Which look is current
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: environment design
- stage: environment_design
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

SKILL.md and look-and-qa.md describe the dark-wood room and the older figures; the user later asked for the original's tan-walled room. Later chats moved on again. **Use the latest approved stills, not this skill text.**

### EXP-04-C-003: The user praised a look that was later replaced
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: messages and record lines U14, U19, U24, U25 (U = message in originals/user-source/user_messages_verbatim.md)

U14 and U19 praise the old look; U24 and U25 move past it. Both are true. The latest preference is closeness to the Higgsfield original.

### EXP-04-C-004: The letters A, B and C mean two different things
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: messages and record lines U12, U25 (U = message in originals/user-source/user_messages_verbatim.md)

First round (samples, 05:43 to 06:00 UTC on 2026-12-21) and second round (designs, 22:51 UTC). "B's hair with C's figures" (U12) refers to the first; "Design B" and "C's dumplings" (U25) to the second.

### EXP-04-C-005: The skill text lags behind its rules
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

SKILL.md still says 12 fps stop-motion and CPU rendering, and the season guide, format example and Episodes 1 to 6 still say IVY HALL, while the user wants smooth 24 fps and YALE. The skill zip is older than the unpacked skill. Designs B, D and E were never merged into the skill.

### EXP-04-C-006: Leo's hair: glossy or matte
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

DNA says "glossy jet black". Measurements of the originals call for matte, neutral charcoal. The figure briefs use matte.

### EXP-04-C-007: Mr. Wu or Mr. Whitfield
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: medium
- evidence: comparison of the named files and records on 2026-12-23

The first brief says the interviewer uses the MR_WU look. The rebuilt interview uses the GRANDPA model named "Mr. Whitfield" (EP4hq notes, box text "MR. WHITFIELD"). Yet segment 40 treats the same man as Grandpa. Ask the user whether he is family or a visitor before any reuse.

### EXP-04-C-008: Self-scores against outside scores
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

qa.json files (builders) often say 8 or more where review.json or later reviews say 5 to 7.5. **The outside score wins.**

### EXP-04-C-009: Compilation remake or reusable studio
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: concept
- stage: concept
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

This chat aimed at remaking the 306 s video. Later chats say that is no longer the goal. Keep the remake as history.

### EXP-04-C-010: Real university name and crest
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: publishing
- stage: publishing
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

The skill avoided real brands; the user explicitly wants YALE. No rights check was made for publishing. The user should be aware of this open point.

### EXP-04-C-011: Horizontal tools, vertical format
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: captions
- stage: captions
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

Overlay, splice and staging assume 1920x1080. Later production is 1080x1920.

### EXP-04-C-012: Project story in shared tools
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23

Tools here carry the restaurant, cast and YALE inside them. The user's permanent content direction is not final. Separate the engine from the series when consolidating.

### EXP-04-C-013: brick-sitcom-rebuild describes an older state
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: outdated status
- stage: infrastructure
- scope: project_specific:brick-toy sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: 2manjustin/brick-sitcom-rebuild@0587ccbb:STATUS.md; originals/handoffs/HANDOFF_new_chat.D-drive.later-chats.md

STATUS.md there is from 2026-12-22 and says nothing is approved, D and E are not picked and the look is still open. Notes from later chats say E was chosen as the base and Episodes 1 to 3 are finished. It also lists files missing from that repository; the staging, splice tools and design code among them are now in this package or in the backup zips named in the manifest.
