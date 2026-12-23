# Knowledge

Message references such as `53195799` are the first 8 characters of the user's message id in the local transcript; `RL` = `originals/plans/REVIEW_LOG.md` (local time, UTC-5). "Voice chat" = said in the conversation of EXP-01 and seen or relayed here.

### EXP-02-K-001: Samples before full renders
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: samples before full renders
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U 02-22T03:40 `574dea3a` ("show me the nine stills when they're ready"), U T04:28 `53195799` (stills approved), U 2026-12-23T02:52 `5c8c09c0` ("Give me clips of the audio too so I can approve it").

Show stills and a short moving or sound sample, get approval, then render the whole thing.

### EXP-02-K-002: Quality never drops to save time
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: quality never drops to save time
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U 2026-12-22T02:58 `c61c7cca`, T04:36 `ebb9d511` ("No keep the same qaultiy PLEASE"), T02:26 `7eb81596`.

Speed-ups are welcome only without visible loss; finals stay at 1080x1920, 48 samples.

### EXP-02-K-003: Self-approval at 8 of 10
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: self-approval at 8 of 10
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U T04:43 `949b7f3b`, "Yes thats is all good the benchmark redo anythgn below 8", T04:45 `0721c560`. Exact list: `originals/scripts_and_rules/WOULD_JUSTIN_WANT_IT.md`.

Claude may approve finished work itself against written criteria; anything under 8 is redone; audio too. A reviewer who did not build the shot gives the score.

### EXP-02-K-004: The user's ear decides voices
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: the user's ear decides voices
- stage: cross_stage
- scope: global
- authority: user_approved, implemented_unverified
- behavior: desired
- confidence: high
- evidence: voices with good speech-recognition scores rejected at T04:30 `7e940a62` and T17:03 `2a77e46c`.
- limitations: recorded standing: User-approved (choice by ear), lesson implemented

Measured clarity did not predict what the user liked. No model here can truly hear; reports must say "measured" or "heard".

### EXP-02-K-005: Free tools only
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: free tools only
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: "specifically usde anyone tghat is free to please" (2026-12-22, T17:03 to T17:08); handoff rules. See conflict EXP-02-C-001.

No paid services, no Higgsfield credits, no ElevenLabs.

### EXP-02-K-006: Things never done without asking
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: things never done without asking
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: `WOULD_JUSTIN_WANT_IT.md`, confirmed T04:43 to T04:45.

Posting, spending, changing script lines, deleting the user's files, downloading software, lowering quality.

### EXP-02-K-007: Drive rule
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: drive rule
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U T19:48 `e4ebc732` ("DO NOT use the C drive"), and "Use the D drive even if it is slower".

New work, temp files and caches go to D:, never C:, even if slower.

### EXP-02-K-008: Computer load
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: computer load
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U T04:13 `7bfed670`, T04:41 `f3db0d4b`.

Full power is welcome, but the computers must not crash.

### EXP-02-K-009: Reusable studio is the goal
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: reusable studio is the goal
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U T02:25 `39b4f2bc`.

Build picture and processing tools for any video; the user writes the scripts; the old Higgsfield video is only a quality and style reference.

### EXP-02-K-010: Script words are fixed
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: script words are fixed
- stage: script
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: `STORY_RULES.md`; U 2026-12-23T04:38 `5b0c7846` ("No keep it the way it is cuz leo is 18").

No line, beat or ending changes without asking.

### EXP-02-K-011: Private things stay local
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: private things stay local
- stage: cross_stage
- scope: global
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: RL 23:15 "Local only".

Voice recordings, e-mail, computer addresses and passwords do not go online or to outside services.

### EXP-02-K-012: "Audio" can mean voice, not music
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: "audio" can mean voice, not music
- stage: music_sound
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U 2026-12-23T02:49 `099399fd`, corrected T03:07 `5d1fa3ed`.

"More engaging and more upbeat" meant Leo's voice. Ask or check which one is meant.

### EXP-02-K-020: Length and opening
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: length and opening
- stage: script
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U T22:45 `a942ddc9`, full text in `originals/scripts_and_rules/user_messages/USER_V2_BRIEF_verbatim.md`.

35 to 45 s, hard limit 45 s; conflict on frame 1; new angle every 1.5 to 2.5 s in the first 10 s; readable with sound off within 3 s.

### EXP-02-K-021: Open loop
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: open loop
- stage: script
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U 2026-12-23T00:01 `b8dfedd0`.

One unanswered question in the first 3 s, no answer or hint before the final third, a second question near 0:20, close the first cleanly, mirror the opening, leave a small question for next time.

### EXP-02-K-022: Returning prop
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: returning prop
- stage: script
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: V2 brief sections 3.4 to 3.7; EP5 draft "Don't do a literal recap opening".

The object planted in the first seconds delivers the ending. The lead makes an active decision; every repeat adds a cost; no literal recap of earlier episodes.

