# Current state: EXP-08

"Line N" is the line in the session transcript.

### EXP-08-S-001: What works
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: Kinora status
- stage: storyboard
- scope: project_specific:kinora
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: lines 165, 211, 218, 363 and 456
- superseded_by: local Blender studio pipeline (EXP-02-K-067, LOC-W-001)

Seen working in a browser test: adding photos, keyword planning, one MP4 render, and the handling of failed requests. Not tested: real OpenRouter requests, Direct with Claude, 9:16 and 1:1 renders, and the download button.

No episode or other finished video came from this tool.

### EXP-08-S-002: Open: revoke the exposed key
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: exposed key
- stage: infrastructure
- scope: global
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: lines 268, 306 and 316 (value removed); request to delete at line 387; answer at line 422

The user pasted a real API key into this chat three times. Claude asked the user to revoke it. Nothing shows that this was done.

Next step for the user: delete the key in the dashboard of the service that issued it (for OpenRouter: Settings, Keys). The chat history on the PC still contains it.
