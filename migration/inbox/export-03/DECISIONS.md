# Decisions: EXP-03

"Line N" is the zero-based line in the session transcript.

### EXP-03-D-001: Automatic redo pass
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: render queue
- stage: infrastructure
- scope: project_specific:brick-sitcom
- authority: user_approved, superseded
- behavior: not_applicable
- confidence: high
- evidence: user wrote "Yes, chain them" (line 114)
- superseded_by: EXP-03-D-003
- related_files: originals/ops/chain_redos.sh

Proposed: re-run the queue after Ep 2 to redo Ep 4 shot 2 and Ep 5 shot 5. User: "Yes, chain them" (line 114). Done: `originals/ops/chain_redos.sh`. Replaced: stopped when the queue was paused for likeness fixes; it never rendered the redos. Current: no.

### EXP-03-D-002: Split rendering between two sessions
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: split rendering
- stage: infrastructure
- scope: project_specific:brick-sitcom
- authority: superseded
- behavior: not_applicable
- confidence: medium
- evidence: originals/briefs/HANDOFF_render_split.md, update box
- superseded_by: one queue run by the other session

Proposed in the handoff. Dropped by the other session because both ran on one PC with one GPU (it quoted the user as saying "same PC"). Current: no.

### EXP-03-D-003: Pause Episode 2 to fix likeness
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: pause for likeness
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: superseded
- behavior: not_applicable
- confidence: medium
- evidence: messages from the other session
- superseded_by: EXP-03-D-006

Decided by the other session at 13:58 after a blind review scored clips 6-7.5. Reason: Mom's arms, Grandpa's hair and Nai Nai's skin were off-model, so more rendering would be wasted. The user later said "pause for a newlook" (relayed).

In between, the other session reported that the user had it restart Episode 2 (line 819), then stopped it on "pause for a newlook" (line 914).

### EXP-03-D-004: Likeness fixes, board of 16:13
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: likeness fixes
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: user wrote "retry it it doesnt look that different" (line 597)
- reason: the difference was not visible to the user; orange light and the dark room stayed the same
- related_files: originals/qa/images/lk2_board_1613_REJECTED_as_seen_by_user.jpg

Proposed: approve incremental fixes. User REJECTED: "retry it it doesnt look that different" (line 597). Likely reasons (my analysis): orange light on the cast and an unchanged dark plank room. Replaced by EXP-03-D-005, then EXP-03-D-006.

### EXP-03-D-005: Hair and cast-light retry (r1-r4)
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: hair and light retry
- stage: character_design
- scope: project_specific:brick-sitcom
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: originals/qa/images/retry_r4_before_mine_ref.jpg
- superseded_by: EXP-03-D-006

Done in a private engine copy: swept-lock hair, neutral cast light. Tested on five stills. Never shown to the user as a finished option. Folded into design C. Image: `originals/qa/images/retry_r4_before_mine_ref.jpg`.

### EXP-03-D-006: Three designs of the same three frames
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: three designs
- stage: concept
- scope: project_specific:brick-sitcom
- authority: user_approved, implemented_verified
- behavior: not_applicable
- confidence: medium
- evidence: request quoted in the body, relayed by the other session; originals/qa/images/board_ABC.jpg

User (relayed): "Just rebuold everythign ... make 3 didfernt sampels for 3 different designs that you think look the best and take the best part of each chaaracter too". Done: A sculpted, B reference-projected, C hybrid (mine). Tested as stills.

### EXP-03-D-007: Which design wins
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: winning design
- stage: concept
- scope: project_specific:brick-sitcom
- authority: user_approved
- behavior: desired
- confidence: medium
- evidence: user quoted by another Claude session: B is the best overall and "captures the faces the best"
- related_decisions: EXP-03-D-006, EXP-03-D-008

Proposed by me: A as base, B's faces, C's hair for Leo. User (relayed) chose B overall and for faces, and C's dumplings. Current for people and dumplings per project memory. My recommendation of A as base: rejected.

### EXP-03-D-008: Design C as a whole
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: design C
- stage: concept
- scope: project_specific:brick-sitcom
- authority: rejected
- behavior: not_applicable
- confidence: high
- evidence: originals/design_c/images/compare.jpg; user chose design B
- reason: the user preferred design B; own grades were 6 to 6.5, below the pass mark of 8

Six rounds. My grades: frames 6.5/6.5/6, then 6/6/6 on the combined board. Not chosen. Reused: `lock()`, the dumpling body.

### EXP-03-D-009: More fixes to design C
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: design C fixes
- stage: character_design
- scope: project_specific:brick-sitcom
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: user interrupted (line 1391)
- superseded_by: designs D and E

The other session asked for arms, head turns, Mom's hair and Nai Nai's face. The user interrupted (line 1391) while I was reading code. Reason unknown. Nothing was changed. D and E took over those points.

### EXP-03-D-010: Final independent check of D and E
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: final check of D and E
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: superseded
- behavior: not_applicable
- confidence: high
- evidence: user wrote "Keep going" (line 1465)
- superseded_by: reviews by other agents

User: "Keep going" (line 1465), after I offered this check. Done: interim check only, and one correction (EXP-03-K-031). The final check was never requested here; the project used other reviewers.

### EXP-03-D-011: "That's my boy!" stays with Mom
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: dialogue speaker
- stage: script
- scope: project_specific:brick-sitcom
- authority: unresolved
- behavior: not_applicable
- confidence: high
- evidence: open question in the opening brief; no answer found

Open question in the opening brief. The other session kept it with Mom "unless the user says otherwise"; the user never answered here. Silence is not approval. Subtitle only.

### EXP-03-D-012: Haiku for a quick status check
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: cheap model for checks
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_verified
- behavior: not_applicable
- confidence: high
- evidence: user wrote "check agian with /model haiku" (line 279)
- related_files: EXP-03-P-002

User: "check agian with /model haiku" (line 279). I read this as a request for a cheap re-check and used a read-only Haiku agent; the user did not comment. See EXP-03-P-002.
