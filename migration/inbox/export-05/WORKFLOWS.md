# Export 05: Workflows

### EXP-05-W-001: The Corner Booth pipeline
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: production steps
- stage: cross_stage
- scope: project_specific:corner-booth-pipeline
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: Part 1 v1 was produced this way; README.md in the local-environment export
- superseded_by: EXP-02-W-002

1. `config/partN.json`: beats with voice line, shot prompt, effects and HUD values.
2. `generate_clips.py`: start frame plus prompt to a clip; refuses banned words; keys only from the environment.
3. `generate_audio.py`: voice lines with word timings.
4. `generate_sfx.py`: 17 synthesised effects.
5. `render_episode.py`: cuts, HUD, popups, word captions, mix, both formats.
6. `make_extras.py`: subtitles, thumbnails, posting text.

Voice timing decides shot length. That idea survives in `studio/` (EXP-02-W-002). Do not run this version again: see EXP-05-S-002.

### EXP-05-W-002: Keep one character across generated clips
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: continuity
- stage: generation
- scope: reusable_creative
- authority: experimental
- behavior: observed
- confidence: medium
- evidence: user's brief L4; used for two clips
- limitations: only one restaurant booth was tried

1. Take a clean frame of the approved clip:
```
ffmpeg -i clip1.mp4 -vf "select=eq(n\,30)" -vframes 1 ref_frame.png
```
2. Use it as the start frame, with the same style prefix and light words.
3. Save the last frame of a good clip as the next start frame.
4. For a new place, make a new start picture first.

### EXP-05-W-003: Check a render for stutter
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: cadence check
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: medium
- evidence: script written at the end of the session; the first run was refused, so it has never been confirmed
- related_files: scripts/check_cadence.py (LOC-F-651), originals/scripts/common_before_24fps.py

`check_cadence.py` shrinks each video to 160x90 and compares neighbouring frames to flag repeats, reversals, spikes and flicker, and ends with an error if it finds any. It is the most reusable script here. Before relying on it: run it on one known good episode and one Part 1 file, and note that it imports `common.video_info`. Deliberate still shots may be reported as repeats.

### EXP-05-W-004: Independent review with fix list
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: review loop
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: reviewer's report; three render rounds
- related_files: originals/prompts/agents/05_part1_reviewer.txt

A fresh reviewer looked at frames beside the reference, listed problems by severity, fixed general causes in code, rendered again and made before/after sheets at the same seconds. It found real layout faults, but missed the stutter the user saw at once. Always add a motion check and watch the film playing, not only stills.

### EXP-05-W-005: Running several helpers safely
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: helper coordination
- stage: infrastructure
- scope: global
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: events of this session

- Turning plan mode on froze every running helper; one would not accept a relayed "plan mode is off".
- Two helpers used the same scratch folder and overwrote a script: one folder each.
- Sound was regenerated while a render was running, which forced a second render: freeze inputs first.
- One helper reported missing timing files while they were being rewritten: verify claims.
- One graphics card needs a lock. `gpu_lock.py` uses a file lock that expires after 45 minutes.

### EXP-05-W-006: Planned local AI route
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: local generation plan
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: proposed, superseded
- behavior: not_applicable
- confidence: medium
- evidence: helper plans; none was executed to a result
- superseded_by: local Blender pipeline, EXP-02-W-001
- related_files: originals/plans/
- limitations: speed and quality on this PC unknown

Start frames: Qwen-Image-Edit-2511 (4-bit file, fast LoRA), text encoding and drawing in two passes to fit 32 GB RAM. Video: ComfyUI, Wan 2.2 image-to-video 14B, LightX2V LoRA at strength 3 for the high-noise and 1 for the low-noise model, 6 steps, guidance 1, 81 frames, then RIFE to 24 fps. Voice: Chatterbox scored by speaker similarity times (1 minus word error rate). Music: ACE-Step 1.5. FLUX Kontext was avoided for its non-commercial licence.
