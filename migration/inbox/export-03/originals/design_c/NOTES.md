# Design C (hybrid) - 6 of 6 rounds used
Files: skill/scripts/room.py (build_room(E), set_zone, bao_plate, teapot, cup, test_sheet), hair_locks.py (all 5 family members), figure_ref.py (your hands/knit/cuffs merged + peach skin + clean brows), frames.py (F1-F3 poses, reach() arm solver, cast-only sun light).
Run: BRICK_RES=960x540 BRICK_SAMPLES=24 bash go.sh TAG F1,F2,F3,chars
Speed: F1 at 1920x1080, 24 spp = 11.7 s including post (limit 15 s). F2/F3 not timed at 1080p.
Pennant, scrolls and burger board textures are cropped from the user's own frames (tex/). The other two menu boards and the ink picture are drawn by me.
## Rounds
c1 room + poses. c2 peach skin, white hair, framing. c3 fused hair, clean brows. c4 solid hair, rounder hands, lower teapot. c5 redder lanterns/booth (lock normals flipped: did NOT close the hair gaps). c6 gaps filled with an extra front lock, tea pours.
## Strict self-grade against the originals
F1 6.5, F2 6.5, F3 6. Room 7.5. Leo 7, Grandpa 7, Nai Nai 6.5, Mei 6.5, Mom 6. None reaches 8.
## Three biggest remaining differences
1. Arms/hands: blocky two-box arms with visible elbow seams, splayed forearms; originals are one smooth thick arm with hands resting on the table.
2. Hair: Mom's bun is not visible from the front and her sides hang instead of sweeping back; Nai Nai's curls are soft lumps, not crisp waves; small gap left in Mei's parting.
3. Light: ours is flatter and more orange; originals have darker corners, softer falloff and more plastic sheen.
Also: Grandpa has no closed-eye face, so F1 has open eyes; Nai Nai's forehead edge and printed marks inside her glasses need cleaning; F2 pennant should sit behind Leo's hair.
NOT tested: animation (stills only).
