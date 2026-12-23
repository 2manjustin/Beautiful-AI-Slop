# Staging brief: put every scene of the video into the new look (stills first)

Root (Git Bash): L=/c/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4
Python: P=/c/Users/<user>/.cache/brick-sitcom/venv/Scripts/python.exe (bpy 5.3.1). You work alone: no sub-agents.

## Goal
For each of YOUR segments, one approved-quality still per camera angle, built in the new look: same restaurant, light, colours and
characters as the finished frames F1, F2 and F3 ($L/N/pairs.jpg: original left, ours right). Later the same stage functions get animated.
- Segments that were already high quality (Higgsfield: 1-9, 34-39, 48): match the original frame closely in camera, set, light, pose, expression.
- Segments in the older simple look (11-32, 40-43, 45-47, 49-50): keep the story, cast, action, props and rough framing, but build them as if they had
  been shot in the high-quality restaurant of F1-F3. Do NOT copy the simple look (plain yellow walls, flat red benches, ball hair).
- Subtitles and game HUD boxes are put on later: leave them out, but keep faces clear of the HUD area seen in the original.
- Navy title cards stay as they are. Not your job.
The user's priorities: likeness of characters (hair, hands, faces) first, then set and light. Signs read YALE. No visible quality loss for speed.

## Material
- Frames of every segment at 12%, 50% and 88%: $L/segs/sNNa.png, sNNm.png, sNNz.png (NN = segment). Overview: $L/segs/sheet0.jpg, sheet1.jpg.
  More frames: ffmpeg -ss T -i C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/ref2/sample.mp4. Look for camera changes INSIDE a segment.
- Older staging notes (beats, props, lessons): scratchpad/swarm/EP1..EP5, EP4hq, EP5hq (NOTES.md). Their engine is the old look; use them for story only.
- New look: $L/N. shots.py (class Cam places things by target pixel; pose, hold, rest), skill/scripts/figure_e.py (cast), room.py (set;
  build_room(backdrop=(C, name)) lays out walls, ceiling, posters from tex/backdrop.json), props_a.py, grade_a.py. Read N_bg's bgw notes if you need to know how a backdrop entry is made.

## Rules
- Work only in your own folder: `cp -r $L/N $L/<YOUR FOLDER>` first. Never touch N, N2, N_mo, N_bg, N_ch, E, D, M or other helpers' folders.
- Character helpers are still improving hands, hair and sleeves in N2 and their files will replace yours. So do NOT restyle figure_e.py, hair or hands.
  Put everything new in NEW files: stage_<X>.py (one function per angle, named S<segment><letter>, same form as shots.F1: build, light, return C),
  props_<X>.py, cast_<X>.py (extra characters), and backdrop entries in backdrop_<X>.json. If a shared file truly needs a change, keep it tiny and report it exactly.
- Reuse a layout wherever the camera angle is the same.
- Pictures must be packable; no drivers or handlers that need Python at render time; no two surfaces in the same plane (two different graphics cards render this).
- Few lights (F1-F3 use 16-17), no huge meshes. Lights must be needed.
- No downloads, no paid services, delete nothing you didn't create.

## Rendering: two stations, both shared, both locked
- MacBook (use this first): save a packed .blend, then `bash $L/still_mac.sh scene.blend out.png 32 960x540`, then grade_a.grade(out.png, final.png).
- PC: `BRICK_GPU=1 bash $L/gpu.sh $P script.py ...` (7 minute cap). Other helpers and the lead need it, so only when the Mac is not reachable.
Never bypass a lock, remove a lock or stop someone else's process. Edit several angles, then render them; keep each command under about a minute.
Drafts at 480x270 with 12 samples are fine.

## Check and report
Judge by looking at original-beside-ours pictures, strictly: 8 = a viewer accepts it as the same show; in-house grades have run about 1.5 too high.
At most 4 rounds per angle. Priority: all angles at a solid 6-7 before polishing one.
Report under 500 words: files made, function name per segment and angle, camera locked or moving per segment (with what moves), honest score per angle with what is still off,
exact changes to shared files, things that need another helper, and a side-by-side sheet <YOUR FOLDER>/sheet.jpg (original left, ours right).
