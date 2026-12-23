# DESIGN B notes (reference projection)
Files: skill/scripts/{texb,figure_b,props_b,room,lookdev}.py, textures skill/assets/texb (made by `texb.py`), `bash r.sh W SPP F1 F2 F3` renders to w/ and rebuilds compare.jpg; w/stats.py compares colours.
- R1: new room, 5 figures, props, cameras solved from the originals. ~3 s per 480p draft.
- R2: mitt hands, pennant shear, seat heights, brighter light. Open: orange cast, cuffs facing camera, chain-like Nai Nai curls, knees through table in F3.
- R3: skin/colour neutralised, Figure.place() lines up forearm, cuff and hand, Nai Nai waves replace curls.
- R4: brighter key, grip hand. Open: mitt crease, hair brown.
- R5: neutral black hair, Leo fringe roll, bao pleats, plaster and knit colours.
- R6: lanterns orange, longer tea stream, mitt rebuilt from grip profile.
- R7 (one over the 6-round cap): Mom moved left, Leo raised, awning darker. STOPPED. F1-3.png are 960x540 / 32 spp.
- Checks: turn.jpg (yaw 90/180/-60), motion.jpg (elbow 0/45/90/125, head 0/35/70/-70; `motion.py w sweep`), `motion.py w time`: 9.4-10.2 s render per 1920x1080 24 spp frame, ~6 s scene build extra per process.
- Open: Grandpa mitts cracked/flat in F1, sleeves flare at shoulder/elbow, crease artefact on Leo's left sleeve, Mom's bun not visible in F3 and she is cropped left, F3 ~18% too bright, TEEN L reach short .13 in F1, talking faces and director.py untested.

# DESIGN D (from B). sculpt.py = one-piece hair + hands (SDF -> surface nets, cached in assets/sculpt); w/fit.py solves figure placement from pixel features.
- D-R1: shell hair, mitt hands, solved cameras/positions. Open: hands too big, cuffs, too bright.
- D-R2: skull depth 1.09 -> .94, tapered forearms, smaller hands, light closer. Open: holes in resting hands, Nai Nai curls too soft, table F3 too small, tweed too light.
- D-R3: closed resting mitt, two-sided elbow blend (no folds), bigger F3 table, tweed/lanterns/colour. Open: Grandpa side hair ragged, Nai Nai gaps, Leo mouth hidden, F1 table not wood, Mom skin dark.
- D-R4: arms hang + rest at table height, wood F1 table, Leo mouth clear, smooth Grandpa side. Open: Grandpa side hair drips, Nai Nai curls shallow, F3 right wall bright.
- D-R5: trimmed side hair, deeper curls, shorter bao crowns, more steam. Open: Grandpa side still ragged, Nai Nai needs smaller crisper curls, kitchen dark, shelf hidden.
- D-R6: finer curls, brighter kitchen, cook raised. Reviewer run was cut by usage limit (no scores). Coordinator's interim grade: 7 / 7 / 7.5.
- D-R7: Grandpa hair = smooth shell + combed field + side part; Nai Nai = round cap with scallop rows; lid/knob visible with two separate hands; slimmer square sleeves; hands x.78-.98; cooler black hair; more fill. Next: fresh reviewer.
- D-R8a: reviewer scores for R7 in w/review_r7.json (6/6/6). Hair handed to look4/hair_grey + hair_black, do not edit hair here. Open C hands with notch, square corners, softer tweed, lanterns re-placed per shot, kitchen shelf/bottles/cook visible, Leo F2 head turned back. (d9.py was dropped unused.)
- D-R8b: 640px draft. Tweed sleeves overshot to grey (gain .95,1.18,1.85), needs midpoint; elbows still bulge.
- D-R8: 960/32 finals saved (w/r8). Tight elbow blend, tweed mid-brown, flatter mitts, smaller C hands.
- D-R9: exposure down in F2/F3, Mom cap sleeves, bottles red/yellow; sweep + timing + final reviewer next.
- D FINAL = R9. Reviewer 6/6/6 frames, characters 5-7 (review.json): NOT a pass (<8). Sweep in motion.jpg, timing 9.4-12.5 s/frame 1080p 24spp. Old B turn.jpg removed.
- HAIR PLUG-IN: skill/scripts/figure_b.py, replace the hair `_shell(...)` calls: GRANDPA l.309, GRANDMA l.313, TEEN l.307, MOM l.320, GIRL l.322-325 (cap+ties+tails). Keep GP_tash/GP_brow and Nai Nai's glasses/brows. parent = hp.
  head_dims ORDER DIFFERS: hair_grey build(cid,(hw,hd,hh),hp); hair_black build(cid,(hw,hh,hd),hp). Both files are named hair.py: load with importlib under two names. Don't apply the _shell y-scale on top.
- Next (non-hair): Mom near forearm slimmer/angled; Nai Nai F2 far hand; Grandpa F2 cuffs to table; torso tweed finer; teapot smaller; F3 table wider; Mei -10%; apron crimson.
- 2026-12-21 20:22: new hair plugged in through skill/scripts/newhair.py (backups *.bak_hair, before_hair/). Grandpa F1 head turn reduced, eyes 'half'. Frames frozen in ../check2.
