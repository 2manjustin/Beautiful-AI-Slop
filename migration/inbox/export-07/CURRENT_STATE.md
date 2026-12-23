# Current state: EXP-07

"L123" is the line number in the session transcript. Script paths starting with `leos-quest/` mean `migration/inbox/local-environment/originals/older/leos-quest/`.

### EXP-07-S-001: What was finished
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: work done
- stage: cross_stage
- scope: project_specific:leos-quest
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: ffprobe output at L263 and L703; character file check at L536 to L538
- related_files: EXP-07-F-001 to EXP-07-F-012

- 2D Part 1: 20 s, 1080x1920, 24 fps, no audio.
- 3D Part 1: same length and format, 480 frames.
- `leo_character.blend`: 60 character objects, reopened and checked.
- README with story, rig controls and commands.

All are stored in `migration/inbox/local-environment/originals/older/leos-quest/`.

### EXP-07-S-002: What was open at the end
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: unfinished work
- stage: cross_stage
- scope: project_specific:leos-quest
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: L732; L781
- superseded_by: the current show and the migration repository

Part 2, audio, and the GitHub upload to a proposed private repository `leos-quest`. The upload was waiting for the user's sign-in, typed e-mail and name, and approval. Do not resume it: the files are already in the local-environment export.

### EXP-07-S-003: Known flaws of the 3D clip
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: quality
- stage: quality_review
- scope: project_specific:leos-quest
- authority: unresolved
- behavior: observed
- confidence: medium
- evidence: leos-quest/README.md, Known limits; contact sheet of leos_quest_part1_3d.mp4 viewed for this export
- limitations: the last three points are this export's reading of still frames

- A thin seam shows at Leo's neck in close shots (README).
- Hands are plain blocks and do not grip; Leo only touches the poster and tape.
- Diners in the background are motionless blocks.
- Below today's quality floor. Use it for technique, not as a picture target.
