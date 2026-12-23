# Workflows: EXP-03

### EXP-03-W-001: Rebuild a look against original frames
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: rebuild a look
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: used for design C over six rounds
- limitations: stills only

- Purpose/trigger: a new or rejected look must match a reference video.
- Inputs: 3 reference frames covering the cast and set, a rig, a brief (`originals/briefs/BRIEF.md`).
- Steps: match camera, scale, poses and gaze first; build room and light; then hair, faces, hands. Draft at 480x270/16 spp. After each round put the original above yours, name the three biggest differences and fix those. Maximum six rounds.
- Tools: Blender bpy 5.3.1, `frames.py`, `go.sh`, `gpu.sh`. Dependencies: figure rig and character sheets (ASSETS.md).
- Outputs: F1-F3.png (960x540), compare.jpg, chars.jpg, NOTES.md with strict scores.
- Quality/approval: 8+ from someone who did not build it, then the user approves stills, then a short moving clip.
- Failure and recovery: usage limit: resume from NOTES.md. "Not different enough": change light and room before details.
- Next stage: moving test clip.

### EXP-03-W-002: Independent grading
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: independent grading
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: originals/qa/grades_B.json
- related_files: originals/qa/qa_sheet_final.py, originals/qa/crops.py

- Trigger: a finished clip (`.done` marker) or a new board.
- Steps: 1. confirm nothing is still writing and hash the files; 2. copy them to your own folder; 3. clips: six frames spread across the shot plus the flicker number (`qa_sheet_final.py`); stills: same-region crops (`crops.py`); 4. score with `QA.md`; 5. record score, worst frame and a concrete fix; 6. send anything under 8 to the builder; 7. correct mistakes openly.
- Output: JSON like `originals/qa/grades_B.json`. Its `lk2_board_1613` scores are WITHDRAWN (EXP-03-K-030).
- Failure: a top-band difference above about 5 suggests a camera jump or cut.
- Next stage: redo, or user approval.

### EXP-03-W-003: Two sessions, one project
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: parallel sessions
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: used with the other session on 2026-12-21

- Steps: agree on file ownership; each session writes only in its own folder; freeze shared engine files while a queue renders, because every shot loads them fresh; one owner per background job; one GPU lock; send exact replacements plus stills for merging; quote the user's words when passing on decisions.
- Failure seen: crossed messages twice led to stopped and doubled redo chains. Name ONE owner and check running processes afterwards.
- Information lost today: user decisions given in one chat reach the other only as relayed quotes. Proposed (not done): one shared decision log.

### EXP-03-W-004: Resumable render queue
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: render queue
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified, superseded
- behavior: observed
- confidence: medium
- evidence: originals/briefs/HANDOFF_render_split.md; queue observed running
- superseded_by: the project's studio/ pipeline

- One process per shot; a `.done` marker skips finished shots; delete the marker to redo one; bright laptop-screen shots used 48 samples instead of 24.
- Failure: shots without a marker may hold partial frames (Ep 2 shot 2).

### EXP-03-W-005: Find the light that causes a blow-out
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: light diagnosis
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: EXP-03-K-021

Render the same still with one light off at a time, sample the same pixel area, then change only the light that matters (EXP-03-K-021).
