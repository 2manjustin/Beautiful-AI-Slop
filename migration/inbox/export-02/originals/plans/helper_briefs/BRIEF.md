# Look rebuild: three designs, one target (2026-12-21)
The user, about our Blender version of their own Higgsfield video: "I want to look as close as possible as the higgsfield
video i have created in the past. Replicate it as much as you can from the background, character, voices, literally
everything", then "Just rebuild everything ... make 3 different samples for 3 different designs that you think look the
best and take the best part of each character too". An earlier round was rejected with "it doesnt look that different".
Small tweaks fail. The before/after difference must be obvious at thumbnail size.

L = C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4
PY = C:/Users/<user>/.cache/brick-sitcom/venv/Scripts/python.exe   (bpy 5.3.1, PIL, numpy)
Originals (full HD frames): L/target/t*.png; overview L/hq/sheet.jpg. Whole video: ../../ref2/sample.mp4 from L.
Character refs: C:/Users/<user>/OneDrive/Desktop/AI slop for claude/src_extract/brick-sitcom-studio/characters/<ID>/refs/
(turnaround.png and actions.png hold crops from the originals: they are the truth for hair, hands and light).

## Every design recreates the SAME three original frames, 960x540
- F1 = target/t197.5.png: Grandpa seated left, Leo standing right pouring from a big white teapot; pennant on wood column.
- F2 = target/t211.png: Nai Nai left, Grandpa centre behind the bao plate, Leo right; open kitchen + lit menu boards.
- F3 = target/t44.5.png: Mom left, Mei centre holding the test up, Nai Nai right; curved red booth, light table, 3 bao plates.
Match each frame's camera (position, height, focal length, crop, figure size in frame), poses and gaze first, then detail.

## The room must be rebuilt from scratch (the old one is a dark brown plank box: do not reuse build_restaurant)
Warm tan plaster walls above dark-wood wainscot and rail; low cream tiled ceiling; broad red-brown wood column carrying the
navy pennant (white YALE, shield-and-book crest, white edge strip with ties); round pleated paper lanterns that GLOW
orange-red with gold caps and long gold fringe, several at different depths; ink-landscape pictures and vertical red and
cream scrolls; curved, softly padded matte-leather red booths; light-tan table tops with rounded corners; black-and-cream
check floor; open kitchen with white tiles, steel hood, red awning, lit red-and-white menu boards, small background cook.
Bao are pleated dumplings, never plain balls.

## Characters
Peach skin under near-neutral light (ours was orange-brown). Big heads, thick blocky arms as wide as in the refs, soft
bevels, soft satin plastic. Hair is chunky, swept and MATTE: Leo big lobes and squared sideburns, Mom side-swept with a low
side bun, Nai Nai full silver waves, Grandpa swept-back white, Mei two pigtails with yellow ties and fringe. Heads turn
toward whoever they are talking to; nobody stares at the camera unless the original does. Open C-hands really grip props.
D/skill's new `_claw` hands, box-projected knit/tweed sleeves and gold/white/gold cuff are approved: keep or beat them.

## Rules
- Work only in your own folder. Never edit swarm/D, swarm/engine_v3, swarm/final*, or another design's folder.
- Every render goes through `bash L/gpu.sh <cmd>` (one GPU job at a time, 7 min cap). Set BRICK_GPU=1. Stills only.
  Draft at 480x270 / 16 spp; use 960x540 only to judge. Do modelling and compares between renders, not holding the lock.
- Keep it renderable: under about 15 s per 1920x1080 frame at 24 spp, and geometry must survive animation (heads turn).
- Expose reusable functions, not one-off scenes: room.py `build_room(E)`, figures via the existing rig interface
  (hips, torso, head, arms, elbows, props, faces) so director.py can animate them later.
- No Higgsfield or any paid service, no downloads, no deletes outside your folder.
- Append to NOTES.md after every round. A usage limit may cut you off, so your files must always be resumable.
- After each round, build compare.jpg (original above, yours below, for F1-F3) and LOOK at it. List the three biggest visible
  differences and fix those next. Stop at 6 rounds, or when nothing big is left.
- Do not score yourself generously: earlier self-scores of 8 were really 6. Report what still differs.
## Deliver in your folder: F1.png F2.png F3.png, compare.jpg, chars.jpg (each character close up, 5 across), NOTES.md
