# Design E = B's faces/clothes on A's bodies, arms, room and camera
Resume: `python shots.py F1,F2,F3 draft|final` (via ../gpu.sh, BRICK_GPU=1), `python crop1.py` (draft crops), `python ../crops.py . crops.jpg` (finals), `python charsheet.py out.png yaws IDs`.
Files: skill/scripts/figure_e.py (cast), hairshell.py (one-piece hair shell, cached in cache/), figure_b.py + texb (copied from B, unchanged), figure_sculpt.py (helpers, bending arm), room.py, props_a.py, shots.py.
- R1: shell hair, C-mitts, angled back wall, steel kitchen, F2 booth. Open: heads/hair domes too small, flared elbows, mushy curls, onion bao, walls too bright.
- R2: arms hang from square shoulders (rest()), overlapping locks, heads +9%, flatter pleated bao. Open: Grandpa/Leo hair brims, Nai Nai curls too fine, Grandpa right hand hidden by cup, Mom arm too hot.
- R3: big Nai Nai curls, tighter hair, landscape visible. Open: Grandpa F1 right hand floats (sleeve sunk in booth), hands not flat, Leo hair too tall/inky, F3 too bright.
- R4: Grandpa pulled clear of the booth so both sleeves show; bao rounder with small pinch; relaxed hairline; Leo lobes. Open: Leo F1 hands are bricks, Leo F2 elbow too high, Nai Nai far hand a slab, ceiling too high, Mom's arm hot (rotated downlight above it), tweed too orange.
- R5: tweed greyer, Mom's arm fixed, Leo holds the lid. Open: lowered ceiling cut the column, saw-tooth hairlines, mushy curls, Mom right shoulder shrugged.
- R6 (coordinator list + interim outside grades F1 6.5 F2 7.5 F3 7): new hair for Grandpa/Mom/Mei/Leo, 'flat' hand, thin cuffs, square hanging arms, knees lowered, F2 wall lit + beams + posters, brighter fill.
- R7: hands on table edge, Leo lobes back, lantern reflections off hair. Frozen in work/rev1 for the outside reviewer.
- R7 outside review: characters 5-7, frames 6/6/6 (see review.json). Hair handed to the hair specialists; from here E works on hands, brows, knit, bao, light, set.
- R8 (final, round limit): slab hands, thin cuffs, thicker brows/moustache, happy arc eyes, fine braid knit, bao pleats + pinch, DOF, lifted blacks, wall wash, tilted YALE, Mei's sleeve. Outside review: characters 5-7 (6-7 without hair), frames 6/6/7. NOT a pass (8 needed). Not changed after scoring.
- Open, in review order: hair (specialists' modules, plug in at Figure._h_<ID>, parent = self.hp, head size self.HB), one-arch hands for Leo F1, Mom's near arm, heads more turned (Nai Nai F2, Leo F2), F1/F2 background brighter, F3 wall patches, Mei higher and her hand off the A+.
- animtest.py: elbows 0..-125, head +-70, legs to sitting, all five; see work/anim.png.
- 2026-12-21 20:22: new hair plugged in through skill/scripts/newhair.py (backups *.bak_hair, before_hair/). Grandpa F1 head turn reduced, eyes 'half'. Frames frozen in ../check2.
- N_ch (characters pass, 6 rounds, round limit): hair_grey/hair.py rewritten (combed strands on a cap SDF; Nai Nai = rows of scallops with crescent rims), all sculpted hair decimated to 26% (quads -> triangles); per-character skin TONE and head ROUND, hair HAIR/LOW gradient by normal Z, new hand 'arch', new expression 'squint' (figure_b.EXPRS + texb faces). Tools: hp.py (CPU head close-ups), pair.py (large crops), r.sh (one final).
- Do NOT run texb.torsos(): it overwrites torso_GRANDPA.png and tweed.png with other versions than the ones in use; run texb.faces() only.
