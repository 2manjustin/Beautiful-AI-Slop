# Export 05: Knowledge

### EXP-05-K-001: Filter-safe wording for hosted video models
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: prompt filters
- stage: generation
- scope: reusable_creative
- authority: superseded
- behavior: observed
- confidence: medium
- evidence: user's pasted brief, L4; described there as found in iterative testing, which this chat did not repeat
- related_files: originals/prompts/USER_PASTED_BRIEF_verbatim.md
- superseded_by: local Blender pipeline, EXP-02-W-001

Words that got prompts refused, and the replacement:

| Avoid | Use |
|---|---|
| "Blocky 3D video game style" | "Stylized low-poly 3D animation" |
| "student", "high school", "classmates", "AP Calculus", "textbooks" | "young adult character", "thick hardcover books", "notebooks", "laptop" |
| "Yale", "Ivy League", "college pennant" | "crisp navy blue triangular wall banner", "grand sunlit Gothic stone university gate" |

Yale then appears only in voice, captions and HUD. This matters only if a hosted video generator is used again; the user's own Blender render has no such filter.

### EXP-05-K-002: One beat per clip
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: shot planning
- stage: storyboard
- scope: reusable_creative
- authority: superseded
- behavior: desired
- confidence: high
- evidence: user's pasted brief, L4
- superseded_by: EXP-02-K-020
- related_files: originals/prompts/USER_PASTED_BRIEF_verbatim.md

Give a generator one visual beat of 5 to 8 s: no script, dialogue, sound cues, HUD text or duration in the prompt. If a line is longer than a clip, cut between 2 or 3 angles (wide, over the shoulder, hands) instead of stretching one. The cutting idea is still useful in Blender; the current tempo rule (EXP-02-K-020) is faster.

### EXP-05-K-003: What image-to-video needs
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: start frames
- stage: generation
- scope: reusable_creative
- authority: experimental
- behavior: observed
- confidence: medium
- evidence: two Wan 2.2 clips made; prompt helper's report, L592
- related_files: originals/clips/p1_c2a_wan22.mp4, originals/clips/p1_c2b_wan22.mp4

The start frame fixes face, room and camera; the prompt mainly drives motion. A new location therefore needs a new start picture, not only new words. Chain from a named good clip's last frame, never automatically from "the previous one", so a weak take does not spread. Check each clip before chaining. The helper's limit of about 3 chained clips before drift was a judgement, not a test.

### EXP-05-K-004: Free cloud video quota
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: free Wan 2.2 and LTX demos
- stage: generation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: generate_clips.log and ltx_test.log: 62 s for a clip, then quota refusal

The public Wan 2.2 demo gave usable 832x480, 16 fps, about 5 s clips in roughly a minute. After two kept clips the daily quota was gone (105 s requested, 66 s left, about 24 h wait). The LTX demo drew on the same quota. Good for a test, useless for an episode. Quotas may have changed since.

### EXP-05-K-005: More helpers did not fix the bottleneck
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: helper use
- stage: infrastructure
- scope: global
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: 14 helpers ran; no new video clip came out after 04:48 UTC

The limit was graphics-card quota and downloads, not planning or code. Extra helpers cost roughly 60,000 to 160,000 tokens each and produced plans, scripts and settings that never ran. Start helpers only when their inputs exist.

### EXP-05-K-006: Causes of the stutter the user saw
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: motion smoothness
- stage: animation
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: user complaint L691; renderer helper measured 160 repeated frames of 1200 in Part 1
- related_files: originals/plans/plan_11_smooth_renderer.md

Causes: 24 fps footage put into a 30 fps file (every fifth frame repeated); 0.75x slow motion made by repeating frames; clips played forward then backward; motion interpolation tearing hands and laptop; smear plus white flash at cuts; two quest panels visible while one moved.

Rules drawn from it: 24 fps from start to finish, play at 1.0x, never repeat frames or reverse clips to fill time, hard cuts, enough shots for the line. Current work already uses 24 fps (EXP-02-K-033).

### EXP-05-K-007: Converting 16 fps to 24 fps
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: frame interpolation
- stage: animation
- scope: shared_infrastructure
- authority: experimental
- behavior: observed
- confidence: medium
- evidence: comparison strips, looked at again for this export
- related_files: originals/reviews/interpolation/

