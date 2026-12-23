# Prompts, scripts and settings

Message references such as `53195799` are the first 8 characters of the user's message id in the local transcript; `RL` = `originals/plans/REVIEW_LOG.md` (local time, UTC-5). "Voice chat" = said in the conversation of EXP-01 and seen or relayed here.

Masked in the copies: `<user>`, `<mac-user>`, `<mac-address>`, `user_recording`. Set real paths before running a script.

### EXP-02-P-001: Master style suffix
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: master style suffix
- stage: infrastructure
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: V2 brief, user message `a942ddc9`

(Project-specific, User-approved, from the V2 brief). Use at the end of every picture or video prompt; not needed for our own Blender renders. File: `originals/studio_pipeline/templates/style.json`.
> Stylized 3D blocky plastic toy-figure animation, glossy-matte ABS vinyl texture, blocky torsos and arms, C-shaped hands, expressive dot eyes, warm cinematic tungsten lighting, shallow depth of field, cozy family Chinese restaurant interior with wood-paneled walls, red vinyl booths, glowing red paper lanterns, and a navy blue "YALE" pennant hanging on the wall.

### EXP-02-P-002: Character specifications
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: character specifications
- stage: infrastructure
- scope: project_specific:corner-booth-to-yale
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: file named below

(Project-specific). Current cast text: V2 brief section 2 (`user_messages/USER_V2_BRIEF_verbatim.md`). Detailed older character files with colours and "never" lists, plus staged picture prompts per character: `originals/skill_v2/characters/` (Historical; useful for generators, the current Blender figures differ; see EXP-02-C-006).

### EXP-02-P-010: Voice design, Mom, strong accent
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: voice design, mom, strong accent
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: voice chat: user on Mom strong_4 and Grandpa strong_2, 2026-12-22
- limitations: EXP-01 holds the exact recipe and take of the locked voice; use it if it differs

(Provider-specific: Qwen3-TTS VoiceDesign; approved family "strong"). `originals/voice_tools/voicestudio/accent2.py`:
> Female, late 40s, Chinese immigrant mother speaking English as a second language with a strong, thick Mandarin Chinese accent: Mandarin vowels and rhythm, clipped syllables, softened final consonants, tonal pitch. Sharp, rapid-fire, mock-offended, building a guilt trip. Every word understandable. Real person, not a caricature.

### EXP-02-P-011: Voice design, Grandpa, strong accent
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: voice design, grandpa, strong accent
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: voice chat: user on Mom strong_4 and Grandpa strong_2, 2026-12-22
- limitations: EXP-01 holds the exact recipe and take of the locked voice; use it if it differs

(same file):
> Male, late 70s, Chinese immigrant grandfather speaking English as a second language with a strong, thick Mandarin Chinese accent: Mandarin vowels and rhythm, clipped syllables, softened final consonants, tonal pitch. Low, warm, slow and deadpan. Every word understandable. Real person, not a caricature.

### EXP-02-P-012: Voice design, ten Leos
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: voice design, ten leos
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: desired
- confidence: high
- evidence: file named below

(`voicestudio/common.py`, list `LEOS`). The user picked sample 04; the numbering of samples against this list is not confirmed: Unresolved.

### EXP-02-P-013: Shouting lines in capitals
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: shouting lines in capitals
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user message `08f002c4` on the PURE FUCKING SHAKESPEARE take

(Implemented; the level the user liked is line 4, seed 5, voice-print share 0). `originals/voice_tools/mad_voice_ep3/own.py`, `own2.py`:
> TWELVE MINUTES! SIX HUNDRED FIFTY WORDS! ZERO BACKSPACE! PURE FUCKING SHAKESPEARE! I LITERALLY told NEW HAVEN to BUILD MY STATUE!

### EXP-02-P-014: Rejected voice wording
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: rejected voice wording
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: rejected
- behavior: desired
- confidence: high
- evidence: file named below
- reason: made Leo sound forced and up-pitched (user message `67b5da37`)

(Rejected): "light bright tenor, comedic storyteller, pitch jumping up high". It made Leo sound forced and up-pitched.

### EXP-02-P-020: Review rubric
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: review rubric
- stage: infrastructure
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user messages `949b7f3b` and `0721c560`

(User-approved): `originals/scripts_and_rules/WOULD_JUSTIN_WANT_IT.md`. Story check, also user-approved: `STORY_RULES.md`, `V2_BRIEF.md`.

### EXP-02-P-030: Script: scripts/EP1_Booth_Four.md
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: written or supplied by the user

In `originals/scripts_and_rules/`: `scripts/EP1_Booth_Four.md`

Status: Published

### EXP-02-P-031: Script: scripts/EP2_Dishes.md
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: superseded
- behavior: desired
- confidence: high
- evidence: written or supplied by the user
- superseded_by: EXP-02-P-032 for Episode 2, EXP-02-P-033 for Episodes 3 and 4

In `originals/scripts_and_rules/`: `scripts/EP2_Dishes.md`

Status: Superseded

### EXP-02-P-032: Script: V2_BRIEF.md section 5, "The Ten-Minute Timer"
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: written or supplied by the user

In `originals/scripts_and_rules/`: `V2_BRIEF.md` section 5, "The Ten-Minute Timer"

Status: Published

