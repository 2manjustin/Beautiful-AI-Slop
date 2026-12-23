# Export 05: Assets

### EXP-05-A-001: Reference clip and stills
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: look reference
- stage: character_design
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: medium
- evidence: checksum equals ep01/shot01.mp4 of the older quest kit
- related_files: LOC-F-676, LOC-F-677, LOC-F-678

The clip the user attached at L4, plus ref_face, ref_frame and ref_wide taken from it. It shows the hero in a blue jacket, the red booth, lanterns and a pennant that reads YALE. All are in the local-environment export. Helpers called it a Veo clip; later work treats it as the user's Higgsfield clip (EXP-05-C-007).

### EXP-05-A-002: Two generated clips
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: Wan 2.2 results
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: experimental
- behavior: observed
- confidence: high
- evidence: committed files
- related_files: originals/clips/

The only new footage this session made. Stills checked for this export: face, jacket, YALE pennant and room hold well, and the expressions change clearly (worried, grinning, strained), so they are a small acting and light reference for the Blender hero. Faults: the second clip barely moves its camera despite the "over-the-shoulder" prompt, and a small HUD-like mark is baked in beside the pennant.

### EXP-05-A-003: Code worth reusing
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: scripts
- stage: infrastructure
- scope: shared_infrastructure
- authority: implemented_unverified
- behavior: observed
- confidence: medium
- evidence: read, and all scripts parse; not run for this export
- related_files: LOC-F-651, LOC-F-657, LOC-F-658, LOC-F-661, LOC-F-662

In order of value: `check_cadence.py` (stutter check), `generate_sfx.py` (licence-free effects), the caption, popup and panel placement in `render_episode.py`, the word alignment in `tts_clone.py` (`map_words`, `norm_tokens`), `gpu_lock.py`. All are in the local-environment export; pair `render_episode.py` with originals/scripts/common_before_24fps.py.

### EXP-05-A-004: Rejected Part 1 films
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: finished files
- stage: editing
- scope: project_specific:corner-booth-pipeline
- authority: rejected
- behavior: observed
- confidence: high
- evidence: files present on 2026-12-23
- reason: turned down by the user, EXP-05-D-001

part1_vertical.mp4 (28.7 MB) and part1_horizontal.mp4 (25.7 MB) exist only in the session folder. They are evidence of the faults, not material for new videos.
