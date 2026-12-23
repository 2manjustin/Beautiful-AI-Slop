# Conflicts: EXP-07

"L123" is the line number in the session transcript. Script paths starting with `leos-quest/` mean `migration/inbox/local-environment/originals/older/leos-quest/`.

### EXP-07-C-001: Who may push
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: Git rule
- stage: infrastructure
- scope: global
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: L486 against EXP-03-K-007 and LOC-D-010
- superseded_by: EXP-03-K-007 and LOC-D-010

Here: ask before every Git change. Since 2026-12-23: Claude pushes work branches, the user merges into main. The later rule wins. The old rule still exists as a memory note (`leos-quest/memory-notes/git-approval-required.md`) and must not be loaded as current.

### EXP-07-C-002: Submission notes
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: pull request text
- stage: publishing
- scope: global
- authority: unresolved
- behavior: desired
- confidence: medium
- evidence: user wrote "Make sure I'm able to put submission notes" (L486)

The rule of 2026-12-23 does not say whether the user still wants to write or change the notes. Safe handling: Claude drafts the pull request text and the user can edit it before merging.

### EXP-07-C-003: Did the user prefer 3D here?
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: claimed preference
- stage: concept
- scope: project_specific:leos-quest
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: memory note leos-quest-project.md and LOC-K-008 against the user messages at L299 and L746

The memory note says the user prefers the 3D look, and LOC-K-008 repeats it. The note was written before the 3D clip was finished. In this conversation the user only asked for a 3D version and later "can you open it up". Later approvals in other exports, not this one, are the evidence for the 3D look.

### EXP-07-C-004: One merge sentence can be read two ways
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: merge wording
- stage: infrastructure
- scope: global
- authority: superseded
- behavior: not_applicable
- confidence: medium
- evidence: user wrote "Make sure you don't merge it upon request" and "then we can upload and then merge up into the file" (L486)
- superseded_by: EXP-03-K-007 and LOC-D-010

Claude read it as: never merge unless asked. The later rule settles it: the user merges.
