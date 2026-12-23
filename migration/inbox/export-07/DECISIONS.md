# Decisions: EXP-07

"L123" is the line number in the session transcript. Script paths starting with `leos-quest/` mean `migration/inbox/local-environment/originals/older/leos-quest/`.

### EXP-07-D-001: Entertainment series in parts, like the reference
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: format
- stage: concept
- scope: project_specific:leos-quest
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: user wrote "THE EXPLAINER SHOULD BE ENTERTAINMENT SOMETHIGN LIKE THIS VIDEO" and "a multi parter animated style jsut like this" (L135)
- related_files: EXP-07-F-013

The first idea, a 30 s explainer chosen in a question form (L114), was dropped in the same message. The current show keeps the same basic direction: animated entertainment in parts. Name and story of this version are historical.

### EXP-07-D-002: 20 s silent test first
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: test clip
- stage: concept
- scope: project_specific:leos-quest
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: user wrote "20 second clip no audio needed jsut want to see the visuals for now then we can build it from here" (L135)
- superseded_by: current format: 35 to 45 s with free local voices, 24 fps, vertical

A limit for this first test only. The habit behind it still holds: show the look first, then build.

### EXP-07-D-003: Make it in Blender
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: 3D route
- stage: generation
- scope: global
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user wrote "can we make a 3d version now i just downlaoded blender and want tyo see how you make it" (L299)

The start of the Blender route. The user asked to see a 3D version; they did not say in this conversation that they liked it better than 2D. Later exports show Blender becoming the production method.

### EXP-07-D-004: Save the character
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: character file
- stage: character_design
- scope: project_specific:leos-quest
- authority: user_approved, implemented_verified
- behavior: desired
- confidence: high
- evidence: user wrote "save the character now" (L486)
- related_files: EXP-07-F-005, EXP-07-F-007

Approval to save this Leo, not a statement that his look is final. His look was later replaced by the approved design B people; see exports 03 and 04.

### EXP-07-D-005: Older rule: approve every Git change
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: Git approval
- stage: infrastructure
- scope: global
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: user wrote "don't change anything in my Git unless I tell you so. Always ask for approval on that." (L486)
- superseded_by: EXP-03-K-007 and LOC-D-010 (2026-12-23)

Also in that message: "I have to accept it prior to doing it", "Make sure you don't merge it upon request", "Make sure I'm able to put submission notes".

What changed on 2026-12-23: Claude pushes work branches itself, without asking. What stays the same: Claude does not merge into main; the user does. Submission notes were not mentioned again; see EXP-07-C-002.

### EXP-07-D-006: Spoken go-ahead was not used for an upload
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: voice approval
- stage: infrastructure
- scope: project_specific:leos-quest
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: spoken by the user: "You can now put this into my GitHub" (L614); Claude's replies at L638 and L732
- superseded_by: branch pushing rule of 2026-12-23

Claude installed the GitHub command-line tool but asked the user to type e-mail, name and approval, because speech recognition can mishear names. The user did not answer that; nothing was uploaded.

### EXP-07-D-007: Quest card must not cover the face
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: card position
- stage: captions
- scope: reusable_creative
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: first position covered Leo's face; moved and rechecked at L682 to L700
- limitations: Claude's choice; no comment from the user
- related_files: EXP-07-F-004

Place the card beside the face, over a quiet part of the picture, and check it on real frames. Claude first guessed that Leo stood on the right and put the card on the left (L463); the render showed the opposite.
