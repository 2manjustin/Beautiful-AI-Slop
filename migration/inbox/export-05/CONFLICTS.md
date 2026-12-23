# Export 05: Conflicts

### EXP-05-C-001: Low-poly wording against the brick look
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: style wording
- stage: character_design
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: entries named below
- superseded_by: EXP-04-K-001

**Here:** avoid "blocky", say "stylized low-poly"; a start-frame script nevertheless says "blocky low-poly".

**Elsewhere:** the current figures are deliberately brick-like (EXP-03, EXP-04-K-001).

**Suggested reading:** the wording is only a filter workaround, not a style wish.

### EXP-05-C-002: No Yale in the picture
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: YALE pennant
- stage: environment_design
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: entries named below
- superseded_by: EXP-04 summary, item 3

**Here:** Yale must stay out of video prompts.

**Elsewhere:** the reference clip shows YALE, and the user later rejected a sign without it (EXP-04).

**Suggested reading:** show YALE in our own renders; use the workaround only with hosted generators.

### EXP-05-C-003: Episode length
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: length
- stage: script
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: entries named below
- superseded_by: EXP-02-K-020

**Here:** 40 s, then about 58 s per part.

**Elsewhere:** 35 to 45 s, hard limit 45 s (EXP-02-K-020).

**Suggested reading:** the later rule wins.

### EXP-05-C-004: Frame rate
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: 30 or 24 fps
- stage: animation
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: entries named below
- superseded_by: EXP-02-K-033

**Here:** v1 was 30 fps; the plan moved to 24.

**Elsewhere:** 24 fps (EXP-02-K-033).

**Suggested reading:** 24 fps; both sources agree in the end.

### EXP-05-C-005: Voice source
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: narrator voice
- stage: voice
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: entries named below
- superseded_by: EXP-02-K-050

**Here:** copy the example clip's narrator with Chatterbox.

**Elsewhere:** Qwen3-TTS with locked character voices; Chatterbox speech was rejected by ear (EXP-01-K-010, EXP-01-K-017).

**Suggested reading:** use the locked voices.

### EXP-05-C-006: Part and episode numbers
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: numbering
- stage: script
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: entries named below
- superseded_by: EXP-02 episode list

**Here:** Part 1 to 4: Daily Juggle, Boss Wave, After Close, Decision Day.

**Elsewhere:** Episodes 1 to 5 are different sitcom stories (EXP-02).

**Suggested reading:** never match them by number.

### EXP-05-C-007: Origin of the reference clip
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: clip origin
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: helper task texts; EXP-04-K-001

**Here:** helper texts say it was made with Veo.

**Elsewhere:** later exports call these the user's Higgsfield clips.

**Suggested reading:** origin not proven; ask the user only if it matters, for example for rights.

### EXP-05-C-008: Helper use
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: many or few helpers
- stage: infrastructure
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: entries named below
- superseded_by: user's later handoff rule: lean agent use

**Here:** "keep going swarm more agents" (L865), but also "be conservative with m y limit" (L4).

**Elsewhere:** later wish: lean helper use.

**Suggested reading:** few helpers unless the user asks again.
