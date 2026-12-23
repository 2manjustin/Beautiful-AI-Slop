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
