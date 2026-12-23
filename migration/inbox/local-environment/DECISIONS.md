# Decisions: local environment

### LOC-D-001: Locked voices
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: voices
- stage: voice
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "Leos best voice is this" in originals/main/memory-notes/approved-voices.md
- related_decisions: EXP-01-D-006, EXP-01-D-008

Leo = `leo_new_voice_04`, Mom = `mom_strong_4`, Grandpa = `grandpa_strong_2`. New lines come from the locked clips in whole sentences without speeding up. Free, local models only.

### LOC-D-002: Mandarin allowed, English captions
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: captions
- stage: captions
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "keep the captions as english so viewers can understand" in originals/main/memory-notes/approved-voices.md
- related_decisions: EXP-01-D-009

Mom and Grandpa may speak some Mandarin. Captions stay in English.

### LOC-D-003: Do not work on the C: drive
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: storage
- stage: infrastructure
- scope: shared_infrastructure
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "DO NOT use the C drive" in originals/main/memory-notes/no-c-drive.md

Renders, tests, caches and temp files go to `D:/AI slop for claude`, even if slower.

### LOC-D-004: Approved quality is a minimum
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: quality
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "GIVE me everything you got" in originals/main/memory-notes/push-the-beauty.md

Do a beauty pass for each new episode and show side-by-side samples before final renders. Never fall below the saved benchmark picture.

### LOC-D-005: Build tools that work for any video
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: goal
- stage: cross_stage
- scope: global
- authority: implemented_unverified
- behavior: desired
- confidence: high
- evidence: originals/main/memory-notes/reusable-studio-goal.md
- limitations: The note paraphrases the user instead of quoting a full sentence.

The user writes scripts; the studio should serve any video. The old Higgsfield film is only the look and quality reference.

### LOC-D-006: Leo sounds truly mad, at his own pitch
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: voice acting
- stage: voice
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "Make it so he's screaming and actually mad, like he's talking in all caps" in originals/main/memory-notes/upbeat-sound.md
- related_decisions: EXP-02-D-019, EXP-02-D-020

Loud chest voice, never pitched up, on a key phrase every other time. "More upbeat" meant the voice, not hip-hop music.

### LOC-D-007: Episode 3 sound approved, aim higher next
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: sound
- stage: music_sound
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "sounds good enough but let's refine it more further in future episodes" in originals/main/memory-notes/upbeat-sound.md
- related_decisions: EXP-02-D-021

Mix v4 is locked for Episode 3. From Episode 4: one natural take into the scream, clearly louder than the talking.

### LOC-D-008: Episode 4 look approved
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: look
- stage: generation
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "episode 4 shots look amazing" in originals/main/memory-notes/episode-status.md
- related_decisions: EXP-02-S-004

Keep the look of the first five approved shots for the rest of Episode 4.

### LOC-D-009: Episode 3 uses the "geeked" alley version
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: script
- stage: script
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "Episode 3 let's do geeked" in originals/main/memory-notes/episode-status.md
- related_decisions: EXP-02-D-017

Do not reopen Grandpa's tea version. Do not change words in the user's scripts without asking.

### LOC-D-010: Claude pushes branches, the user merges
- source: project memory notes on the PC, 2026-12-21 to 2026-12-23
- topic: git
- stage: infrastructure
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "push eveyrthing yourself let me jsut merge" in originals/main/memory-notes/push-yourself-user-merges.md
- supersedes: LOC-D-011

Work goes to its own branch. Never push to `main`, merge, or force-push it. The free GitHub plan gives no enforced protection of `main`.

### LOC-D-011: Older rule: ask before every Git action
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: git
- stage: infrastructure
- scope: global
- authority: superseded
- behavior: desired
- confidence: high
- evidence: user's words "don't change anything in my Git unless I tell you so" in originals/older/leos-quest/memory-notes/git-approval-required.md
- superseded_by: LOC-D-010

Rule of 2026-12-20, replaced by the instruction of 2026-12-23.

### LOC-D-012: Older rule: long scenes for Main Quest
- source: conversation "Video tutorial with Higgsfield connector", 2026-12-20 to 2026-12-21
- topic: format
- stage: script
- scope: project_specific:main-quest
- authority: superseded
- behavior: desired
- confidence: high
- evidence: user's words "lets make it bigger clips pelase" in originals/older/quest-kit/memory-notes/video-series-workflow.md and the conversation record
- superseded_by: EXP-02-D-011

Scenes of 27 to 30 s, almost constant talking, recurring side characters, no frame-by-frame checks.

### LOC-D-013: Move away from Higgsfield
- source: conversation "Video tutorial with Higgsfield connector", 2026-12-20 to 2026-12-21
- topic: tools
- stage: generation
- scope: shared_infrastructure
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "Can you make videos like the higgfield without needign their AI" in the conversation record; summarised in originals/older/quest-kit/memory-notes/own-video-maker.md

Use the user's own PC; earlier clips are references only. Later the user also asked to run Higgsfield with credits they had; see LOC-C-003.

### LOC-D-014: Do not copy the look4 folder now
- source: project thread, 2026-12-23
- topic: backup
- stage: infrastructure
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user's words "Not now" in the decision card, relayed by the project coordinator

The user declined copying the 60.6 GB temp folder. This export only compares and lists it.
