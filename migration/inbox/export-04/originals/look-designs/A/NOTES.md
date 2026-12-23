# Design A (sculpted geometry) - notes
Resume: `python shots.py F1,F2,F3 draft|final` (via ../gpu.sh, BRICK_GPU=1), `python compare.py [draft]`, `python charsheet.py out.png yaws IDs`.
Files: make_tex.py -> tex/ ; skill/scripts/figure_sculpt.py (cast), room.py (set), props_a.py (props); grade_a.py (post); shots.py (cameras, poses, IK).
- Round 0: textures, sculpted cast, room, props written.
- Round 1: first drafts of all 3 frames; camera match good, key too hot/orange, heads under-turned.
- Round 2: skin/wall/table colours moved to the measured target values, figures pushed back to target size, Leo hair blob.
- Round 3: locks voxel-fused, table heights solved per frame, rest()/grip() arm poses. Left: palms face up (curl sign), bao crowns flat, F2 heads too big, Mom's hair holes, walls too yellow.
- Round 4: hands palm-down, pinched pleated bao, F3 table raised so hands sit behind plates, colours within ~15 of target. Left: Grandpa side hair too long, Leo F2 body turn, plates too deep, Nai Nai crown too smooth.
- Round 5: Grandpa side hair shortened, Leo side-on in F2, flat plates, larger F3 table, curls on Nai Nai's crown (too noodly), stronger ceiling grid.
- Round 6: soft fused curls on Nai Nai, less lantern spill, more fill, Leo's fringe raised, booth arm shortened in F3. Then a defect-only pass: scalp gaps under Mom's and Mei's fringes filled.
- Tests: 1920x1080 / 24 spp F2 = 11.0 s render (+3 s build). animtest.py keyframes elbows 0..-125, shoulders, head +-70, legs to sitting -> work/anim.png, no gaps.
- Stopped at 6 rounds. Known gaps: Nai Nai's curls read lumpy, Leo's brows mostly under the fringe, Grandpa side hair shaggier than the original, less visible ceiling/kitchen depth.
