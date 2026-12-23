# Decisions

"Current" means current on 2026-12-23. Terms as in KNOWLEDGE.md.

### EXP-01-D-001: Build locally instead of buying ElevenLabs
- source: conversation "AI voice creation app", 2026-12-22
- topic: local app instead of ElevenLabs
- stage: voice
- scope: shared_infrastructure
- authority: user_approved, implemented_unverified
- behavior: desired
- confidence: high
- evidence: user, L4 and L173: "Download and sample"
- limitations: only the voice engine exists; the app interface was never built and its design was not separately approved

Asked: an ElevenLabs-like app without a subscription (L4). Proposed: a browser app running on the PC with four tabs, samples first (L168). User: "Download and sample" (L173). Implemented: engine, samples, episode voices. **Not implemented: the app.** Standing: User-approved for the download and samples; app design Proposed. Current: yes.

### EXP-01-D-002: Qwen3-TTS as the main engine
- source: conversation "AI voice creation app", 2026-12-22
- topic: engine choice
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: voices from it were approved and released

Proposed over VoxCPM2 because of the 8 GB card, and over the engines in EXP-01-K-017. The user approved the download and later the voices. Tested: yes. Current: yes. Standing: Implemented and verified.

### EXP-01-D-003: Project lives on D:
- source: conversation "AI voice creation app", 2026-12-22
- topic: project location
- stage: infrastructure
- scope: shared_infrastructure
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L259; tested after the move, L762

Proposed: separate `D:\VoiceStudio`. User: move it to the D: version of the project (L259). Implemented as `<project>\VoiceStudio` and tested after the move. Standing: User-approved. Current: yes.

### EXP-01-D-004: Design ten new Leos instead of cloning the old clip
- source: conversation "AI voice creation app", 2026-12-22
- topic: new voices instead of cloning
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: the user chose one of the ten

Proposed by the episode chat (L343) after earlier rejections, adopted here. The user chose from the ten. Standing: Implemented and verified. Current: yes.

### EXP-01-D-005: Leo = voice 01
- source: conversation "AI voice creation app", 2026-12-22
- topic: first Leo pick
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, superseded
- behavior: not_applicable
- confidence: high
- evidence: user, L793: "leo new voice is also perfect dont chagne it at all"
- superseded_by: EXP-01-D-006

User: "perfect dont chagne it at all" (L793). One minute later replaced by EXP-01-D-006. Standing: Superseded. Kept in `<project>\VoiceStudio\voices\unused\leo_01`.

### EXP-01-D-006: Leo = voice 04
- source: conversation "AI voice creation app", 2026-12-22
- topic: final Leo pick
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L876: "Wait never mind Leos best voice is this please"
- supersedes: EXP-01-D-005

User: "Wait never mind Leos best voice is this please" (L876); later "Leos voice sounds good" (relayed, L1126). Tested: used in released episodes. Standing: User-approved. Current: yes; locked, so do not alter it without asking. Newer request handled in another chat: some Ep 3 and 4 lines should feel closer to screaming (see EXP-01-C-007).

### EXP-01-D-007: Mom = cloned_3, then with an accent
- source: conversation "AI voice creation app", 2026-12-22
- topic: Mom voice and accent
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L1065: "the accent should bne strongert please"; user, L1190: "both soudn good"

User: "its perfect jsut add a litle accent" (L793). Four light-accent versions made. User: "the accent should bne strongert please" (L1065). Light versions: Rejected as too weak. Stronger set made; user picked `mom_strong_4` (L1190). Standing: User-approved. Current: yes.

### EXP-01-D-008: Grandpa = strong_2
- source: conversation "AI voice creation app", 2026-12-22
- topic: Grandpa voice
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user, L1190: "both soudn good"

User asked for a little Chinese accent but named no base voice; `grandpa_cloned_1` was assumed and the user told. Light set rejected with EXP-01-D-007; user picked `grandpa_strong_2` (L1190). Standing: User-approved. Current: voice yes, but unused: he had no words in any script here, and the V2 brief makes him "100% SILENT".

### EXP-01-D-009: Real Mandarin allowed, captions English
- source: conversation "AI voice creation app", 2026-12-22
- topic: Mandarin voice, English captions
- stage: captions
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L1190 and L1628

Allowed at L1190. An early note to the episode chat said captions would need Chinese; the user corrected that at L1628. Standing: User-approved. Current: yes, for all episodes.

### EXP-01-D-010: Episode 1 Mom line
- source: conversation "AI voice creation app", 2026-12-22
- topic: Episode 1 Mom line
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: high
- evidence: user as relayed, L1544; user, L1628

Offered: two as-written takes, 快点, 哎呀. The as-written take A was the default until the user chose 快点 (L1544, L1628). Final: `3b_mom_z1_t1`. Standing: User-approved. In the released episode.

