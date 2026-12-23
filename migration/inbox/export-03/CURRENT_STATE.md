# Current state: EXP-03

### EXP-03-S-001: Finished in this conversation
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: work done here
- stage: cross_stage
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: originals/qa/grades_B.json; originals/design_c/

Grades for one Ep 2 clip, six Ep 4 still segments, two likeness rounds, designs A, B and C, and interim D and E. Design C: six rounds of stills. Hair, cast light, room and props were tested on stills only, not in motion.

### EXP-03-S-002: Unfinished here, do not resume
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: unfinished work
- stage: cross_stage
- scope: project_specific:brick-sitcom
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: user interruption at line 1391
- superseded_by: designs D and E and later production work

Design C's arms, head turns, Mom's hair and Nai Nai's face. This session's final check of D and E.

### EXP-03-S-003: Where production stood later
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: project status
- stage: cross_stage
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: project files on 2026-12-23: HANDOFF_new_chat.md, studio/README.md, project memory
- limitations: read from files, not produced or tested by this session

Goal: a reusable studio for any video, driven by `studio/config/epXX.json`, vertical 9:16. Episodes 1 to 3 finished; Episode 4 was rendering at 00:27 on 2026-12-23. Permanent content direction is not final. The session "Character creation refinement for brick-sitcom-studio" holds the authoritative history.

### EXP-03-S-004: Live working files are still in a temporary folder
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: files at risk
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: folder paths checked on 2026-12-23

Assets marked `at_risk: false` are safe because a copy is in this package or on D, even if the original is in that folder.

The live `look4` and `final_B` folders were still in the Windows temporary folder on drive C, which a cleanup can empty. This session's own grading files were committed to this package (`originals/final_B/`) and copied to `D:/AI slop for claude/migration_export_03/at_risk_copies/`. Design C is in a backup zip on D. A check on 2026-12-23 found 460 distinct code and note files and 369 .blend files (about 8 GB) there without a match on D. The code files were then copied to `at_risk_copies/temp_only_code/`; the .blend files were not.
