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
