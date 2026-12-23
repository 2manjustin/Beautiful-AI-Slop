# Specialist parts (2026-12-21). Read BRIEF.md rules and BRIEF2.md first; they still apply.
Designs D (look4/D) and E (look4/E) each have an owner agent at work. NEVER edit D/, E/, A/, B/, final_B/, engine_v3/ or another
specialist's folder. Work only in your own folder. Read theirs freely. All renders go through `bash ../gpu.sh`; keep test renders
small (crop to the head, 400-600 px, 16-24 spp) because five agents share one GPU. No downloads, no paid services, no
Higgsfield. Save notes to NOTES.md in your folder after every round, because a usage limit can cut you off at any time.

## Hair parts (hair_grey: GRANDPA + GRANDMA, hair_black: TEEN + MOM + GIRL)
Goal: sculpt each hairstyle ONCE, well enough that beside the original crop a stranger sees the same hairstyle, for use in both D and E.
- Start by zooming the full-HD originals in look4/target (all frames that show the character, several angles) and write down the
  actual shape: silhouette, parting, number and direction of the big waves, hairline, side and nape, depth of the grooves.
- Both D and E hair (sculpt.py SDF; hairshell.py) fail alike: blobby icing with drips, or a smooth helmet. The originals are in between:
  one mass whose surface is made of broad, overlapping swept locks with crisp-but-shallow creases that flow along the hair direction,
  ending in clean rounded tips at the hairline.
- Deliver `<folder>/hair.py` with `build(cid, head_dims, parent, mat=None) -> object`, with cached meshes. It must fit D's and E's
  heads (read both Figure classes for head size and origin), work from all angles, stay parented through head turns, not cover
  eyes or brows, and not clip the glasses. Include a small adapter example for each design in NOTES.md.
- Compare with your own strip: original crop | yours on D's head, same angle, lit like the frame. After each round list what still differs.
- 3 to 6 rounds. Then one fresh reviewer subagent scores each hairstyle 1-10 against the original crops; report its scores as given.
Deliver: hair.py, strip.jpg, turn.jpg (front, 3/4, side, back), NOTES.md

## Motion (folder M, a snapshot copy of D)
Goal: prove the D figures move like the user's clips, and get the scene code ready for whole episodes. Hair and stills belong to others.
- Study motion in the original video: swarm/../ref2/sample.mp4 (search for it if the path differs) around t=195-200 and t=209-214.
  Note mouth shapes, blink rate, head and body movement, easing, camera drift, tea stream.
- Build: talking mouths driven by the real audio of that segment, blinks, eased head turns, breathing and weight shift, small hand
  gestures without pops when the hand shape changes, a poured tea stream with rising steam, and gentle camera drift.
- Design the API so figure, hair and room modules can be swapped later (D or E may win), and so director.py can drive it. Write that
  plan down with what must change in director.py; do not edit the shared director.py.
- Output ONE test clip of about 5 s, 960x540, 24 fps, low samples plus denoise, with the original audio. Render in chunks under the
  gpu.sh time cap and give the lock up between chunks. Then extract frames, view them, and fix pops, jitter, clipping and mouth sync.
  Do not render anything longer: the user must approve this clip first.
Deliver: M/test.mp4, M/frames.jpg (contact sheet), M/NOTES.md with seconds per frame and an honest list of flaws
