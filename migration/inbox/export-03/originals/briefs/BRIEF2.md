# Round 2: designs D and E (2026-12-21). BRIEF.md rules still apply (own folder, gpu.sh, stills, NOTES.md, same F1-F3)
User's verdict: "Design B has pretty much the best design for the people too ... captures the faces the best ... B overall is
the best, but I think we should more try to match the Higgsfield original ... C's dumplings do look better ... giving me 2
more similar to these, but make it a lot better ... double check your own work, making sure that it looks similar to the
Higgsfield original."
So: B's faces and people are the base for BOTH designs; dumplings start from C (swarm/final_B/retry/skill/scripts/room.py
`bao`, `bao_plate`; copy, never edit there). The Higgsfield original is the yardstick.

## Check tool (use after EVERY round, and look at the result)
`PY L/crops.py <your dir> <your dir>/crops.jpg` puts each character's original crop above yours for the SAME frame region and
prints mean RGB and luma percentiles against the original. Overlay or flicker the two images to check position and size too.
B's own result: look4/B/crops.jpg. Study it first.

## Fix list from B vs original, biggest first
1. HAIR is the main giveaway. The original is ONE continuous smooth sculpted mass close to the skull, with broad shallow
   waves and soft grooves. B is separate ropes/sausages with deep dark gaps, and far too much volume.
   - Grandpa: smooth side-parted sweep, low crown, short neat side and nape. Pure soft white.
   - Nai Nai: compact cap of soft S-waves and rounded curl ends, lit silver-grey; forehead open; hair ends at the jaw.
   - Leo: rounded lobes on top as a soft low-contrast cluster, front edge a clean straight fringe ABOVE the brows, squared
     stepped block at the sides and back. Neutral charcoal black, not blue.
   - Mom: smooth side-swept sheet from a parting, tucked behind, LOW ROUND BUN visible at the back left in F3.
   - Mei: smooth cap with a few broad fringe points, two short chunky curved tails, yellow ties.
2. HANDS are 1.5-2x too big and mostly wrong. The original's are compact rounded mitts, about as wide as the cuff, slot
   mostly hidden: Grandpa F1 both hands lie flat on the table edge, backs up; Leo F1 one hand wraps the lid/top handle;
   Nai Nai F2 one low by the table corner, one behind the plate; Leo F2 the near hand holds the table corner; Mom F3
   both rest flat behind the plate. No open rings in mid-air, no jagged notches, no merged lumps.
3. SLEEVES: straight, thick, square-shouldered blocks with a soft elbow bend, hanging from the shoulder. No ballooning, no
   flared elbows, no creases or holes. Cuffs are thin, snug bands.
4. HEADS: slightly smaller and wider than tall in F1/F2, set lower on the shoulders. Match the turn: Grandpa F1 is almost
   profile with happy, nearly closed eyes; Nai Nai F2 looks right toward the plate; Leo F2 looks left at her, near three-quarter.
5. FACES: keep B's, but match scale and line weight. Brows and moustache are flatter, thinner and closer to the face (B's
   Grandpa brows are thick 3D slugs). Softer eye highlights. Nai Nai's stern mouth in F2. Mei's grin with a teeth line.
6. FRAMING: overlay on the original. Mom F3 is too far left; Nai Nai F3 too large; Leo F1 too low.
7. LIGHT: B is 10-15% too bright with flat backgrounds. Match the measured values per frame within about 5%: darker
   midtones, warm but not orange ceiling, soft falloff to dark corners, gentle contact shadows, slight depth-of-field blur
   on the background, matte plastic, no blue rim on black hair.
8. BAO: C's plump shape, but with the original's small twisted pleat peak instead of the button. Low satin sheen.
9. ROOM: dark beams across a cream tile ceiling, padded booth back visible behind people, landscape picture, red and cream
   scrolls, F2 kitchen with steel shelves, sauce bottles, white tiles and menu boards that are readable but not blown out.
10. PENNANT: slightly desaturated, darker navy; correct tilt and size per frame.

## Double-check before you hand back
- At least 4 rounds, at most 8. After each: crops.jpg, then list what a stranger would notice first, then fix that.
- For your last two rounds, spawn ONE fresh reviewer subagent that sees only crops.jpg, the originals and your F1-F3. Ask it for
  1-10 per character and per frame against the original, plus the most visible difference for each. Fix what it names.
- Report the reviewer's scores as given, not your own. Under 8 is not a pass, so say so plainly.
- Build continuous-mesh hair so it survives head turns. Keep build_room and the figures reusable for motion.
Deliver: F1.png F2.png F3.png (960x540, 32+ spp), compare.jpg, crops.jpg, chars.jpg, review.json, NOTES.md
