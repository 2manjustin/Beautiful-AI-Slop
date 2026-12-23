# Assets: EXP-06

`[L123]`-style numbers are lines of the session record 751a10c1. Clock times are UTC on 2026-12-20 unless stated.

### EXP-06-A-001: The seven Higgsfield clips
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: style reference clips
- stage: quality_review
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: SHA-256 comparison with export 04

Already stored in export 04, `originals/higgsfield-clips/`. Names used in this chat: 065707 = ep01_shot02, 070050 = ep05_shot03, 070359 = ep04_sceneA, 142457 = ep01_sceneA, 142827 = ep01_sceneB, 142946 = ep01_sceneB_kling. The first test, 065214, was never downloaded here. Prompts: EXP-06-K-001.

### EXP-06-A-002: Line-up pictures
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: character references
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: sheet_B.png has the SHA-256 of refs/cast_funny.png; sheet_A.png compared by eye with refs/cast.png

Full size in export 03: `originals/brick-sitcom-studio/assets/sheet_A.png` (main cast) and `sheet_B.png` (funny cast). `refs/cast.png` in the kit is only a 600x337 preview of sheet A.

### EXP-06-A-003: 17 clean start pictures
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: keyframes
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: refs/keyframes/; viewed as contact sheets at L3609 and L3642

864x480 stills cut from the clips, no panels: Leo by the pillar, at the laptop, close-up, with tray; Mom in the window; Mr. Whitfield with tea; Gary at the door; Chef Bao; Mia; Servo; the dark restaurant. Good pose, light and likeness references. `family_booth` shows "YEY" on the pennant: do not copy that lettering. `servo_floor` was brightened. In the local-environment package, `originals/older/quest-kit/kit/yale-quest-kit/refs/keyframes/`.

### EXP-06-A-004: Kit, scripts and studio code
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: code and scripts
- stage: infrastructure
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: SHA-256 comparison with the local-environment manifest
- superseded_by: the current studio folder and Blender kit

The project's text and code files are already in the local-environment package under `originals/older/quest-kit/`. `originals/workspace_files_sha256.tsv` lists every workspace file with its hash and where a copy exists.

### EXP-06-A-005: Large videos that were not copied
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: renders
- stage: editing
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: folder listing and ffprobe
- superseded_by: later episodes

Still only in the app's session folder: episodes 1 to 5 (wide and vertical), the vertical season, single three.js clips and the HyperFrames scene (32.8 MB, phone copy 13.6 MB). **That folder is deleted if the chat "Video tutorial with Higgsfield connector" is deleted.** The wide season has a backup (EXP-04-F-221). A contact sheet of the HyperFrames scene is in `originals/hyperframes_ep02_sceneA_sheet.jpg`.
