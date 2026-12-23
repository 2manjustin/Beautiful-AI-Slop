# Decisions

Message references such as `53195799` are the first 8 characters of the user's message id in the local transcript; `RL` = `originals/plans/REVIEW_LOG.md` (local time, UTC-5). "Voice chat" = said in the conversation of EXP-01 and seen or relayed here.

### EXP-02-D-001: Remake or reusable studio
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: remake or reusable studio
- stage: cross_stage
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "Wait we arent necessarly using the same script … jsut work on imaging and processign that can be used in any video" (`39b4f2bc`)

**History:** Start: rebuild the 306 s Higgsfield video in Blender → user: "Wait we arent necessarly using the same script … jsut work on imaging and processign that can be used in any video" (`39b4f2bc`)

**Tested:** Kits built and used for Ep 1 to 4

**Result and reason:** Remake Superseded

**Still current:** Yes, reusable studio

### EXP-02-D-002: Figure design
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: figure design
- stage: character_design
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: user: "the best overall"

**History:** A, B, C shown → user: B "the best overall", C dumplings better → D and E made → E as base with D's jacket blue and hair white → merged N, N2

**Tested:** Independent scores, stills

**Result and reason:** B/D/E merged; A and C as designs dropped

**Still current:** Yes

### EXP-02-D-003: Format
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: format
- stage: publishing
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "Vertical" (`10088260`)

**History:** Landscape original → "Vertical" (`10088260`)

**Tested:** All episodes

**Result and reason:** User-approved

**Still current:** Yes, 1080x1920, 24 fps

### EXP-02-D-004: Second computer
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: second computer
- stage: infrastructure
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: user: "Swarm"; "push the macbook even harder"

**History:** User asked to use the MacBook → SSH link, frame comparison, shared farm

**Tested:** 0.15/255 difference

**Result and reason:** Implemented and verified. "Swarm" and "push the macbook even harder" requested often

**Still current:** Yes

### EXP-02-D-005: Light tree off for speed
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: light tree off for speed
- stage: infrastructure
- scope: shared_infrastructure
- authority: rejected
- behavior: observed
- confidence: medium
- evidence: stated in the project notes and built; tested: Yes, faces changed
- reason: Rejected on test

**History:** Proposed by Claude

**Tested:** Yes, faces changed

**Result and reason:** Rejected on test

**Still current:** No

### EXP-02-D-006: Ep 1 look
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 1 look
- stage: environment_design
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "I approve alla of these these are amazing!" (`53195799`)

**History:** 12 stills → "I approve alla of these these are amazing!" (`53195799`)

**Tested:** Reviewed 8+

**Result and reason:** User-approved

**Still current:** Quality base

### EXP-02-D-007: Ep 1 voices, Windows and Kokoro
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 1 voices, windows and kokoro
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: rejected
- behavior: observed
- confidence: high
- evidence: user: "they sound like robots" (`7e940a62`)
- reason: Rejected: robotic

**History:** Offered → "they sound like robots" (`7e940a62`)

**Tested:** Yes

**Result and reason:** Rejected: robotic

**Still current:** Never offer again

### EXP-02-D-008: User's own pitched voice
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: user's own pitched voice
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: superseded
- behavior: observed
- confidence: high
- evidence: user: "the audio is a bit bad" (`53f896de`); "They both sound like shit" (`2a77e46c`)
- superseded_by: EXP-02-D-009

**History:** User recorded lines as delivery guide → pitch-shaped and Chatterbox conversions

**Tested:** Yes

**Result and reason:** "the audio is a bit bad" (`53f896de`); then "They both sound like shit" (`2a77e46c`)

**Still current:** Superseded; recordings stay acting guides

### EXP-02-D-009: Free cloning voices
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: free cloning voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: stated in the project notes and built; tested: Listening samples

**History:** User offered free-elevenlabs zip, then asked to research free models with the voice-app chat → Qwen3-TTS, VoxCPM2

**Tested:** Listening samples

**Result and reason:** Leo 01 first, then Leo 04; Mom strong_4; Grandpa strong_2

**Still current:** Yes, locked

### EXP-02-D-010: Ep 2 script
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 2 script
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: user: "Dishes"; "The Ten-Minute Timer"

