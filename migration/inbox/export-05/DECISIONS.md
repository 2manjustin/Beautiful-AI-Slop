# Export 05: Decisions

### EXP-05-D-001: Part 1 v1 turned down
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: Part 1 quality
- stage: quality_review
- scope: project_specific:corner-booth-pipeline
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: user, L691: "It not up to my standard why si there stuturs and all of that through out the video. its very lackluster"
- reason: stutter and a lacklustre result
- related_files: output/part1_vertical.mp4 in the session folder

The 40 s Part 1 is not a model for new work. Two of its beats (18 to 40 s) were recut from existing footage because no new clips could be generated. The helper review before that had fixed layout and sound but not named the stutter.

### EXP-05-D-002: edge-tts narrator turned down
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: narrator voice
- stage: voice
- scope: project_specific:corner-booth-pipeline
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: user, L691: "ALSO the voice is very lacking pleas emake it the same as the example video"
- reason: user found it very lacking
- related_decisions: EXP-01-K-010, EXP-02-K-050

Voice was en-US-AndrewMultilingualNeural at +8%. A clone of the example clip's narrator was planned and never made. Today the locked voices apply.

### EXP-05-D-003: Keep the quality of the reference clip
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: quality target
- stage: quality_review
- scope: global
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user, L4: "please maintain the qaulity of the referecne video throughotu the animationa"

The user's example clip is the quality standard. This is the earliest form of the later likeness and quality-floor rules (EXP-02-K-031, EXP-02-K-032).

### EXP-05-D-004: Expand the story to work against study
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: story direction
- stage: script
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user, L691: "the struggles ofhavcing to balance tryign to strudy and working in the resturant"
- related_decisions: EXP-05-K-014

The theme is the user's own: serving customers while trying to study, then a boss wave of people. The four rewritten scripts are not approved, only the theme.

### EXP-05-D-005: Work freely, but mind the limit
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: autonomy and helpers
- stage: infrastructure
- scope: project_specific:corner-booth-pipeline
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: user, L4: "be conservative with m y limit that i currently have on claude"; L385 "Use more sup agents go"; L865 "keep going swarm more agents"
- superseded_by: user's later handoff rule: lean agent use (local-environment export)

The user allowed changes without asking, asked for care with the Claude limit, and later asked several times for more helpers. This applied to this session. The later rule is lean helper use.

### EXP-05-D-006: Rebuild plan accepted, then stopped
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: local AI rebuild
- stage: cross_stage
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: plan dialog accepted at L815, L907, L952; user, L1011: "cancel everything stop please"; L1095 "stop evertythgn"
- superseded_by: local Blender pipeline, EXP-02-W-001
- related_files: originals/plans/00_main_plan.md

The plan was a fully local rebuild: story, cloned voice, start frames, Wan 2.2, 24 fps renderer. It was cancelled about 15 minutes after the first acceptance. The acceptance no longer authorises any step, including downloads.

### EXP-05-D-007: Local models instead of a paid service
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: cost
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: not_applicable
- confidence: medium
- evidence: user, L662: "I'll add a key"; no key was ever set in this session
- superseded_by: EXP-02-K-005

The user first offered to add a paid provider key, then the plan moved to local models that need none. The current rule is free tools only (EXP-02-K-005).
