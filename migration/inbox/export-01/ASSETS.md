# Assets

File facts are in `manifest.json`.

### EXP-01-A-001: Locked voices need clip and transcript together
- source: conversation "AI voice creation app", 2026-12-22
- topic: locked voices
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user, L876 and L1190; files byte-identical to the locked originals
- related_files: originals/VoiceStudio/voices/

Cloning uses `voice.wav` **and** the exact `text` in `voice.json`. Treat both as read-only. Leo and Grandpa are unedited generator or converter output; Mom is raised by 3.3 dB only.

Leo's clip is bright and smiling, which limits flat and shouted lines (EXP-01-K-013). Mom is cloned with `language='Chinese'`, Leo with `language='English'`.

### EXP-01-A-002: Voice takes heard in released episodes
- source: conversation "AI voice creation app", 2026-12-22
- topic: released voice takes
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: user_approved, implemented_verified
- behavior: observed
- confidence: high
- evidence: studio/config/ep02.json; user, L1628 and "B" as relayed
- limitations: four of the six Episode 2 takes were used without separate approval
- related_files: originals/VoiceStudio/out/

Raw 24 kHz takes before mixing. `ep1/3b_mom_z1_t1.wav` is Mom's Episode 1 line. The six files in `ep2_v3` are the whole Episode 2 dialogue. All other takes are referenced in the manifest as folders, with checksum listings under `originals/listings/`.

### EXP-01-A-003: Which scripts are templates and which are history
- source: conversation "AI voice creation app", 2026-12-22
- topic: voice scripts
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: all ran in this conversation
- related_files: originals/VoiceStudio/scripts/
- dependencies: EXP-01-K-010

- Reuse as a pattern: `v3_lines.py`, `design.py`, `accent2.py`, `check_any.py`, `pitch.py`, `env.sh`.
- History, with lines from replaced scripts: `leo_lines.py`, `mom_lines.py` (only their `ep1` parts were released).
- Superseded checkers: `check2.py`, `check_lines.py`.
- `like.py` and `vc.py` need the Chatterbox environment, not the VoiceStudio one.

### EXP-01-A-004: The user's real voice was left out on purpose
- source: conversation "AI voice creation app", 2026-12-22
- topic: the user's own recordings
- stage: voice
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: used as conversion input at L460
- limitations: the user has not said whether these may enter the repository

`<project>\story_research\voices\Booth Four\` holds the user's acted recordings and a tone guide. They show the delivery the user wants. Ask before storing them anywhere shared.

### EXP-01-A-005: Assets this package cannot supply
- source: conversation "AI voice creation app", 2026-12-22
- topic: missing or external assets
- stage: voice
- scope: shared_infrastructure
- authority: unresolved
- behavior: observed
- confidence: medium
- evidence: folders checked on 2026-12-23

- Chatterbox software and model: on C:, versions not recorded. Needed for accent route T and `like.py`.
- Newer Episode 3 and 4 takes: made in other chats.
- `customer1` and `customer2`, named in `studio/config/ep04.json`: no such folders in `VoiceStudio\voices` on 2026-12-23.
- VoxCPM2 samples from the MacBook, `<project>\samples\voice_test2_macbook\`: not reviewed here.

Export 02 is the likely source for the last three.
