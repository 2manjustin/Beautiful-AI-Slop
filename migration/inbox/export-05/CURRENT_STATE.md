# Export 05: Current state

### EXP-05-S-001: Stopped at the user's request
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: overall state
- stage: cross_stage
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: observed
- confidence: high
- evidence: L1011 and L1095; no later work in this session
- superseded_by: EXP-02 current state

Part 1 v1 was rendered and rejected. Part 2 has a rough old-story preview; Parts 3 and 4 have no film. None was finished. The project continued later as the brick sitcom in Blender.

### EXP-05-S-002: The pipeline is half changed
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: code state
- stage: infrastructure
- scope: project_specific:corner-booth-pipeline
- authority: unresolved
- behavior: observed
- confidence: high
- evidence: file times and contents compared
- related_files: originals/scripts/common_before_24fps.py

`common.py` is already at 24 fps, but `render_episode.py` still has slow motion, back-and-forth playback and none of the new HUD fields. `generate_clips.py` has no local option and `generate_audio.py` no clone option. `make_extras.py` was being edited and is unchecked. Settings hold story v2, while voices, subtitles, thumbnails and posting text belong to the old story. Running it would mix both.

### EXP-05-S-003: Daily task is switched off
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: scheduled task
- stage: infrastructure
- scope: project_specific:corner-booth-pipeline
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: task state read on 2026-12-23: Disabled
- superseded_by: local Blender pipeline, EXP-02-W-001

Windows task `CornerBoothToYale-Daily` still exists but is disabled. It would try to make clips each day and render with the half-changed code. It should not be enabled; removing it is the user's choice.

### EXP-05-S-004: Files at risk
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: storage
- stage: infrastructure
- scope: project_specific:corner-booth-pipeline
- authority: unresolved
- behavior: observed
- confidence: high
- evidence: folder listing

The session folder is deleted with the session, and the helpers' scratch folder is temporary. Everything useful and small is in this export or the local-environment export. The rejected films, previews, voice files, effects, stopgap clips and logs remain solely there. D:/CornerBoothAI holds nothing irreplaceable.
