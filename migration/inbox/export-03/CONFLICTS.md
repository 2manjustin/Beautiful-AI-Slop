# Conflicts: EXP-03

### EXP-03-C-001: Two repositories in use
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: repository
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: git remote of the other clone

The user gave `2manjustin/Beautiful-AI-Slop`, which holds the migration setup. Another session's local clone (`VoiceStudio/tmp/export-clone`) points to `2manjustin/Claude` and had no commits. That export may be going to the wrong place.

### EXP-03-C-002: Goal
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: project goal
- stage: concept
- scope: project_specific:brick-sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: project files on 2026-12-23

Here: remake the 306 s compilation with HUD boxes and original audio. Later project files: a reusable studio with new scripts. The later goal wins; EXP-03-K-010 and EXP-03-K-011 are style history unless the user says otherwise.

### EXP-03-C-003: Best design
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: base design
- stage: concept
- scope: project_specific:brick-sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: medium
- evidence: this conversation against project handoff

I recommended A as base; the user chose B. Later files say E is the base. Latest user choice wins; confirm with the other session's export.

### EXP-03-C-004: Approval rule
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: approval rule
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: medium
- evidence: project memory episode1-approved-stills

Here: stills approved by the user before full renders. Later project memory: Claude may approve at 8+ for Episodes 1-2. Whether that extends to other work is unresolved.

### EXP-03-C-005: Grades
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: grades
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: not_applicable
- confidence: high
- evidence: originals/qa/grades_B.json; D and E review.json

`grades_B.json` still holds 8s for the 16:13 board that I withdrew. The interim E F3 score of 6.5 was for the wrong picture; the corrected score was 7. Later outside scores for later rounds were lower (6/6/7).

### EXP-03-C-006: Project folder
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: project folder
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: folder comparison on 2026-12-23

Project memory says the OneDrive folder is only a link to D. On 2026-12-23 it was a separate, older copy: it lacks `studio/`, `VoiceStudio/` and newer scripts, and its `HANDOFF_new_chat.md` differs. Treat D as the source of truth.

### EXP-03-C-007: "No C drive"
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: drive C
- stage: infrastructure
- scope: shared_infrastructure
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: folder check on 2026-12-23; project memory no-c-drive

The user's later rule sends all work to D, yet this conversation's working files and the live `look4` folder were still under the C temporary folder at audit time.

### EXP-03-C-008: Old look praise
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: old look
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: not_applicable
- confidence: high
- evidence: originals/qa/QA.md against originals/briefs/BRIEF.md

`QA.md` says the user loved the dark-wood style; later the same day they asked for a rebuild. The rebuild wins.

### EXP-03-C-009: GPU speed
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: render speed
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: not_applicable
- confidence: medium
- evidence: two handoff files

Old handoff: 9-10 s per frame. Later: about 3 s with GPU denoising. Use the later figure only for the scene it was measured on.