### EXP-01-D-011: Do not speed Leo up to fit
- source: conversation "AI voice creation app", 2026-12-22
- topic: no speeding up
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: plan at L1111; finished episode checked

Proposed: a shorter line or a longer shot. Implemented by the episode chat: extra frames for clips 1 and 5a, small shifts for 2, 3a and 7. The user accepted the finished episode. Standing: Implemented and verified. Current: yes.

### EXP-01-D-012: Pause voices for the urgent render
- source: conversation "AI voice creation app", 2026-12-22
- topic: one card job when urgent
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: L1587, L1603, L1623
- limitations: no explicit approval

User had said to run everything at once (L396). When memory ran out during Ep 1's final render, voices were paused and the user told the reason (L1623). No objection recorded; not an explicit approval. Standing: Implemented and verified. Current: yes, as practice.

### EXP-01-D-013: Episode 2 made with AI voices, not the user's recordings
- source: conversation "AI voice creation app", 2026-12-22
- topic: AI voices for Episode 2
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: medium
- evidence: user, L1313: "Leta also rendee the complete video of episode 2"; voices approved at L1908

The user had planned to record it (relayed, L845). After "Leta also rendee the complete video of episode 2" (L1313), AI voices were used and the user was told. Standing: User-approved through later approvals of those voices.

### EXP-01-D-014: Old Episode 2: Mandarin in two of five Mom lines
- source: conversation "AI voice creation app", 2026-12-22
- topic: Mandarin in old Episode 2
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, superseded
- behavior: not_applicable
- confidence: high
- evidence: user, L1908: "chinglish lines are good to go"
- superseded_by: EXP-01-D-016

Offered all, two, or none. Answer: "That all sounds good" (L1665), which names none; two were chosen and the user told. Later: "chinglish lines are good to go" (L1908). Standing: User-approved. Superseded with the old script (EXP-01-D-016).

### EXP-01-D-015: "Forty-five seconds later" as text only
- source: conversation "AI voice creation app", 2026-12-22
- topic: text-only time skip
- stage: captions
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, superseded
- behavior: not_applicable
- confidence: high
- evidence: user, L1908
- superseded_by: EXP-01-D-016 (new script); the principle lives on in EXP-01-K-005

User's idea (L1908). Standing: User-approved. The line belonged to the old script; the principle is EXP-01-K-005.

### EXP-01-D-016: Old Episode 2 script replaced by "The Ten-Minute Timer"
- source: conversation "AI voice creation app", 2026-12-22
- topic: new Episode 2 script
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: medium
- evidence: user brief saved in story_research/V2_BRIEF.md; relayed at L2033
- limitations: pasted in another chat, not seen here first hand

Reported by the episode chat after the user pasted the V2 brief. All 14 old lines (`out/ep2`) are Superseded. Six new lines made (`out/ep2_v3`).

### EXP-01-D-017: New Episode 2 voices
- source: conversation "AI voice creation app", 2026-12-22
- topic: new Episode 2 voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: medium
- evidence: user as relayed by the episode chat: "B"; takes confirmed in studio/config/ep02.json
- limitations: only two of six lines were explicitly chosen

Offered A or B for two lines. The user answered "B" in the episode chat: `mom_2_t4` and `mom_3_MANDARIN_t7`. The other four takes: no objection, **not separately confirmed**. Project notes say the finished episode was uploaded with no changes asked. Standing: B lines User-approved (relayed); others Implemented and verified as used.

### EXP-01-D-018: Old Episode 3 voices
- source: conversation "AI voice creation app", 2026-12-22
- topic: old Episode 3 voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: user, L2018: "With Mandarin", for Mom only
- superseded_by: new Episode 3 script and takes, story_research/EP3_EP4_USER_SCRIPTS_2026-12-22.md

First set contained takes far too deep; replaced (L2013). The user chose "With Mandarin" for Mom (L2018) and never commented on Leo's corrected takes. Superseded: Ep 3 has a new script and new takes. The user decided for the "geeked" version, not the tea version these takes used.

### EXP-01-D-019: Hold Episode 4 voices from this chat
- source: conversation "AI voice creation app", 2026-12-22
- topic: Episode 4 voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: no ep4 takes exist in VoiceStudio/out
- superseded_by: new Episode 4 script, story_research/EP3_EP4_USER_SCRIPTS_2026-12-22.md

None were made here. The script was later replaced. Standing: Superseded; do not run the `ep4` entries in `leo_lines.py` or `mom_lines.py`.

### EXP-01-D-020: Add a pitch check to every batch
- source: conversation "AI voice creation app", 2026-12-22
- topic: pitch check on every batch
- stage: quality_review
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: run on all 56 new Episode 2 takes
- related_files: originals/VoiceStudio/out/check_v3_pitch.txt

Adopted after EXP-01-D-018. Implemented in `pitch.py`; caught nothing wrong in the six chosen Ep 2 takes. Standing: Implemented and verified. Current: yes.
