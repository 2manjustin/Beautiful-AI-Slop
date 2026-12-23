# Workflows

Scripts are under `originals/VoiceStudio/scripts/`. They expect to live in `<project>\VoiceStudio\scripts` with `venv`, `models`, `voices`, `takes`, `out` and `cache` beside them. Some contain absolute D: paths.

### EXP-01-W-001: Create a new character voice
- source: conversation "AI voice creation app", 2026-12-22
- topic: creating a voice
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: used for Leo, approved at L876
- related_files: originals/VoiceStudio/scripts/design.py, originals/VoiceStudio/scripts/common.py

Standing: Implemented and verified (Leo).
- **Trigger:** a new character needs a voice. **Inputs:** character description, one or two real script lines.
- **Steps:** 1. Write about 10 different descriptions (pattern in EXP-01-P-001). 2. Generate one take each with VoiceDesign (`design.py`), 24 kHz, fixed seeds. 3. Check words; drop broken takes only. 4. Send numbered files that all say the same lines. 5. The user picks by ear. 6. Copy the winner unchanged to `voices/<name>/voice.wav` and write `voice.json` with name, sample, status and the **exact spoken text**. 7. Verify the copy is identical and treat it as read-only.
- **Approval:** the user, by ear. Never use a voice in an episode before this.
- **Failure and recovery:** all rejected → ask what is wrong (flat, fast, age) and change the descriptions. User changes their mind → move the old voice to `voices/unused/`, never delete.
- **Next stage:** EXP-01-W-003.

### EXP-01-W-002: Add or strengthen an accent without losing the voice
- source: conversation "AI voice creation app", 2026-12-22
- topic: accents
- stage: voice
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: used for Mom and Grandpa, approved at L1190
- related_files: originals/VoiceStudio/scripts/accent.py, originals/VoiceStudio/scripts/accent2.py, originals/project_backup/episode1_look/voice_tools/vc.py
- dependencies: Qwen3-TTS, Chatterbox VC

Standing: Implemented and verified (Mom, Grandpa).
- **Inputs:** the approved voice and its transcript.
- **Route S (Mom's winner):** clone the voice speaking a Chinese sentence (`language='Chinese'`), then use that clip and its Chinese text as the reference to read the English line with `language='Chinese'`.
- **Route T (Grandpa's winner):** act the line with VoiceDesign and a "strong, thick Mandarin Chinese accent" description (EXP-01-P-004), then convert that performance to the character with Chatterbox voice conversion.
- **Steps:** `accent.py` for the light set and the Chinese reference clips, `accent2.py` for the strong set, then `vc.py "source,target_voice,output"` for route T.
- **Checks:** words, plus closeness to the approved voice (`like.py`; Mom .93 to .98). Keep the original safe. Level the listening copies.
- **Lesson:** "light accent" was too weak for the user. Offer light and strong together next time (Proposed).

### EXP-01-W-003: Make an episode's voice lines
- source: conversation "AI voice creation app", 2026-12-22
- topic: episode voice lines
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: produced the released Episode 1 and 2 voices
- related_files: originals/VoiceStudio/scripts/v3_lines.py, originals/VoiceStudio/scripts/env.sh

Standing: Implemented and verified.
- **Trigger:** an approved script. **Inputs:** exact words, speaker, delivery note, seconds available, on or off camera, any swear words.
- **Steps:** 1. Copy the pattern of `v3_lines.py` (one model load for all characters, resumable, 8 takes per line, seeds fixed). 2. `. ./env.sh`, then run in the background with a log file and no short time limit, through the card lock when renders share the card. 3. Mom `language='Chinese'`, Leo `language='English'`. 4. Check words, length and pitch (EXP-01-W-004). 5. Choose one take per line; for flat or sad lines the lowest, most falling. 6. Send one listening file in script order, options labelled A and B. 7. After approval, hand over (EXP-01-W-006).
- **Output:** `out/<episode>/<line>_t<n>.wav` (raw 24 kHz) and `takes.json`.
- **Naming:** clip number + speaker + optional `_z1`/`_z2` or `_MANDARIN` for language variants + `_t<n>`.
- **Quality:** natural speed, whole sentence, no processing.
- **Failures:** out of memory → run alone; run stopped → start again, finished batches are skipped; no output → check disk activity first (EXP-01-K-030).

### EXP-01-W-004: Check takes
- source: conversation "AI voice creation app", 2026-12-22
- topic: checking takes
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: run on Episode 3 and new Episode 2 takes
- related_files: originals/VoiceStudio/scripts/check_any.py, originals/VoiceStudio/scripts/pitch.py

Standing: Implemented and verified.
- From the takes folder, split words across processes: `py -3.13 check_any.py <part> <parts> *.wav` (for example parts 0 to 3 of 4), and run `venv python pitch.py *.wav` at the same time. About one minute for 56 to 64 takes.
- Reject: missing or changed words, clear pitch outliers against the locked voice, clipped openings.
- Do not rank by these numbers (EXP-01-K-002).

### EXP-01-W-005: Check a finished episode before the user uploads
- source: conversation "AI voice creation app", 2026-12-22
- topic: checking a finished video
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: run on Episode 1, L1720 to L1836
- dependencies: ffmpeg, ffprobe

Standing: Implemented and verified (Ep 1).
- **Inputs:** final mp4, script, chosen takes.
- **Steps:** format with `ffprobe`; loudness with ffmpeg `ebur128=peak=true`; `blackdetect=d=0.1:pix_th=0.05` and `freezedetect=n=0.0005:d=1.2`; a contact sheet, read by eye; transcribe the mix to confirm words over music; zoom in on the bleep; compare mouth frames with the voice on camera lines; read every caption against the user's rules.
- **Output:** the full file, and a small phone copy (the full Ep 1 file, 53 MB, was too big for the phone).
- **Tell the user:** what was measured, what only ears can judge, and not to upload the .srt as well when captions are burned in.

### EXP-01-W-006: Handoff from voice to picture and mix
- source: conversation "AI voice creation app", 2026-12-22
- topic: handoff between stages
- stage: cross_stage
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: message exchange between the two chats throughout 2026-12-22
- limitations: improvements inside the entry are proposals

Standing: Implemented and verified between two chats.
- **Must transfer:** line id, exact file path, spoken text, English caption text, speech seconds and slot, on or off camera, level note, bleep words, approval status **with the user's own words**, takes to avoid and why.
- **Where information was lost or retyped:** caption English for Mandarin phrases; word timings; which takes the user really heard; approvals given in one chat but needed in the other; line lists typed into Python scripts by hand.
- **Existing improvement:** `<project>\studio\config\epNN.json` now stores the take and voice per line (made by the episode chat).
- **Proposed:** let the voice script read its lines from that file, and add `approval`, `caption`, `speech_seconds` and `on_camera` fields.
- **Next stage:** lip sync, mix, captions, render, then EXP-01-W-005.
