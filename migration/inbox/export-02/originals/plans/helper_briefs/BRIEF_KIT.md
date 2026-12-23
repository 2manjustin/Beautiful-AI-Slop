# NEW GOAL (replaces BRIEF_STAGE.md): a reusable studio, not one video

The user is writing NEW scripts. They do not want the old compilation re-staged. They want imaging and processing that works for ANY video and can be
built upon: characters, set, props, cameras, light, motion and a render pipeline that take a script as input. The old video is now only the QUALITY AND
STYLE REFERENCE (F1, F2, F3 originals in $L/target; $L/N/pairs.jpg). Nothing in the kit may depend on its story, lines, timings or segment numbers.

L=/c/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4 ; P=/c/Users/<user>/.cache/brick-sitcom/venv/Scripts/python.exe (bpy 5.3.1)

## Shared interface (so the parts fit together; the lead merges them)
World: 1 unit as in N; floor z=0; angles in degrees; a figure faces -Y at rot 0. All builders are plain functions, deterministic, safe to call for any shot.
- set_kit.py     restaurant(mood="evening"|"day"|"night", focus=None) -> S. S["marks"][name] = dict(pos, rot, seated) for named places
                 (booth seats, table sides, counter, kitchen window, door, aisle, wall with pennant). S["tables"], S["lanterns"], S["screens"].
- cast_kit.py    make(id, outfit=None) for the existing cast plus extras; custom(spec) builds a NEW character from a plain dict
                 (hair style and colour, skin, brows, facial hair, glasses, hat, clothes, colours, height).
- act_kit.py     place(f, mark), look_at(f, target), pose(f, name), hold(f, prop, hand), expr(f, name); every pose works on any figure at any mark.
- move_kit.py    talk(f, wav or word timings, t0), gesture(f, name, t0, t1), walk(f, from_mark, to_mark, t0, t1), blink/idle(f), everything baked to keys.
- props_kit.py   get(name, **options) -> object, with grip points for hands; screens, papers and signs take any text or picture.
- cam_kit.py     shot(kind, subjects, side, S) for kind in wide, two_shot, over_shoulder, medium, close_up, insert, plus move=none|push|pan;
                 light(S, subjects, mood) that keeps the F1-F3 look on faces from any angle.
- studio.py      reads story.json (scenes, cast, lines, actions, shots) -> .blend per shot -> render farm (PC + MacBook) -> finishing -> video.

## Rules
- Keep working only in your own existing folder; put the kit files there. Leave what you already made for the old scenes, but stop extending it.
  Take over anything reusable. Never touch other helpers' folders or N, N2, N_bg, N_ch, E, D, M.
- figure_e.py, hands and hair are being improved in N2 and will be dropped in later: use only public handles, don't restyle them.
- Judge quality against F1-F3 side by side: same materials, light and finish. Be strict (8 = accepted as the same show).
- Test generality: use at least 5 varied, invented set-ups (different characters, seats, cameras), not the old scenes.
- Pictures packable; no Python handlers or drivers at render time; no two surfaces in one plane; about 16 lights; light meshes; no real brand logos.
- No downloads, no paid services, delete nothing you didn't create. No sub-agents.

## Rendering
MacBook first: `bash $L/still_mac.sh scene.blend out.png 32 960x540` (packed .blend), then grade_a.grade(). PC when needed: `BRICK_GPU=1 bash $L/gpu.sh $P ...`.
Never bypass or remove a lock. Commands under about a minute; drafts at 480x270 with 12 samples.

## Report (under 400 words)
Files, exact functions with their options, a contact sheet of varied tests, honest scores, known limits, changes needed in shared files. At most 5 rounds.

## QUALITY FLOOR, set by the user (2026-12-21): applies to everybody, every render
The user picked one picture and asked for that quality "throughout all rendering", double-checked, matching it or better:
"C:/Users/<user>/OneDrive/Desktop/AI slop for claude/quality_benchmark/user_benchmark.jpg" (top row = original, bottom row = the MINIMUM). floor_F1-3.png are the
bottom frames, original_F1-3.png the target. Never edit that folder.
- Before you call anything finished, put it beside floor_F1-3 and check: warm light and soft shadows, lantern glow, wood, leather, knit and tweed texture,
  clean face prints, soft glossy hair, depth of field, no noise. If any of these is worse than the floor in any camera, mood or pose, it is not done.
- Changes are welcome when they move towards the original row, never away from it. Faster or simpler versions that look worse are rejected.
- Background extras and distant objects may be lighter only where the camera cannot see the difference.
- State in your report, per test picture: above, equal to or below the floor.
- Approved final render setting: layered method at 32 samples (locked camera). Checked on F1-F3 against a 256-sample reference: error .78-.86 of 255, against .73-.79 for a full 48-sample render. Never go below it for finished video; 16 samples is for drafts only.

## THE USER'S REAL SCRIPTS (2026-12-21): use these for tests instead of invented ones
"C:/Users/<user>/OneDrive/Desktop/AI slop for claude/story_research/": read STORY_RULES.md and scripts/*.txt. The rest is reference data, only if needed.
- Vertical 9:16 (1080x1920) is the main format, framed for vertical from the start. 16:9 stays supported.
- None of the three scripts plays in the restaurant. Same brick look, light quality and finish in the new places; keep to the quality floor.
- First production test: the first 7 seconds of The Last Dryer, then all of its stills. Follow the script's beats, timing and lines exactly.
- Everything stays general: a laundry room, a timer or a character like Nia is one more entry in the kit, not special code.
