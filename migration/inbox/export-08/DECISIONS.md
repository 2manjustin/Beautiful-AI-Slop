# Decisions: EXP-08

"Line N" is the line in the session transcript.

### EXP-08-D-001: Build an own Higgsfield-like tool
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: own video tool
- stage: concept
- scope: project_specific:kinora
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: user wrote "Build a clone of Higgsfield . Turn my images and ideas into videos" (line 4)
- limitations: the quote approves the goal, not the finished tool
- superseded_by: local Blender studio pipeline (EXP-02-K-067, LOC-W-001)

The user asked: "Build a clone of Higgsfield . Turn my images and ideas into videos" (line 4). Claude built Kinora, a single-page tool with its own name and look. It animates photos or drawn scenes; it does not generate realistic footage. The user did not comment on the result.

What stays valid is the wish behind it: the user's own tool that turns ideas into videos. The local Blender studio now serves that wish.

### EXP-08-D-002: Local version with OpenRouter
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: paid image service
- stage: generation
- scope: project_specific:kinora
- authority: user_approved, superseded
- behavior: desired
- confidence: high
- evidence: user wrote "combine kinora with this now please" (line 316)
- related_files: EXP-08-F-002
- superseded_by: EXP-02-K-005, free tools only

History: Claude offered a local version with a key box (line 280). User: "Not now" (line 285). One minute later: "combine kinora with this now please" (line 316). Claude built it with a box where the user pastes the key.

Now replaced: the current rule is free local tools only (EXP-02-K-005), and AI images through OpenRouter cost credits.

### EXP-08-D-003: Free text model for planning
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: free planning model
- stage: storyboard
- scope: project_specific:kinora
- authority: implemented_unverified, superseded
- behavior: observed
- confidence: medium
- evidence: pasted example at line 427; mocked test at line 456
- related_files: EXP-08-F-002
- dependencies: EXP-08-P-001
- superseded_by: scripts written by the user (EXP-02-K-009, EXP-02-K-010)

The user pasted OpenRouter's example request for the model `openrouter/free` with no words of their own (line 427). Claude read this as a wish and added "Plan with AI". The user did not confirm or react.

### EXP-08-D-004: Keys never go into files or chats
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: handling keys
- stage: infrastructure
- scope: global
- authority: implemented_verified
- behavior: desired
- confidence: high
- evidence: user wrote "wqait delete that api key pl;ease" (line 387); search of the session folder found no copy (line 414); this export scanned both files again and found none
- related_decisions: EXP-08-C-001

Claude refused to store or type the pasted key and built a password box instead. The key is remembered on the device only if the user ticks a box, which is off by default. Tests used a placeholder key and a fake endpoint. The user then asked to have the key deleted.

Keep for any later tool: no key in code, pages, chats or the repository.