### EXP-02-K-023: Three story engines
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: three story engines
- stage: script
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: V2 brief.

Mirrored fairness, care with a proof object, visible-threat chaos.

### EXP-02-K-024: Measured results of Episode 1
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: measured results of episode 1
- stage: publishing
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: U T22:34 `838fd983`. No later numbers and none for Episode 2 are known here.

70 s film; after about 1.5 hours on YouTube Shorts: 462 views, 144 engaged, 5 likes, 27.96% stayed to watch, 29.38% average viewed (about 20 s). Early numbers, small sample.

### EXP-02-K-025: What the research can and cannot show
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: what the research can and cannot show
- stage: research
- scope: reusable_creative
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: `STORY_RULES.md`. Files stay local: EXP-02-A-014.

27 stories reviewed, no retention data. It suggests tests and proves nothing about virality; never promise views.

### EXP-02-K-026: Hook test method
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: hook test method
- stage: publishing
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: V2 brief section 6.
- limitations: recorded standing: User-approved, not yet carried out

Change only the first 3 s, keep the rest identical; log 24 h, 7 d and 30 d separately.

### EXP-02-K-030: One continuous look
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: one continuous look
- stage: animation
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: memory note "one-continuous-look"; `HANDOFF_new_chat.md`.

The whole film comes from our own Blender renderer; no mix of generated and rendered clips.

### EXP-02-K-031: Likeness first
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: likeness first
- stage: character_design
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: `HANDOFF_new_chat.md` "The user's rules".

Hair, hands and faces are judged first against the user's own reference sheets and clips. Signs read YALE.

### EXP-02-K-032: Quality floor
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: quality floor
- stage: animation
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U T02:26 `7eb81596`, T20:15 `390e5de9`.

The picture in `quality_benchmark/` is the minimum. From Episode 2 on, push further: "make evreythign loks a beauitful as lossible".

### EXP-02-K-033: Smooth motion at 24 fps
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: smooth motion at 24 fps
- stage: animation
- scope: global
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: memory note; the older skill still says 12 fps (EXP-02-C-007).

12 fps stop-motion was found choppy.

### EXP-02-K-034: Fault yardstick
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: fault yardstick
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: RL 20:22 (22 Dec).

A shot is stopped only for a fault visible at normal size without zoom, hands through cuffs in held poses, or jumping arms.

### EXP-02-K-035: Riskiest frames first
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: riskiest frames first
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: RL 23:00.

Render and check bent-arm frames at full size before the film. Small previews hid hand-through-cuff faults in at least eight shots.

### EXP-02-K-036: Elbow flips
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: elbow flips
- stage: animation
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: RL (Ep 2 s3 f44-46; Ep 3 s5b f63/64).

Arms flipping over within 2 or 3 frames came back in several shots; spreading the turn over 8 to 10 frames fixed them.

### EXP-02-K-037: Light and faces
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: light and faces
- stage: environment_design
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: U T02:58 `c61c7cca` and the cause found afterwards.

Extra lamps on top of the approved light burnt faces out and caused the user's quality complaint; use the approved light only.

### EXP-02-K-038: Blank space for app buttons
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: blank space for app buttons
- stage: captions
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md
- limitations: recorded standing: Implemented, estimates unverified on each app

Keep faces, signs, HUD and captions out of the regions in `originals/studio_pipeline/templates/safe_zones.json` (cautious estimates).

### EXP-02-K-039: Substance scene limits
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: substance scene limits
- stage: animation
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U 2026-12-23T00:38 `57c4f17a`, T01:39 `e097e881`.

Episode 3 alley: only a huge blocky puff of white smoke, squint, cough; nothing in hands or mouth. The user said actual smoking "doesnt matter to me" and then approved the smoke-puff version.

### EXP-02-K-040: Baby scene
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: baby scene
- stage: cross_stage
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_unverified
- behavior: desired
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md
- limitations: recorded standing: screaming User-approved (U T10:44 `b2e4badb`), rest Implemented

A hard plastic toy: no bending, damage or pain; it screams all the way to the sun. Flashing police light under 3 changes a second.

### EXP-02-K-050: Locked voices
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: locked voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: voice chat 2026-12-22; `originals/voice_tools/locked_voices/`.

Leo = `leo_new_voice_04`, Mom = `mom_strong_4`, Grandpa = `grandpa_strong_2`.

### EXP-02-K-051: Natural speed only
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: natural speed only
- stage: voice
- scope: reusable_creative
- authority: rejected
- behavior: observed
- confidence: high
- evidence: T17:03 `2a77e46c`.
- reason: visible picture faults or wrong light on faces in the test

Whole sentences, no speeding up, stretching, pitch shifting or cutting of pauses. If a line does not fit, move the cuts.