**History:** "Dishes" (60 to 67 s) built and rendered → V2 brief brings "The Ten-Minute Timer" (45 s)

**Tested:** Both built

**Result and reason:** Old Ep 2 Superseded, kept as backup, never send unasked

**Still current:** Timer version published

### EXP-02-D-011: Length
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: length
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: stated in the project notes and built; tested: Ep 2 = 42.96 s, Ep 3 = 40.96 s

**History:** 60 to 70 s → 35 to 45 s after the Ep 1 numbers

**Tested:** Ep 2 = 42.96 s, Ep 3 = 40.96 s

**Result and reason:** User-approved

**Still current:** Yes

### EXP-02-D-012: Beauty look
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: beauty look
- stage: environment_design
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: user: "GIVE me everythign you got"; "beauty"

**History:** User: "GIVE me everythign you got" → before/after samples, first tries with plastic hair and haze bands dropped

**Tested:** Yes

**Result and reason:** Look "beauty", then beauty_v3

**Still current:** Yes; Ep 4 look approved ("episode 4 shots look amazing")

### EXP-02-D-013: Pipeline
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: pipeline
- stage: infrastructure
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: user: "3 to 5x faster"

**History:** User directive: single settings file, line cache, SFX bank, preview/final, automatic check

**Tested:** Ep 2 and Ep 3 built with it

**Result and reason:** Implemented and verified. "3 to 5x faster" was a target and has not been measured

**Still current:** Yes

### EXP-02-D-014: ElevenLabs in pasted briefs
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: elevenlabs in pasted briefs
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: stated in the project notes and built; tested: n/a

**History:** Pasted text says ElevenLabs settings; the user had asked for free tools only

**Tested:** n/a

**Result and reason:** Free local voices kept (Claude's reading of the user's rule)

**Still current:** Yes, see EXP-02-C-001

### EXP-02-D-015: Ep 3 script
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 3 script
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "Episode 3 let's do geeked" (`395c137d`)

**History:** First version (tea) → rewritten 43 s → user's Fix 1 hides the rangoon until 0:27; "Episode 3 let's do geeked" (`395c137d`)

**Tested:** Built

**Result and reason:** Tea version and early reveal Superseded

**Still current:** Yes

### EXP-02-D-016: Ep 3 cut timing
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 3 cut timing
- stage: editing
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: stated in the project notes and built; tested: 40.96 s film

**History:** Script: 40.0 s; two lines did not fit at natural speed → Claude moved cuts, same order and words

**Tested:** 40.96 s film

**Result and reason:** Implemented; told in the plan, no separate user approval

**Still current:** Yes

### EXP-02-D-017: Ep 3 alley
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 3 alley
- stage: animation
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "yes animate the alley scene like this" (`e097e881`)

**History:** Tea swap → smoke puff stills → "yes animate the alley scene like this" (`e097e881`)

**Tested:** Yes

**Result and reason:** User-approved

**Still current:** Yes

### EXP-02-D-018: Ep 3 last word of line 1
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 3 last word of line 1
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "future"; "life"

**History:** "future" → user recorded "life" → "just do life its fine" (`09d33e1d`)

**Tested:** Yes

**Result and reason:** User-approved

**Still current:** Yes: "ruined my entire life"

### EXP-02-D-019: More engaging sound
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: more engaging sound
- stage: music_sound
- scope: project_specific:corner-booth-to-yale
- authority: rejected
- behavior: observed
- confidence: high
- evidence: user: "I dont lioke the hiphop I mean the actrual voice" (`5d1fa3ed`)
- reason: Rejected; misunderstanding

**History:** Claude made hip-hop, arcade and funk mixes → "I dont lioke the hiphop I mean the actrual voice" (`5d1fa3ed`)

**Tested:** Samples

**Result and reason:** Rejected; misunderstanding

**Still current:** Voice, not music

### EXP-02-D-020: Shouting voice
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: shouting voice
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "FORCED AND WHY IS HIS VOICE UP PITCJHED" (`67b5da37`); "PURE FUCKING"

**History:** S1 to S4 made with high-pitched prompts → "FORCED AND WHY IS HIS VOICE UP PITCJHED" (`67b5da37`) → user recorded angry lines → conversion as acting guide + Leo's voice

**Tested:** Listening + user

