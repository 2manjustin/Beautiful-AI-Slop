# Conflicts

### EXP-01-C-001: Two versions of the card lock script
- source: conversation "AI voice creation app", 2026-12-22
- topic: two versions of the card lock
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: observed
- confidence: high
- evidence: byte comparison on 2026-12-23
- related_files: originals/look4/gpu.sh

The live lock script, in the episode chat's temporary folder on C:, differs from the copy in `<project>\project_backup\episode1_look\motion_2026-12-22\gpu.sh`. The live one also sends temporary files to D:, waits when D: has under 12 GB free, and lets short tests go before final frames. Windows can clear the temporary folder. This package holds the live version of 2026-12-23. Export 02 owns the script and should confirm the final one.

### EXP-01-C-002: Which Leo
- source: conversation "AI voice creation app", 2026-12-22
- topic: which Leo
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: not_applicable
- confidence: high
- evidence: user, L793, then L876

Older text may say Leo = voice 01, "do not change". The user replaced it with 04 one minute later. **Current: 04.**

### EXP-01-C-003: How strong Mom's accent is
- source: conversation "AI voice creation app", 2026-12-22
- topic: accent strength
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: not_applicable
- confidence: high
- evidence: user, L1065 and L1190

Older notes say "cloned_3 with a light accent". **Current: `mom_strong_4`, strong accent.**

### EXP-01-C-004: Caption language for Mandarin
- source: conversation "AI voice creation app", 2026-12-22
- topic: caption language
- stage: captions
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: not_applicable
- confidence: high
- evidence: user, L1628

One early message asked for Chinese characters in captions. **Current: English only.**

### EXP-01-C-005: "Do it all at once" against one job at a time on the card
- source: conversation "AI voice creation app", 2026-12-22
- topic: parallel or one at a time
- stage: infrastructure
- scope: global
- authority: unresolved
- behavior: not_applicable
- confidence: medium
- evidence: user, L396; practice from L1587

The user asked for parallel work; practice became one heavy card job at a time for urgent renders (EXP-01-D-012). Not explicitly approved. Suggested reading: parallel by default, exclusive when it speeds up what the user is waiting for.

### EXP-01-C-006: Grandpa has an approved voice but must be silent
- source: conversation "AI voice creation app", 2026-12-22
- topic: Grandpa voice or silence
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: user, L1190; V2_BRIEF.md

Voice approved at L1190; the V2 brief says "100% SILENT". Keep the voice, do not write lines for him in this series unless the user asks.

### EXP-01-C-007: "Do not change Leo" against "closer to screaming"
- source: conversation "AI voice creation app", 2026-12-22
- topic: Leo locked or louder
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: not_applicable
- confidence: medium
- evidence: HANDOFF_new_chat.md, state of 2026-12-22 22:20

Later request seen only in project notes: Leo should feel like screaming without really screaming. Raw-take rule EXP-01-K-018 and the locked clip may limit this. Defer to export 02 for the outcome.

### EXP-01-C-008: Old and new scripts side by side
- source: conversation "AI voice creation app", 2026-12-22
- topic: old and new scripts
- stage: script
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: files present on 2026-12-23

Scripts for old Ep 2, 3 and 4 remain in `story_research\scripts` and inside `leo_lines.py` and `mom_lines.py`. **Valid:** `V2_BRIEF.md` (Ep 2) and `EP3_EP4_USER_SCRIPTS_2026-12-22.md` (Ep 3, 4), per project notes.

### EXP-01-C-009: Voices recorded by the user, or made by AI
- source: conversation "AI voice creation app", 2026-12-22
- topic: recorded or AI voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: STORY_RULES.md section "Voices"; later approvals at L1190 and L1264

`STORY_RULES.md` still says (section "Voices", checked 2026-12-23) "The user records the lines ... Never generate, fetch or replace a voice". The user later approved AI voices for all episodes. That rule looks out of date; confirm before copying it into shared rules.

### EXP-01-C-010: ElevenLabs settings in a pasted brief
- source: conversation "AI voice creation app", 2026-12-22
- topic: ElevenLabs in the brief
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved
- behavior: not_applicable
- confidence: medium
- evidence: V2_BRIEF.md, "Our standing rule"; user, L4

The V2 brief as pasted mentioned ElevenLabs. The free, local rule stands (EXP-01-K-001).

### EXP-01-C-011: Is the C: folder a link or a copy
- source: conversation "AI voice creation app", 2026-12-22
- topic: C: folder link or copy
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: observed
- confidence: medium
- evidence: L306 and L331

Notes disagree; a full older copy was seen on 2026-12-22 (EXP-01-K-031). Check before deleting anything.
