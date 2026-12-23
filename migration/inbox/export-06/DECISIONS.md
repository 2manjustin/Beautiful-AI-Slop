# Decisions: EXP-06

`[L123]`-style numbers are lines of the session record 751a10c1. Clock times are UTC on 2026-12-20 unless stated.

### EXP-06-D-001: Turn the script into videos and expand it
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: start of the series
- stage: concept
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: not_applicable
- confidence: high
- evidence: L47, user: "Create AI videos utilizijng these Script and expand on it"

The user brought a finished 5-episode script, a 10 s original clip and a kit. Ten bonus shots were added (two per episode), among them the opening-day flashback.

### EXP-06-D-002: Higgsfield instead of the 3D season
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: generation route
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: not_applicable
- confidence: high
- evidence: L482, user: "Yes, use Higgsfield"; L1071, user: "Yes, make them all" (free drafts)
- superseded_by: EXP-06-D-007, then EXP-04-K-005

The first local 3D season was finished, then the user chose Higgsfield. The approval covered free drafts and downloads.

### EXP-06-D-003: Longer scenes, almost always talking, funny side characters
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: scene style
- stage: script
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: L1532, user: "lets make it bigger clips pelase"; 07:10 UTC, user: "WRITE THE SCENES OUT THROUHGOLY so that theya re almsot always tlaking and please feel free to make some funny characters topo pelase too"
- superseded_by: 35 to 45 s vertical episodes (later chats) for the length only

Led to 27 to 30 s scenes and to Gary, Chef Bao, Servo and Mia. The scene length is replaced. **Constant talk and the funny side characters remain a stated wish of the user.**

### EXP-06-D-004: Six episodes that come together at the end
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: season shape
- stage: concept
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: 07:08 UTC, user: "MAKE 6 different episodes"; 07:09 UTC, user: "it is a short form content that is comigna ll topgether at the end too"
- superseded_by: the user's newer episode plan of 2026-12-22

Episode 6 and the round-table finale were written for this. The lasting idea: short episodes that share threads and pay off together.

### EXP-06-D-005: No quality check of generated clips
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: quality control
- stage: quality_review
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: 07:08 UTC, user: "we do noit need to quality check it but ionstead focus on the duration adn gift the AI a script"
- superseded_by: EXP-04-D-008 (8 out of 10 with a double-check)

Applied only to the free Higgsfield drafts, to keep them running. Do not use it as a general rule.

### EXP-06-D-006: Keep the Higgsfield clips as references
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: style reference
- stage: quality_review
- scope: project_specific:brick-toy sitcom
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: 07:08 UTC, user: "keep these ars refrence for my workflow int he future"; 14:32 UTC, user: "use these as rerfrences and continue adn expand on these series"

This is the origin of the later rule that everything is compared side by side with these clips.

### EXP-06-D-007: Learn from Higgsfield, do not depend on it
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: independence
- stage: generation
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: L1850, user: "Can you make videos like the higgfield without needign their AI try to mimic their workflow"; 14:32 UTC, user: "I dont want to be reliant but fo you claude to learn hwo to make this"

The reason behind the later Blender kit. Between these two messages the user once asked for Higgsfield again (EXP-06-D-008).

### EXP-06-D-008: Use Higgsfield with the credits
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: credits
- stage: generation
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: not_applicable
- confidence: high
- evidence: L2631, user: "run it throuh higgsfield remmeber i ahve credits now"
- superseded_by: EXP-04-D-002 and EXP-04-K-005

Two scenes were then made as free drafts. No credits were spent.

### EXP-06-D-009: Map the story before making anything
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: planning
- stage: storyboard
- scope: reusable_creative
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: 14:20 UTC, user: "Map out what youw ant first for the videos please"; 14:21 UTC, user: "BEFORe u start it and make qit clear enganging and make it so its understandbale"; L2850, user: "Looks good, start"

A one-line-per-scene table with "what happens" and "hook" was shown first and accepted at once. A good format to repeat before every new episode.

### EXP-06-D-010: Work starts on "go" and must not crash the PC
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: working method
- stage: infrastructure
- scope: shared_infrastructure
- authority: user_approved
- behavior: desired
- confidence: high
- evidence: 07:29 UTC, user: "all i have to say is go an deveyrthtign will be gopod to go"; 14:18 UTC, user: "PLESe do not crash my computer"

Prepare everything, then wait for one word. Scheduled runs were removed because of this.

### EXP-06-D-011: Pictures first in HyperFrames, sound later
- source: conversation "Video tutorial with Higgsfield connector" (local Claude Code session 751a10c1), 2026-12-20 to 2026-12-21
- topic: HyperFrames
- stage: animation
- scope: project_specific:brick-toy sitcom
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: L3695, user: "Use hyper gram to create the videos and the audio we can worry about later"; L4317, user: "Yes, make them all"; L4442, user: "stop"
- superseded_by: the Blender kit in later chats

One scene was made. The user approved the other nine a day later and stopped the work three minutes after that, following an app restart. No reason was given, so **the stop is not proof that the look was rejected.**
