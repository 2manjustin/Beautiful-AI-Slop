# Assets: EXP-08

"Line N" is the line in the session transcript.

### EXP-08-A-001: The two Kinora files
- source: conversation "Higgsfield clone for video generation", 2026-12-20
- topic: Kinora code
- stage: storyboard
- scope: project_specific:kinora
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: SHA-256 of both files compared with the local-environment export on 2026-12-23
- related_files: EXP-08-F-001, EXP-08-F-002, EXP-08-F-003
- superseded_by: local Blender studio pipeline (EXP-02-K-067, LOC-W-001)

Both were written by Claude for the user in this conversation. Kinora is not somebody else's repository.

- `kinora/index.html`: first version, also stored as a private Claude artifact named "Kinora studio".
- `kinora-local/index.html`: the later version, with everything in the first plus the key box, AI images and Plan with AI. Use this one.

Both are already in the local-environment export with identical checksums, so they are referenced and not copied. The original session folder is removed if that session is deleted. The page loads two web fonts and otherwise needs no installation.
