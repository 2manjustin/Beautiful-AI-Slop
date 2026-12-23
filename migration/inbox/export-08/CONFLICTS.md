# Conflicts: EXP-08

"Line N" is the line in the session transcript.

### EXP-08-C-001: "Delete the key" against what was possible
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: exposed key
- stage: infrastructure
- scope: global
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: lines 387, 404 and 422
- related_decisions: EXP-08-D-004

The user asked for the key to be deleted (line 387). Claude confirmed that no project file held it, but could neither remove the chat messages nor cancel the key. So the key counts as exposed and should be revoked. It may not belong to OpenRouter at all: Claude noted that its form was unusual (line 280).

Claude's own search command also contained a piece of the key, so the conversation log must not be published or copied into the repository.

### EXP-08-C-002: Paid images against free tools only
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: paid services
- stage: generation
- scope: project_specific:kinora
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: line 316 against EXP-02-K-005
- superseded_by: EXP-02-K-005

Here the user asked to connect OpenRouter, whose image model costs credits. Two days later the user's rule was free tools only, with no Higgsfield credits (EXP-02-K-005). The later rule wins.

### EXP-08-C-003: Technical defaults differ from the show
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: format defaults
- stage: cross_stage
- scope: project_specific:kinora
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: constants FMT and st and the recording code in kinora-local/index.html, against export 02
- superseded_by: EXP-02-D-003, EXP-02-K-010, EXP-02-K-033

Kinora: 16:9 by default, 30 fps, real-time recording, teal and orange grade, captions near the bottom edge, model-written story. Present show: vertical, 24 fps, frame-by-frame Blender renders, its own approved look, room for app buttons (EXP-02-K-038), and scripts by the user (EXP-02-K-010). Do not carry Kinora's defaults over.
