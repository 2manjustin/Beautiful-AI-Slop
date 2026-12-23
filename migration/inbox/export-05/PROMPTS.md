# Export 05: Prompts

### EXP-05-P-001: Verified winning prompt
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: first shot
- stage: generation
- scope: reusable_creative
- authority: superseded
- behavior: observed
- confidence: high
- evidence: user's brief, L4: "Exact Winning Prompt (Verified Working)"
- superseded_by: local Blender pipeline, EXP-02-W-001
- related_files: originals/prompts/USER_PASTED_BRIEF_verbatim.md

```
Stylized low-poly 3D animation, close-up of a young adult character taping a crisp navy blue triangular wall banner above a red vinyl corner booth inside a glowing Chinese restaurant with red lanterns
```

### EXP-05-P-002: Prompt of clip p1_c2a
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: sitting down with laptop
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: experimental
- behavior: observed
- confidence: high
- evidence: session record L189; result committed
- related_files: originals/clips/p1_c2a_wan22.mp4

Wan 2.2, start frame ref_face.png, 5 s, 6 steps, guidance 1 and 1, seed 42 with random seed switched on, so it cannot be repeated exactly.
```
Stylized low-poly 3D animation, the young adult character in a blue jacket turns around and sits down in the red vinyl corner booth, sets a backpack down and opens a laptop next to tea cups, warm glowing red lanterns, smooth cinematic motion
```

### EXP-05-P-003: Prompt of clip p1_c2b
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: laptop in the booth
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: experimental
- behavior: observed
- confidence: high
- evidence: generate_clips.log; made as p1_c2a__alt1 and renamed at L318
- related_files: originals/clips/p1_c2b_wan22.mp4

Start frame: last frame of p1_c2a. The settings file lists a different prompt under p1_c2b; this is the one that made the clip.
```
Stylized low-poly 3D animation, over-the-shoulder shot of a young adult character in a red vinyl corner booth opening a glowing laptop next to small soy sauce packets and tea cups, warm red lantern light, smooth cinematic camera motion, consistent character, high detail
```

### EXP-05-P-004: Shared prompt parts
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: suffix and negative
- stage: generation
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: observed
- confidence: high
- evidence: generate_clips.py and config files
- superseded_by: local Blender pipeline, EXP-02-W-001

Continuity (Part 1):
```
warm glowing red lanterns, red vinyl corner booth, dark wood paneling, soft cinematic depth of field
```
Motion:
```
smooth cinematic camera motion, consistent character, high detail
```
Negative:
```
text, subtitles, watermark, logo, letters, blurry, low quality, distorted face, extra fingers, deformed hands, static frame, jittery motion, flicker
```

### EXP-05-P-005: Story v2 shot and start-frame prompts
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: 62 shots, 16 start frames
- stage: storyboard
- scope: project_specific:corner-booth-pipeline
- authority: proposed, superseded
- behavior: not_applicable
- confidence: high
- evidence: config files; no picture was made from them
- superseded_by: local Blender pipeline, EXP-02-W-001

Kept in config/part1.json to part4.json and config/keyframes.json (local-environment export, LOC-F-671 to LOC-F-675). Useful as a shot list for restaurant scenes: front door with a bell, serving a table, register counter, notebook close-up, full dining room, abandoned booth.

### EXP-05-P-006: Helper task texts
- source: conversation "Corner Booth to Yale video pipeline", 2026-12-20
- topic: agent prompts
- stage: cross_stage
- scope: project_specific:corner-booth-pipeline
- authority: superseded
- behavior: observed
- confidence: high
- evidence: 13 of 14 task texts copied from the session record
- superseded_by: EXP-02-W-006

In originals/prompts/agents/. Best models for new tasks: 05_part1_reviewer (independent check) and 11_smooth_renderer (measure the fault, then fix it). The local video helper's text is left out because it contains a network address; its recipe is in EXP-05-W-006.