Repeating frames jerks. ffmpeg motion interpolation tears fast hands and edges. Blending keeps shapes but shows ghost edges, including double eyes, in fast motion; the helper preferred it as least bad. RIFE (three times, then every second frame) was planned as better and never tested. Rendering at 24 fps avoids the problem.

### EXP-05-K-008: HUD and caption lessons from Part 1
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: readability
- stage: captions
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: reviewer's report and before/after sheets
- related_files: originals/reviews/part1_review_report.md, originals/reviews/compare_vertical.jpg

Still useful with the game-HUD bars:

- HUD text about 56 to 64 px at 1080p; smaller text looked weak.
- Choose the panel position per shot so it never covers the pennant or a face; do not let it jump.
- Place captions first, then popups around them. In a close-up, captions go above the head or to one side.
- Vertical crop follows the head with about 12% margin and resets at each cut. Medium shots lose the pennant, so compose for vertical from the start.
- A cliffhanger alert stays until the end. Fade picture over 10 frames and sound over 1.2 s.

Not solved: small popups still touched hair and forehead.

### EXP-05-K-009: Mix settings that measured well
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: sound mix
- stage: music_sound
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: final files: -13.9 LUFS, -1.8 dBTP, range 10 LU

Voice at -19 LUFS before the mix. Music -6 dB, another 7 dB down under speech and 10 dB down under stings. Effects between -5 and -13 dB each instead of one shared level. Limiter, then two-pass linear loudness to -14 LUFS with a -1.5 dBTP ceiling. This agrees with EXP-02-K-055. The user judged only the voice, not the mix.

### EXP-05-K-010: Effects must survive phone speakers
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: sound effects
- stage: music_sound
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: audio check helper's report and generate_sfx.py; checked by measurement, not by the user's ear

Thuds and heartbeats need energy between 180 and 1600 Hz. Avoid harsh dings at 2 to 5 kHz, delayed left/right copies (they cancel in mono) and raw square waves. The 17 effects are synthesised with fixed seeds, so generate_sfx.py recreates them without licences.

### EXP-05-K-011: Do not trim voices too tightly
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: voice trimming
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: audio check helper found cut word endings at -42 dB and changed the setting

Silence trimming at -42 dB cut soft word endings. -60 dBFS with 0.05 s before and 0.12 s after kept them.

### EXP-05-K-012: This PC and its traps
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: Windows setup
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: commands and errors in the session

Ryzen 5 5600X, 32 GB RAM, RTX 3070 with 8 GB, Windows 10.

- ffmpeg from winget was not on PATH in open shells; the scripts look it up in the WinGet packages folder.
- The WindowsApps `python` is a stub; call the real Python 3.12.
- Printing special characters crashes in cp1252: use `sys.stdout.reconfigure(encoding="utf-8")`. `PYTHONIOENCODING` is ignored with `-I`.
- Plain `pip install torch` gives a processor-only build; use the CUDA package index.
- faster-whisper failed to open audio through its own reader; pass it a number array.
- Downloads ran at about 1 to 4 MB/s, so a 38 GB model set is hours.

### EXP-05-K-013: Local AI video never ran here
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: local generation
- stage: generation
- scope: shared_infrastructure
- authority: experimental
- behavior: observed
- confidence: high
- evidence: folder listing of D:/CornerBoothAI on 2026-12-23
- related_files: D:/CornerBoothAI

ComfyUI and its add-ons are installed. The only large model file is an unfinished 1.37 GB part. Local Wan video, Qwen image editing, Chatterbox cloning and ACE-Step music were all stopped before a first result. There is therefore no evidence about speed or quality of these on 8 GB.

### EXP-05-K-014: Story beats that fit the user's own request
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: study versus restaurant
- stage: script
- scope: reusable_creative
- authority: proposed
- behavior: not_applicable
- confidence: medium
- evidence: user's request L691; beats written by a helper, never approved
- related_files: originals/scripts/build_story.py

The user asked for the struggle of studying while serving customers, with a wave of people so the character cannot work. Reusable beats:

- "Sit down. Solve one line. Stand up." repeated.
- A worksheet pulled out for ten seconds at the kitchen counter, then a party of twelve arrives.
- Table nine's dumplings: a running joke paid off at the end.
- An open-orders counter as a visible conflict meter.
- Dad says: write about this.

Full text: config/part1.json to part4.json in the local-environment export. At about 58 s each they are too long for the present rule.
