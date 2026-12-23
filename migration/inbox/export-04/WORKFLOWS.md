# Workflows

### EXP-04-W-001: Create or upgrade a character
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: files character_forge.py, sheets.py
- limitations: verified up to stage 05

- **Purpose / trigger:** a new character, or one that drifts.
- **Inputs:** reference photos or frames, short brief, lineup sheet. **Context:** existing DNA files for style.
- **Steps:** write `characters/<ID>.json` with camera-visible facts only; `character_forge.py pack ID`; produce or crop hero, turnaround, expressions, actions, details; compare the DNA with the footage; `character_forge.py add ID <stage> FILE`; write SOURCES.txt; `board`.
- **Tools:** `character_forge.py`, `sheets.py`, ffmpeg.
- **Output:** DNA file, approved refs, prompt pack. **Quality:** every view is the same figure. **Approval:** user, per character.
- **Failure and recovery:** a drifting detail goes into `never`, then re-pack. A new hero means redoing the later stages.
- **Next stage:** EXP-04-W-002 or EXP-04-W-008.

### EXP-04-W-002: Local episode from JSON to video
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: generation
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: files episodes/epNN.json, references/episode-format.md
- limitations: status on 2026-12-23: superseded by `PROJECT/studio` in later chats

- **Inputs:** `episodes/epNN.json` following `references/episode-format.md`.
- **Steps:** `director.py EP OUT --check`; `voices.py EP OUT`; `director.py EP OUT --stills --preview`; look at every still; show the user; after approval `director.py EP OUT`; `assemble.py EP OUT`.
- **Outputs:** timing.json, voice files, frames, MP4.
- **Failure:** faces hidden by booths, wrong facing. **Recovery:** fix marks and cameras, re-render with `--shots`.
- **Handoff data:** timing.json carries line times **and expressions** to the renderer (EXP-04-K-031).

### EXP-04-W-003: Rebuild segments of an existing video
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: editing
- stage: editing
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: files segments.json, manifest.json, build_plan.py
- limitations: verified as previews of two episodes only; status on 2026-12-23: paused, method reusable

- **Inputs:** source video, segment table (`segments.json`), reference sheets.
- **Steps:** split at cuts and classify; one agent per episode copies who, what, framing and beats; read burned-in subtitles and boxes into `manifest.json` with times; stills; grading; board for the user; motion; `build_plan.py`; `splice.py plan.json out.mp4`.
- **Rules:** shot lengths add up exactly to the segment; original audio untouched; text drawn after rendering.
- **Next stage:** EXP-04-W-005, then delivery.

### EXP-04-W-004: Grade, redo, double-check
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: shared_infrastructure
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U13; files qa_sheet.py (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: the user asked for the method in U13 (grade 1 to 10, redo under 8, have agents double-check); the exact rubric is the assistant's

- **Trigger:** every still and clip. **Inputs:** the render, the original frame, reference sheets.
- **Steps:** builder scores with the rubric (EXP-04-P-005); under 8 is redone, up to 5 tries; lessons are written down and applied to later frames; a fresh reviewer scores without seeing earlier scores; their fixes go back to the builder; the user gets a board with the scores as given.
- **Clips:** at least 6 frames across the clip plus a flicker check (`qa_sheet.py`).
- **Failure:** still under 8 after the limit: say so plainly and name the cause.

### EXP-04-W-005: Subtitles, boxes and splice
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: editing
- stage: editing
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: files overlay.py, splice.py
- limitations: status on 2026-12-23: horizontal 1920x1080 only

- `overlay.py`: `subtitle()` and `hud()` draw transparent PNGs; `splice.py` fits each clip to its exact length, overlays them and lays the original audio on top.
- **Limits:** positions assume 1920x1080 and need new layouts for vertical video; needs Segoe UI Bold.

### EXP-04-W-006: Compare several looks
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: files crops.py

- Give separate agents the same three target frames and separate folders, one shared brief, a round limit and one GPU lock. `crops.py` lines up each character with the original and prints colour figures. Build one board, original on top. The user picks per part, not only per design.

### EXP-04-W-007: Motion clip with real audio
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: animation
- stage: animation
- scope: shared_infrastructure
- authority: experimental
- behavior: observed
- confidence: high
- evidence: files lipsync.py, actor.py, handmorph.py, fx.py, texb.py
- limitations: status on 2026-12-23: concept carried on elsewhere

- `clip.py prep` builds and bakes a .blend on the CPU; `bash mk.sh TAG` renders GPU slices, grades and adds audio. Uses `lipsync.py`, `actor.py`, `handmorph.py`, `fx.py`, `texb.py`.
- **Not done:** integration into director.py. An 8-point plan is in M/NOTES.md (Proposed).

### EXP-04-W-008: Higgsfield prompt pack (lane B)
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: generation
- stage: generation
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: comparison of the named files and records on 2026-12-23
- limitations: status on 2026-12-23: blocked by the no-credits rule

- `dual.py plan ROOT epNN` writes prompts, a reference legend and settings per part. Everything stops before Generate. Do not run without the user's word.

### EXP-04-W-009: Backup and handoff between chats
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: files pack.py
- limitations: status on 2026-12-23: yes, paths need care

- `pack.py` zips the working folders and tests the archives; HANDOFF_new_chat.md holds goal, rules, state, next steps, files and lessons.
- A new chat starts with: `Read HANDOFF_new_chat.md and continue from "Next steps".`

### EXP-04-W-010: Where information was lost or typed twice
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: handoff between stages
- stage: infrastructure
- scope: shared_infrastructure
- authority: proposed
- behavior: desired
- confidence: high
- evidence: EXP-04-K-031, EXP-04-D-018 and the compilation records
- limitations: the single shot record is an idea; it was not built

Observed: expressions lost between episode file and timing.json; speakers wrong in briefs; box positions guessed from burned-in pictures; original Higgsfield prompts not in the history; scores spread over qa.json, review.json, logs and chat; skill, engine and design code drifting into separate copies.
Proposed (not built): one shot record that carries speaker, line, expression, box, camera, props, approval and scores through every stage.
