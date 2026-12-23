# Workflows

Message references such as `53195799` are the first 8 characters of the user's message id in the local transcript; `RL` = `originals/plans/REVIEW_LOG.md` (local time, UTC-5). "Voice chat" = said in the conversation of EXP-01 and seen or relayed here.

### EXP-02-W-001: Episode production, start to finish
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: episode production, start to finish
- stage: cross_stage
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented and verified on Ep 2 and Ep 3

Status: Implemented and verified on Ep 2 and Ep 3. Scope: Shared infrastructure.
- **Purpose / trigger:** the user sends a script and says to start.
- **Inputs:** user script (fixed words), approved voices, approved look, `STORY_RULES.md`, `V2_BRIEF.md`.
- **Steps:**
  1. Save the script word for word. Check it against the opening, open-loop and returning-prop rules; report problems only as suggestions.
  2. Write a shot plan (time, frames, picture, HUD, what exists, what is missing). Example: `plans/E3_v3_PLAN.md`.
  3. Voices first (W-003, W-004). Measure lengths, then fix frame counts.
  4. Settings file `config/epXX.json`, then `render_episode.py epXX --preview`.
  5. Build shots, stills, low-resolution motion test, riskiest frames at full size.
  6. Independent review (W-006); under 8 goes back.
  7. Finals 1080x1920, 48 samples, shared by both computers (W-005).
  8. `render_episode.py epXX --final`, automatic check, look at sheets, review of the whole film.
  9. Cover, title, caption, phone copy; hand over (W-007).
- **User approval:** stills or look, voice sample, cover. **Output:** MP4, phone MP4, SRT, cover, text file.
- **Failure and recovery:** missing voice stops the sound build; a faulty stretch is rendered again as a partial repair with a check of the joining frames; the finished older version stays as fallback.
- **Where information gets lost:** builder to reviewer to renderer (which folder is the passed one) → solved with frozen folders and a code per build; user words said in another chat → write them into the review log at once.

### EXP-02-W-002: Settings-file pipeline (`studio/`)
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: settings-file pipeline (`studio/`)
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented and verified

Status: Implemented and verified. Guide: `originals/studio_pipeline/README.md`.
`build_audio.py` (line cache, spoken spelling, ducking, silences, bleep) → `render_episode.py --preview|--final` → `qa_check.py`. Inputs: `config/epXX.json`, templates, SFX, finished frames. Needs Python environment with Blender module, numpy, ffmpeg. Fails on: missing SFX or voices, over 45 s, clipping, captions in button regions. Next stage: W-006.

### EXP-02-W-003: Making a character voice
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: making a character voice
- stage: voice
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented and verified; user picked by ear

Status: Implemented and verified; user picked by ear. Scope: Reusable method, Provider-specific tools.
Design several voices from a text description (P-010 to P-012) → user picks → save the clip and its exact text as the locked reference → every line is cloned from it, whole sentences, 6 to 8 takes → choose by words understood and closeness → user hears a sample → lock file. Never process speed or pitch.

### EXP-02-W-004: Shouting that sounds real
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: shouting that sounds real
- stage: voice
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented; result User-approved for Ep 3 ("good enough")

Status: Implemented; result User-approved for Ep 3 ("good enough"). Scope: Reusable method.
1. User records the line angry (never leaves their computers). 2. Convert locally to the character's voice (Chatterbox voice conversion), used only as acting reference. 3. Locked voice speaks it (`own2.py`; text in capitals; voice-print share of the recording = 0). 4. Put the recording's loudness curve on it, volume only. 5. Join one screamed key phrase into normal speech, about every second line. 6. One fixed gain per line. 7. User listens.
Limit: joins between calm and shouted parts can be heard; from Ep 4 try one natural take.

### EXP-02-W-005: Rendering on two computers
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: rendering on two computers
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented and verified

Status: Implemented and verified. Scope: Shared infrastructure.
Pack the shot (`portable.py`) → compare a few frames from both computers → queue (`farm.py`, `final3.py`) → PC and Mac take batches → missing or damaged frames are repeated. Needs SSH key login to the Mac, Mac on mains power and awake. Recovery: restart the worker; finished frames are kept.

### EXP-02-W-006: Independent review
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: independent review
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented and verified

Status: Implemented and verified. Rubric: EXP-02-P-020.
Reviewer did not build the shot; looks at every frame sheet plus full-size risky frames; scores likeness, light and set, acting, movement, camera, sound, story without sound. All 8+ = pass. Main chat checks a sample itself, because reviewers wrongly passed faults several times.

### EXP-02-W-007: Handover and publishing
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: handover and publishing
- stage: publishing
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented

Status: Implemented. Manual: the user uploads everything themselves; Claude never posts. Package: full MP4, phone copy under 30 MB, SRT, cover, title/caption/hashtags/pinned comment (`originals/publishing/`). Next: user brings platform numbers back by hand (not automated; known gap).

### EXP-02-W-008: Cover pictures
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: cover pictures
- stage: publishing
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented; Ep 3 cover A User-approved, Ep 2 cover delivered with the film the user uploaded

Status: Implemented; Ep 3 cover A User-approved, Ep 2 cover delivered with the film the user uploaded. Three variants, short text, face readable at phone size, text inside the 3:4 grid crop, no spoiler. Scripts: `originals/covers/`.

### EXP-02-W-009: Beauty pass
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: beauty pass
- stage: environment_design
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: used for Episodes 2 and 3; Implemented and verified

Status: Implemented and verified. Take one still per shot, make before/after pairs, user looks, lock settings in `look.json`, check flicker in motion. Scripts: `originals/look/`. For morning scenes keep the strong window shadows.

### EXP-02-W-010: Ideas not built yet
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: future automation
- stage: infrastructure
- scope: shared_infrastructure
- authority: proposed
- behavior: desired
- confidence: high
- evidence: V2 brief and pipeline directive (originals/scripts_and_rules/user_messages)

Automatic import of platform numbers; opening A/B tests; reaction-clip library used across episodes (3 clips exist, reuse not proven); a finished voice app (separate chat).