**Result and reason:** "PURE FUCKING" take liked, every other time (`08f002c4`)

**Still current:** Yes

### EXP-02-D-021: Ep 3 sound v4
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 3 sound v4
- stage: music_sound
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user: "Episode 3 sounds good enough but lets refine it more further in future episodes" (`8231bba3`)

**History:** Two samples and full mix → "Episode 3 sounds good enough but lets refine it more further in future episodes" (`8231bba3`)

**Tested:** Film sound matches v4, r=.99999

**Result and reason:** User-approved for Ep 3

**Still current:** Ep 4+ must improve

### EXP-02-D-022: Ep 3 cover
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 3 cover
- stage: publishing
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user: "I say the cover is A" (`bedb6237`)

**History:** A, B, C → "I say the cover is A" (`bedb6237`)

**Tested:** n/a

**Result and reason:** User-approved

**Still current:** Yes

### EXP-02-D-023: Ep 4 opening line
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 4 opening line
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_unverified
- behavior: desired
- confidence: medium
- evidence: user: "air-raid siren"; "This screaming baby is the reason I just caught a felony while studying for Yale."

**History:** "air-raid siren" line → Fix 2: "This screaming baby is the reason I just caught a felony while studying for Yale."

**Tested:** Being built

**Result and reason:** User-approved script

**Still current:** Yes

### EXP-02-D-024: Ep 4 length
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 4 length
- stage: editing
- scope: project_specific:corner-booth-to-yale
- authority: proposed
- behavior: observed
- confidence: medium
- evidence: stated in the project notes and built; tested: Estimates only

**History:** Script 43 s; Claude proposes 45.0 s because line 1 does not fit

**Tested:** Estimates only

**Result and reason:** Decided by Claude within the 45 s limit, no user answer

**Still current:** Yes, unconfirmed

### EXP-02-D-025: Ep 5 jail lines
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: ep 5 jail lines
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user: "No keep it the way it is cuz leo is 18" (`5b0c7846`)

**History:** Claude raised a concern about the flirting bit and offered a change → "No keep it the way it is cuz leo is 18" (`5b0c7846`)

**Tested:** Not built

**Result and reason:** Words stay exactly; Claude leaves out only lip biting/flirty acting

**Still current:** Yes

### EXP-02-D-026: Listening tool
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: listening tool
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: stated in the project notes and built; tested: Yes

**History:** User pasted a tool list → Earshot chosen, code read first, runs locally

**Tested:** Yes

**Result and reason:** Implemented; helper only

**Still current:** Yes

### EXP-02-D-027: Episode 1 and 2
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: episode 1 and 2
- stage: cross_stage
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: user: "EPisode 1 and 2 are comletly done"

**History:** "EPisode 1 and 2 are comletly done"

**Tested:** Published

**Result and reason:** User-approved, closed

**Still current:** Do not reopen

### EXP-02-D-028: Pause
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: pause
- stage: cross_stage
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: user: "pause the task"; "dont stop them jsut pause"

**History:** "pause the task", "dont stop them jsut pause" (2026-12-23, about T05:40)

**Tested:** n/a

**Result and reason:** All production waits for the user's "continue"

**Still current:** Yes

### EXP-02-D-029: Project location
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: project location
- stage: infrastructure
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: medium
- evidence: stated in the project notes and built; tested: Verified copy

**History:** Moved to D:, old C path is a link

**Tested:** Verified copy

**Result and reason:** User-approved

**Still current:** Yes; the C link must stay while scripts use it

### EXP-02-D-030: Collected list of rejected things
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: rejected options
- stage: cross_stage
- scope: project_specific:corner-booth-to-yale
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: user messages `7e940a62`, `2a77e46c`, `5d1fa3ed`, `67b5da37`, `c44a82aa`; test renders
- reason: see the single decisions; user dislike for voices, music and shouting, failed tests for the render options

Windows and Kokoro voices; pitch-shifted or sped-up voices; Chatterbox speech as final voice; Leo voice 01; music B; hip-hop background; forced high-pitched shouting (S1 to S4); light tree off; 12 fps; visible rangoon before 0:27 in Ep 3; extra lamps on the approved light; plastic-looking hair and haze bands; "0.4%" sticker where it gives the ending away.