### EXP-02-K-052: Mandarin in the voice, English in the captions
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: mandarin in the voice, english in the captions
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: U T19:59 `69b546df`; voice chat ("keep the captions as english").

Mandarin in the voice, English in the captions.

### EXP-02-K-053: Shouting style
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: shouting style
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: U 2026-12-23T04:10 `67b5da37`, T04:58 `08f002c4`.

Really mad, chest voice at the character's own pitch, "tlaking in all caps"; never raised pitch or a cartoon voice. Used about every second line on one key phrase, not constantly. Level = "PURE FUCKING SHAKESPEARE".

### EXP-02-K-054: Loudness trap
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: loudness trap
- stage: voice
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `mad_mix/lock.py` approach in `build_audio.py` (`file_gain`).

Dynamic loudness normalising after mixing flattened the shouts. Use one fixed gain per line; never `loudnorm` after the hits are placed.

### EXP-02-K-055: Mix targets
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: mix targets
- stage: music_sound
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

About −14 LUFS, peak −1 dB or lower, voices always understandable, one accent at a time, silence of about 0.2 s before punchlines, swear word fully covered by a 1 kHz tone.

### EXP-02-K-056: Music
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: music
- stage: music_sound
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

Version A approved; B rejected ("sounds like whitenoise"); hip-hop background rejected. All effects are our own synthesis. The Ep 3/4 effects are approved ("the sample sounds sound great!", U 2026-12-23T00:57 `c974d373`).

### EXP-02-K-057: Listening tool limits
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: listening tool limits
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: RL 00:14.

Earshot separates mad from calm on whole lines (user 9.0/9.9/5.3, calm −3.7/3.3/−3.4) but rated the takes the user rejected as forced highest. Use it for loudness and energy, never as a judge. Phrases are too short for it.

### EXP-02-K-058: Captions
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: captions
- stage: captions
- scope: shared_infrastructure
- authority: user_approved, implemented_unverified
- behavior: desired
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

English, white Leo, yellow Mom, red shouting; none under 0.7 s; punchline never before it is spoken; no quotation split. Exact style: `templates/captions.json`.

### EXP-02-K-060: Render engine
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: render engine
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: `HANDOFF_new_chat.md`.

Blender 5.3.1 Cycles on an RTX 3070 (8 GB) and a MacBook M4 Pro. Same frames differ by 0.15 of 255. Early test: 1.6 s per frame on PC, 2.5 s on Mac; final beauty look roughly 7 to 14 s on PC.

### EXP-02-K-061: Fast without loss
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: fast without loss
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: handoff speed table, `originals/render_tools/layers.py`.

GPU denoising (10.0 to 3.0 s per frame at equal samples); for locked cameras, render the background once and only the moving layer per frame.

### EXP-02-K-062: Speed-ups that failed
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: speed-ups that failed
- stage: infrastructure
- scope: reusable_creative
- authority: rejected
- behavior: observed
- confidence: high
- evidence: test renders compared with the reference, 2026-12-21
- reason: visible picture faults or wrong light on faces in the test

Light tree off (changed faces by 16 to 19 of 255), fewer bounces, fast prefilter, balanced denoise, OptiX at 8 samples (speckles), 720p (soft).

### EXP-02-K-063: Mac rendering traps
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: mac rendering traps
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

Image sequences are not packed by Blender and turn magenta on the other computer: use `portable.py`. Battery power and weak Wi-Fi caused dropouts. Split work by whole shots or small batches that can be repeated.

### EXP-02-K-064: Queues
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: queues
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

One GPU job at a time with a small-test lane; at most 4 CPU jobs; 7 minute cap; stop under 12 GB free disk; one voice job at a time.

### EXP-02-K-065: Frozen builds
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: frozen builds
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: Ep 2 s7b.

Every build gets a new folder and a code; passed folders are never overwritten (one passed build was lost that way).

### EXP-02-K-066: Voice model setup
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: voice model setup
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

Qwen3-TTS 1.7B (VoiceDesign to create, Base to clone from the locked clip), local. VoxCPM2 on the Mac needs torch 2.8. Chatterbox needs setuptools below 81.

### EXP-02-K-067: One settings file per episode
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: one settings file per episode
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

`config/epXX.json` drives sound, HUD, captions, silences and pictures.

### EXP-02-K-068: Delivery sizes
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: delivery sizes
- stage: publishing
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

Phone copies stay under 30 MB; the full file is kept beside them.

### EXP-02-K-069: Helper lessons
- source: conversation "Video rendering model selection" (Claude Code on the user's PC), 2026-12-22 to 2026-12-23
- topic: helper lessons
- stage: quality_review
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: built and used in Episodes 2 and 3; measurements in originals/plans/REVIEW_LOG.md

Self-given scores run too high; reviewers also missed faults, so compare side by side and check file times. Several helpers on the same card slow each other; whole-disk moves during renders slow everything.
