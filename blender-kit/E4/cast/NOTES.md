# Episode 4 cast (cast_ep4.py)
Import AFTER studio_build.kits() (or call C4.hook() again once move_kit is loaded). Works on the S5 scripts; `kit/` here is only my private copy for tests.
Always build with C4.make(name) / C4.baby(): cast_kit.make() gives the body but not the right face painter.
- People: dad4, mum4 (Booth Two), angry1 (whiny), angry2 (health inspector), angry3 (review phone), clapper. f.show("scroll" | "shouting" | "angry" | any mood).
- C4.feed_phone("dad4"/"mum4"), C4.review_phone(); C4.slow_clap(f, open=0..1). Read pose: dad side="L", mum side="R", else their elbows meet.
- C4.baby(), C4.highchair(pos, rot), C4.sit_baby(b, ch), C4.scream(b), C4.buzz(b, phase, amount), C4.hold_out(leo, b), C4.fly(b, pos, spin, far=False).
- Flight: full scream, limbs stiff (user's choice, 2026-12-22). far=True = bigger mouth and eyes for when the baby is tiny; swap during a spin or behind a cloud, it is a visible change up close.
- Taking the baby out: slide <chair>_tray forward (y -.55) before lifting, the toes sit under the tray.
Weak points: see the report; phones hide part of the parents' mouths, bib star is mostly behind the tray, clap and scoop not animated.
Tests: test.py (scenes), test_faces.py (painter), test_planes.py (flicker), sheet.py. polite.sh waits for Episode 3.

## Corrections 2026-12-22
- Review phone reads "One-star Yelp review!" as in the script: plain text, no logo, navy and amber instead of red.
- hold_out(): straight arms (elbow bend 9 degrees), 1.0 unit of clear air between Leo's chest and the baby's back, hands on hips and shoes; overlap with the baby 0.004 at most (was 0.035). It returns these numbers on every call.
- The empty air is only clearly visible from the side (rot 90). At three-quarter (rot 55) the near arm covers most of it; nearly front (rot 20) the baby also covers half of Leo's face. Film the walk side-on or close to it.

## Review round 2, 2026-12-22 (sheet: EP4_cast_sheet2.jpg)
- High chair: tray plate and rim are one closed moulded mesh (_tray); chair a little wider. tray_down(ch, t) opens it for the scoop.
- hold_out(): the lifted sleeve becomes a plain square block (shape key "lifted", only on figures that went through lifted_shoulders, only above 30 degrees of lift), hands sit .07 further out of the cuffs. legs_home(leo) puts hands and legs back. "lifted" and the sleeve hook are driven: bake them like the elbow key before rendering.
- C4.baby() starts screaming.
- Leo faces, C4.show(leo, ...): twitch, twitch_hard, serene, for_yale. The motion painter knows them too (hook()).
- Leo poses: study(leo, book, table), close_book(leo, book, table, t), scoop(leo, baby, chair, lift), door_kick(leo, baby, t) (returns "sole" = point that touches the door), punt(leo, baby, "ready"|"drop"|"contact"|"follow"). All are key poses, no in-betweens yet.
- physics_book(name, loc, rot, shut, s), book_shut(b, t). Turn it 180 in front of somebody who faces -Y (study does it).
- Mom: lean_out(mom, edge, side, target); "R" = right in the picture when she faces the camera. Grandpa: tea_slide(gp, cup, table, to, t, start, rest=False if Leo's hand is near), nod(gp, t). Cup about 1.9-2.1 units in front of his middle; nearer than that his sleeve goes about .1-.2 into his chest. Good place in clip 9: pos (2.95, 1.35), rot -42.
- Skin: Customer 1 #DEAE93, baby #EEBDA4 (were porcelain). stage2.py VIEW builds real-room tests, skin2.py VIEW measures exact skin pixels, LF=.86 scales the people light.
- Light: PL.rig(S, "booth_four") at full strength puts even Leo at .80-.86 in close and side shots. Factors that kept Leo at or under .79: close-up .92, scoop and clip 9 .86, side-on carry .62.

## Review round 3
Sheet: `EP4_cast_sheet3.jpg` (`sheet3.py`). Values below are stage units / picture levels.
- **Scoop** `scoop(f, b, ch, t)`: `REACH` 0, `GRIP` 1, `LIFTED` 2, any t between. `open_chair(ch)` hangs the tray and folds the armrests down: do it BEFORE the shot. Arms, legs and body never in the chair at 21 steps of the path (nearest .12). At the grip the palms press up to about .1 into the toy's upper arms / cheeks, hidden behind the hand. From GRIP the toy is lifted .92; use the lifted pose as start of `hold_out`; that join is not tested. Room camera (4.0,-7.0,3.9) -> (8.0,.7,2.85) lens 36. In REACH Leo's near forearm hides the toy's face from there; keep it short or film side-on.
- **Punt drop**: hands open, higher; toy 1.18 below the hold; nearest hand to toy .77.
- **Mom** `lean_out(..., tilt=38, hide=-.14)`: the whole body tips, so there is no gap at the hem.
- **for_yale**: paint unchanged. The far right place in the `faces2` test light makes any face pale (the normal face too). Dark in the 2nd place and in the room.
- New Leo faces: `snap` (same picture as for_yale, for the clip 3 line), `disbelief`, `satisfied` (clip 8), `uhoh`. Own people: `stunned`.
- **Clip 3 / 8** `hands_up(f)`; places in `stage2.py clip3|clip8`. Customer 1 points to Booth Two. Foreground tables, chairs and cups are hidden there, otherwise a cup hangs in the air. People light .82.
- **Clip 1** `read_up(f, book, table)`: cover readable (view clip1c); `clip1` = book flat with cup.
- **Clip 9**: Leo .35 to the left, rot 4; Grandpa (3.22,.12) rot -64, cup 2.08 in front of him; gap .43.
- **Customer 1** skin `#D1A389`: p95 .77 at people light .92.