### EXP-02-P-033: Script: EP3_EP4_USER_SCRIPTS_2026-12-22.md (use "Fix 1" for Ep 3, "Fix 2" for 
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: written or supplied by the user

In `originals/scripts_and_rules/`: `EP3_EP4_USER_SCRIPTS_2026-12-22.md` (use "Fix 1" for Ep 3, "Fix 2" for Ep 4)

Status: Current

### EXP-02-P-034: Script: EP3_EP4_USER_SCRIPTS_first_version.md, scripts/EP3_, EP3_V2_DRAFT.md, 
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: superseded
- behavior: desired
- confidence: high
- evidence: written or supplied by the user
- superseded_by: EXP-02-P-032 for Episode 2, EXP-02-P-033 for Episodes 3 and 4

In `originals/scripts_and_rules/`: `EP3_EP4_USER_SCRIPTS_first_version.md`, `scripts/EP3_*`, `EP3_V2_DRAFT.md`, `EP4_V2_DRAFT.md`, `scripts/EP4_*`

Status: Superseded or background

### EXP-02-P-035: Script: EP5_USER_SCRIPT_DRAFT_2026-12-22.md
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: written or supplied by the user

In `originals/scripts_and_rules/`: `EP5_USER_SCRIPT_DRAFT_2026-12-22.md`

Status: Words fixed, not started

### EXP-02-P-036: Script: scripts/The_Last_Dryer.txt, The_Punch_Card.txt, Last_Stop_Lost_Time.tx
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: written or supplied by the user

In `originals/scripts_and_rules/`: `scripts/The_Last_Dryer.txt`, `The_Punch_Card.txt`, `Last_Stop_Lost_Time.txt`

Status: Pilot scripts from the user's research file, not produced

### EXP-02-P-037: Script: user_messages/.md
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: written or supplied by the user

In `originals/scripts_and_rules/`: `user_messages/*.md`

Status: User's pasted briefs, word for word

### EXP-02-P-040: Settings file to finished film
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: files in this package; Implemented and verified

In `originals/`: `studio_pipeline/` (scripts, lib, templates, `pronunciations.json`). Settings file to finished film

Status: Implemented and verified

### EXP-02-P-041: Working examples; ep02 = best template for a new episode
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: files in this package; 02, 03 verified; 04 in progress

In `originals/`: `studio_pipeline/config/ep02.json`, `ep03.json`, `ep04.json`. Working examples; ep02 = best template for a new episode

Status: 02, 03 verified; 04 in progress

### EXP-02-P-042: Rendering on two computers, queues
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: files in this package; Implemented and verified

In `originals/`: `render_tools/` (`farm.py`, `layers.py`, `portable.py`, `worker.py`, `final3.py`, `gpu.sh`, `cpu.sh`, `still_mac.sh`, `to_d.py`). Rendering on two computers, queues

Status: Implemented and verified

### EXP-02-P-043: Local voices
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: files in this package; Implemented and verified

In `originals/`: `voice_tools/voicestudio/`. Local voices Twelve scripts identical to EXP-01 are not copied again.

Status: Implemented and verified

### EXP-02-P-044: Listening check with Earshot (MIT, commit 613c867)
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: files in this package; Implemented, limits in EXP-02-K-057

In `originals/`: `voice_tools/listen.py`. Listening check with Earshot (MIT, commit 613c867)

Status: Implemented, limits in EXP-02-K-057

### EXP-02-P-045: Shouting method and Ep 3 mix
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: files in this package; Implemented; paths fixed to Ep 3

In `originals/`: `voice_tools/mad_voice_ep3/`. Shouting method and Ep 3 mix

Status: Implemented; paths fixed to Ep 3

### EXP-02-P-046: Beauty look, Blender kits for figures, set, cameras, props, acting, finishing
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: files in this package; Implemented; copies from Ep 1 backup plus current look files

In `originals/`: `look/`. Beauty look, Blender kits for figures, set, cameras, props, acting, finishing

Status: Implemented; copies from Ep 1 backup plus current look files

### EXP-02-P-047: Cover pictures
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: files in this package; Implemented

In `originals/`: `covers/`. Cover pictures

Status: Implemented

### EXP-02-P-048: Shot plans, review logs, helper briefs and notes
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: files in this package; Reference

In `originals/`: `plans/`. Shot plans, review logs, helper briefs and notes

Status: Reference

### EXP-02-P-049: Packaged skill from before this conversation
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: superseded
- behavior: desired
- confidence: high
- evidence: files in this package; Historical: 12 fps, Kokoro voices and old look are Superseded; separate candidate, do not overwrite newer versions
- superseded_by: EXP-02-P-040 for the pipeline; the character files stay as reference

Packaged skill from before this conversation (SKILL.md, character files, engine). Not copied: identical files are in `2manjustin/brick-sitcom-rebuild` at commit 0587ccb under `swarm/D/skill/`, and EXP-04 describes it. Historical: 12 fps, Kokoro voices and old look are Superseded; separate candidate, do not overwrite newer versions

Status: Historical: 12 fps, Kokoro voices and old look are Superseded; separate candidate, do not overwrite newer versions

### EXP-02-P-050: Titles, captions, hashtags, subtitles, profile text
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: exact files
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: files in this package; Ep 1, 2 used; Ep 3 ready

In `originals/`: `publishing/`. Titles, captions, hashtags, subtitles, profile text

Status: Ep 1, 2 used; Ep 3 ready
