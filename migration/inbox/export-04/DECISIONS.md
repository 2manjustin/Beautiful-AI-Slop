# Decisions

Silence is never recorded as approval.

### EXP-04-D-001: Character creation by DNA and staged reference sheets
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: messages and record lines U01, U02, U04, U13 (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: generation stages never run; the user did not comment on individual sheets

- **Proposed:** replace one-line descriptions with DNA files and an 8-stage forge.
- **User:** asked for better characters (U01), "Yes, start with Leo" (U02), "Do all 7" (U04).
- **Implemented:** 8 DNA files, forge, five sheets each. Tested on a copy with stand-in images.
- **Approval:** the user told us to go on; they did not comment on individual sheets. In U13 they told us to use them.

### EXP-04-D-002: Use existing assets, spend no credits
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: generation
- stage: generation
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: messages and record lines U03 (U = message in originals/user-source/user_messages_verbatim.md)

- **Proposed:** generate Leo's sheets on Higgsfield. **User rejected** it (U03): credits were used up. **Replaced by** crops from the lineup sheets and seven videos.

### EXP-04-D-003: Leo's voice sample
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: voice
- stage: voice
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: messages and record lines U06 (U = message in originals/user-source/user_messages_verbatim.md)
- superseded_by: locked voices made in another chat
- limitations: status on 2026-12-23: superseded by a later voice in another chat

- **Proposed:** three joined pieces. **User rejected** the second half (U06). **Kept:** first part only.

### EXP-04-D-004: Original episode "Grind Mode" (ep07)
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: script
- stage: script
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified, rejected
- behavior: observed
- confidence: high
- evidence: messages and record lines U07, U08, U09 (U = message in originals/user-source/user_messages_verbatim.md)
- reason: the user rejected the pictures: boxy, choppy, sign read IVY HALL. The script itself was not judged
- limitations: status on 2026-12-23: historical

- **User asked for** Leo grinding homework with the Latent app, pretending to study ("larp"), working and talking about his struggles (U07), then "rendere it" (U08).
- **Implemented:** 14 shots, 51 s, Kokoro voices. **User rejected the pictures** (U09): boxy, choppy, wrong sign.

### EXP-04-D-005: YALE instead of IVY HALL
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: environment design
- stage: environment_design
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: messages and record lines U09 (U = message in originals/user-source/user_messages_verbatim.md)

- The skill used an invented school name to avoid a real brand. The user wants YALE as in their video (U09). Real-logo questions were not discussed further.

### EXP-04-D-006: First look comparison: samples A, B and C
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: superseded
- behavior: observed
- confidence: high
- evidence: messages and record lines U11, U12 (U = message in originals/user-source/user_messages_verbatim.md)
- superseded_by: EXP-04-D-013
- limitations: status on 2026-12-23: no

- A = sculpted shapes, B = video lighting and motion, C = the user's artwork on the figures. **User:** "Build the combo" (U11), then B's hair with C's figures, refined toward Higgsfield (U12).
- **These letters are not the later designs A, B and C** (EXP-04-C-004).

### EXP-04-D-007: Keep Higgsfield clips, replace only weak parts
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: editing
- stage: editing
- scope: project_specific:brick-toy sitcom
- authority: superseded
- behavior: observed
- confidence: high
- evidence: messages and record lines U30 (U = message in originals/user-source/user_messages_verbatim.md)
- superseded_by: EXP-04-D-009
- limitations: status on 2026-12-23: no

- **User:** "Just build on top of the video we have right now and make suire there is no quality difference ... fill in the gaps of the low wquality with characters that you currently have but make them better" (U30).
- **Implemented:** 30 rebuilt segments planned beside 22 kept ones, original audio untouched; previews made for Episodes 4 and 5. **Replaced** by EXP-04-D-009.

### EXP-04-D-008: The 8 out of 10 rule with a double-check
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: quality review
- stage: quality_review
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: messages and record lines U13, U14 (U = message in originals/user-source/user_messages_verbatim.md)

- Requested in U13. Implemented as a rubric, a redo loop and separate reviewers. The user liked it: "I really, really like the stylistic and the scores that you're giving yourself" (U14). Those particular scores later proved too generous (EXP-04-K-004).

### EXP-04-D-009: One look for the whole video
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: cross stage
- stage: cross_stage
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: messages and record lines U19 (U = message in originals/user-source/user_messages_verbatim.md)

- Requested in U19. 16 former Higgsfield segments were staged in our style: best scores 8 to 8.5 for two Leo close-ups, 7 for four Episode 4 shots, 5 to 7 for Episode 1. Never fully rendered.

### EXP-04-D-010: The dark-wood lantern room
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: environment design
- stage: environment_design
- scope: project_specific:brick-toy sitcom
- authority: superseded
- behavior: observed
- confidence: high
- evidence: messages and record lines U14, U24, U32 (U = message in originals/user-source/user_messages_verbatim.md)
- superseded_by: EXP-04-D-013 and the tan-walled room in EXP-04-K-021
- limitations: status on 2026-12-23: no

- **User on 2026-12-21, 07:02 UTC:** "absolutely fantastic" about the Episode 4 stills (U14).
- **Later the same day** the user paused for a new look (U24) and wanted it as close as possible to the Higgsfield video (U32). The dark room was replaced by the tan-walled room (EXP-04-K-021). The latest preference is closeness to the original.

### EXP-04-D-011: Splitting the render with a second chat
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: superseded
- behavior: observed
- confidence: high
- evidence: messages and record lines U20, U21, U22, U31 (U = message in originals/user-source/user_messages_verbatim.md)
- superseded_by: one owner per render queue, EXP-04-K-047
- limitations: status on 2026-12-23: no

- **User asked** for a file to give half the work to another chat (U20), then said "Same PC" (U21). **Undone**, because one card gains nothing from two renderers. The second chat became an independent grader (U22, U31).

### EXP-04-D-012: Restart, then pause, Episode 2
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: generation
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: messages and record lines U23, U24 (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: no

- "Restart Episode 2" (U23), seven minutes later "pause for a newlook" (U24). Rendering in the old look stopped for good.

### EXP-04-D-013: Rebuild from scratch in three designs
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: messages and record lines U33 (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: historical

- **User:** "Just rebuold everythign ... make 3 didfernt sampels for 3 different designs that you think look the best and take the best part of  each chaaracter too" (U33).
- **Implemented:** designs A (sculpted), B (from references), C (hybrid by the other chat). Independent scores: A 7/7/7, B 6.5/6.5/7, C 6/6/6 for tea, dumplings, booth.
- **Claude recommended A as the base. The user chose otherwise** (EXP-04-D-014).

### EXP-04-D-014: B's people, C's dumplings, two more designs
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: messages and record lines U25 (U = message in originals/user-source/user_messages_verbatim.md)
- limitations: status on 2026-12-23: yes as a look preference

- "Design B has pretty much the best design for the people ... captures the faces the best ... C's dumplings do look better ... giving me like 2 more similar to these, but make it a lot better" (U25).
- **Implemented:** D (B's people in B's room) and E (B's faces on A's bodies, room and camera).
- Lesson: faces are what the user judges first; the highest total score did not win.

### EXP-04-D-015: D or E
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: unresolved, implemented_verified
- behavior: observed
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23
- limitations: status on 2026-12-23: see note

- Final independent scores, new hair in: D 6/6.5/6, E 6/6.5/7. Neither passes. Claude recommended E with D's blue jacket and hair white.
- **No answer from the user in this chat.** The later handoff records "the user moved on with E as the base, plus D's jacket blue and hair white".

### EXP-04-D-016: New hair: use some, not all
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: character design
- stage: character_design
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23
- limitations: status on 2026-12-23: superseded later

- Used: new black hair (Leo, Mom, Mei) and Grandpa's. **Rejected by review:** the newly sculpted Nai Nai curls (4.5 of 10); E's curls are used in both designs.

### EXP-04-D-017: Faster rendering
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: infrastructure
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: messages and record lines U29 (U = message in originals/user-source/user_messages_verbatim.md)

- **User asked** for faster renders (U29). GPU denoising adopted for D, E and M. 12 samples: Proposed, needs a flicker test. OptiX at 8 samples: Rejected.

### EXP-04-D-018: Speaker corrections
- source: conversation "Brick-toy sitcom pipeline (local Claude Code session 8b2be8ac)", 2026-12-21 to 2026-12-23
- topic: voice
- stage: voice
- scope: project_specific:brick-toy sitcom
- authority: implemented_verified, unresolved
- behavior: observed
- confidence: high
- evidence: comparison of the named files and records on 2026-12-23
- limitations: only the speaker of That's my boy! is unresolved; status on 2026-12-23: yes for the compilation

- The storyteller in segments 25 to 27 and the speaker in 49 is Nai Nai, not Grandpa. "That's my boy!" (segment 43) is given to Mom, **Unresolved**: the user was asked and did not answer. It only affects who appears to speak.
