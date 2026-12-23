# Current state

### EXP-01-S-001: Working: free voice engine and three locked voices
- source: conversation "AI voice creation app", 2026-12-22
- topic: voice engine and voices
- stage: voice
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: used in released episodes

Qwen3-TTS runs from `<project>\VoiceStudio`. Leo, Mom and Grandpa are approved and locked. The full cycle from script line to approved take has been used for two released episodes (EXP-01-W-003).

### EXP-01-S-002: Not built: the voice app the user first asked for
- source: conversation "AI voice creation app", 2026-12-22
- topic: voice app
- stage: voice
- scope: shared_infrastructure
- authority: proposed
- behavior: desired
- confidence: high
- evidence: no app code exists in VoiceStudio; design at L168

Planned as a local browser page with four tabs: Act it out (Chatterbox), Type it and Make a voice (Qwen3-TTS), My voices. `gradio 6.17.3` is already in the environment. The user has not raised it since the first request; ask before building.

### EXP-01-S-003: Episode voices
- source: conversation "AI voice creation app", 2026-12-22
- topic: episode status
- stage: cross_stage
- scope: project_specific:corner-booth-to-yale
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: Episode 1 file checked here; the rest from project notes read on 2026-12-23
- limitations: Episodes 2 to 5 as written in notes by the episode chat

- Episode 1: finished, uploaded by the user.
- Episode 2, "The Ten-Minute Timer": finished, uploaded, no changes asked.
- Episode 3: finished on 2026-12-23 with a new script and new takes.
- Episode 4: rendering, louder Leo takes being made (EXP-01-C-007).
- Episode 5: draft script only.
- Old Episode 2 (14 lines) and old Episode 3 (9 lines): made, no longer needed.

### EXP-01-S-004: Unchecked
- source: conversation "AI voice creation app", 2026-12-22
- topic: open checks
- stage: quality_review
- scope: project_specific:corner-booth-to-yale
- authority: unresolved
- behavior: observed
- confidence: high
- evidence: L1583 and L522

- Mandarin pronunciation by a native speaker (EXP-01-K-023).
- "Act it out" with the clean Leo 04 clip as target; only the poor old clip was tried (EXP-01-K-015).

### EXP-01-S-005: Suggested next steps
- source: conversation "AI voice creation app", 2026-12-22
- topic: next steps
- stage: infrastructure
- scope: shared_infrastructure
- authority: proposed
- behavior: desired
- confidence: medium
- evidence: none

1. Keep locked voices as read-only shared assets, one folder per series.
2. Let the voice script read its lines from the episode config (EXP-01-W-006).
3. Move `gpu.sh` and Chatterbox off C: and out of temporary folders (EXP-01-C-001).
4. Offer the user a second Leo clip for loud or flat moods, chosen by ear.
5. Ask whether the app is still wanted.

### EXP-01-S-006: Environment
- source: conversation "AI voice creation app", 2026-12-22
- topic: computers and leftovers
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: hardware query at L49; folders listed on 2026-12-23

RTX 3070 8 GB, Ryzen 5 5600X, 32 GB memory, Windows 10. D: is slow but roomy (261 GB free on 2026-12-22); C: is nearly full. A MacBook M4 Pro with 24 GB is the second machine.

Leftovers from this conversation's installs, removable after a check: `VoiceStudio\dl-venv`, `dl-tmp`, `pip-cache`.
