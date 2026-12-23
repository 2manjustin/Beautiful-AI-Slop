# Assets: EXP-03

### EXP-03-A-001: Design C: code, pictures, rebuild steps
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: design C package
- stage: generation
- scope: project_specific:brick-sitcom
- authority: rejected, implemented_verified
- behavior: observed
- confidence: high
- evidence: originals/design_c/images/compare.jpg
- reason: design B was chosen; parts are reused in production
- related_files: EXP-03-F assets under originals/design_c/ and the backup zips
- limitations: a rebuild from the zip was not tested

1. Unzip `design_C_dumplings.zip` and keep its `swarm/` layout. The same files are in `originals/final_B/retry/`; files stored elsewhere in this package are listed in `originals/listings/duplicates.txt`. Test renders of rounds c1 to c5, r1, r2, light1 and speed are only in the zip, because of the 100 MiB package limit.
2. In `swarm/final_B/retry`, run `bash go.sh TAG F1,F2,F3,chars` with BRICK_RES and BRICK_SAMPLES set.
3. Change the absolute paths if the folder moves. `go.sh` also needs `look4/gpu.sh`; the comparison needs `look4/target` from `look_designs_2_hair_motion_target.zip`.

The patches apply to the baseline files in `swarm/final_B/retry/scripts_orig/` and were tested: they reproduce the final scripts exactly, line endings aside.

### EXP-03-A-002: Set textures
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: textures
- stage: environment_design
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: visible in the design C stills

`originals/design_c/tex/`: pennant with crest, scrolls, burger menu and wood were cut from the user's own video frames. Two menu boards, the ink picture and the test sheet were drawn by Claude. Not individually approved.

### EXP-03-A-003: How to read the grading pictures
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: grading pictures
- stage: quality_review
- scope: project_specific:brick-sitcom
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: files themselves

In `check1_board_D_E_interim.jpg` the bottom-right picture is an old design A frame, not E. Use `check2_crops_E_correct.jpg` instead. `lk2_board_1613_REJECTED_as_seen_by_user.jpg` was recovered from the transcript at reduced size.

### EXP-03-A-004: Character reference sheets are originals
- source: conversation "Continue brick sitcom renders", 2026-12-21 to 2026-12-23
- topic: character identity
- stage: character_design
- scope: project_specific:brick-sitcom
- authority: implemented_unverified
- behavior: desired
- confidence: medium
- evidence: used as the likeness reference for every grade

Files: `originals/brick-sitcom-studio/characters/<ID>/refs/`. Sheets exist for TEEN, MOM, GRANDMA, GRANDPA, GIRL, MR_WU, CHEF and ROBOT. Never regenerate or replace them. Identity traits: EXP-03-K-013.
