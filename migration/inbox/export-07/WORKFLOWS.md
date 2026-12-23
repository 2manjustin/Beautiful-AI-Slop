# Workflows: EXP-07

"L123" is the line number in the session transcript. Script paths starting with `leos-quest/` mean `migration/inbox/local-environment/originals/older/leos-quest/`.

### EXP-07-W-001: From script to checked clip
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: render order
- stage: cross_stage
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L382 to L455 and L665 to L717
- limitations: a contact sheet does not show motion errors; `-frames:v 1` was added in this export
- related_files: EXP-07-F-003, EXP-07-F-004

1. Render four test stills at the key moments, 16 samples, and join them into one picture.
2. Fix what is visible, then repeat with fewer stills at final quality.
3. Render all frames in the background to numbered PNG files, not straight to video.
4. While that runs, write the assembly step.
5. Test the assembly on a few times with `PREVIEW=1.5,10.5`, before making the full video. This caught the card over the face without rendering 3D again.
6. Build the MP4 (H.264, CRF 18, yuv420p, faststart), check it with ffprobe and view one frame per second as a contact sheet:

```bash
ffmpeg -i clip.mp4 -vf "fps=1,scale=216:384,tile=10x2" -frames:v 1 sheet.jpg
```

For the current show, the user's later rules on sample approval and frame grading come on top (exports 02 to 04).

### EXP-07-W-002: Save one character out of a scene
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: character export
- stage: character_design
- scope: reusable_creative
- authority: implemented_verified
- behavior: observed
- confidence: high
- evidence: L525 to L538; checked again for this export by opening copies of both saves
- related_files: EXP-07-F-005, EXP-07-F-007

`leos-quest/export_leo.py` runs after the scene script in the same Blender call:

1. Collect the character root, all its children and the arm targets.
2. Remove animation; set neutral pose and default face; keep the other faces hidden.
3. Delete everything else, put the character in its own collection, purge unused data.
4. Write the control guide into the file as a text block.
5. Add a preview camera and lights in a separate collection.
6. Save, render a preview, then reopen the file in a new Blender process and check object count, leftover animation, visible faces, constraints and missing images.

Step 6 is the part worth copying for every reusable character.

### EXP-07-W-003: Rebuild Part 1
- source: conversation "Open Skydive video creation", 2026-12-21
- topic: render commands
- stage: generation
- scope: project_specific:leos-quest
- authority: implemented_verified, superseded
- behavior: observed
- confidence: high
- evidence: all steps ran at L262, L350, L455, L525 and L701
- superseded_by: LOC-W-001
- dependencies: Blender 5.3, Python 3.12, Pillow, NumPy, FFmpeg
- limitations: not run again for this export

Copy the folder `migration/inbox/local-environment/originals/older/leos-quest/` somewhere writable, open PowerShell there, then:

```powershell
python assets.py
$b = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
& $b -b --factory-startup --python scene3d.py -- --stills 1.5,10.5 --samples 16
& $b -b --factory-startup --python scene3d.py -- --anim --samples 48
python composite3d.py leos_quest_part1_3d.mp4
```

`render.py` must be in the same folder: `assets.py` and `composite3d.py` import it.
