# EP4 — "Party member recruited" (segments 40-43, 219.7-246.1 s)

## LESSONS
1. Stock `family_back_l/_c/_r` marks are too close for the ref-textured figures: two figures 1.1 apart overlap heads,
   and 2.2 apart still clip their arms. Seat pairs ~2.7 apart (custom marks `ep4_gpa_seat` / `ep4_leo_seat`).
2. Never turn the speaker more than ~10° off camera. The face decal reads only from the front, and a side view shows the
   plain block side of the head.
3. Grandpa's and Grandma's sculpted hair shows a lopsided white "foam" lump on one side (Grandpa's left) whenever the
   head turns that way. Keep their heads front-on or turned toward camera-left.
4. Camera `dir` far off-axis pushes the front-most character into the foreground bokeh, and if that is the speaker it
   fails. Keep the speaker in the focus plane (camera `angle` relative to the speaker, small values).
5. An off-centre camera on a 3-character standing group makes the nearest figure huge. Use `dir: 0` and `dist` about 1.15-1.3.
6. Screens: day emission 0.85 blooms out. Use about 0.16 with bold, dark text, and fstop about 0.6 for a readable insert.
7. Keep blurred white props (teapot) out of the frame centre-foreground: push them toward the characters (dy +0.45).
8. `cheer` arms read as blocky slabs and cover the hair of short figures (Grandma). Use `clap` (arms out) for her.
9. (QA review) Stock 150-deg sideways `cheer` on the ref figures detaches the arms (pivot on the flared sheet arm).
   Use the new engine `cheer` (forward-up V, attached at the shoulders); pull the camera back (dist 1.3) so raised
   hands are not cropped at the frame edges.
10. (QA review) Grandpa's side-hair lump is on HIS left: turning him toward camera-left (look < 0) shows a big lump; look
    +20..+25 balances the tufts. FIXED in engine: new pompadour hair is symmetric, so default look 12/14 is fine again.
11. (QA review) A white teapot in front of the focus plane turns into a blur blob: put props at dy ~0.9-1.0 (next to
    the characters) and tilt the camera down (aim_dz ~ -0.4) so the table reads.
12. (QA review) Board previews now show the HUD panels via swarm/splice/overlay.hud (review/mkboard.py rebuilds board).

## What matches
- All four beats: the Grandpa/Leo interview with teapot and cups, Nai Nai walking in with bao, the laptop
  SUBMIT insert, and Grandma + Leo + Mom cheering around the laptop.
- The look matches the HQ seg 34-39 clips: dark wood, red booths, lantern bokeh, YALE pennant, shallow DOF, near
  eye-line camera.
- Seg 40/41 put Grandpa on the left and Leo on the right, the same screen positions as HQ seg 38/39, which cut straight
  into seg 40 (the old LQ clip had them swapped).

## What doesn't (yet)
- The faces are flat printed decals, softer than the Seedance faces, and the hair sculpts are lumpy compared with the
  ref sheets. These are shared-engine limits (figure_ref / hair).
- Raised `cheer` arms are box-shaped with C-claw hands seen from below (seg 43).
- Seg 43 confetti (original ~243.5 s on) is not in the still; for phase 2 use `fx: confetti` delayed, or an overlay.
  The director spawns it at t=0, so it needs a delay option, an engine change.
- The "That's my boy!" speaker can't be identified from the original. It is assigned to MOM in the JSON. Change it if the
  audio says it is Grandpa (off-screen).

## Engine fix requests (shared engine, not edited)
- figure_ref hair for GRANDPA/GRANDMA: make it symmetric/clean on the side (lump on Grandpa's left).
- director: `fx_at` (start time) for confetti; optional `focus` target so DOF can sit on a chosen character.
- director check(): allow props added by a set module's extra_props (PROPS whitelist blocks them). I worked around
  it by attaching the screen and keyboard to the stock `laptop` prototype.

## Files
- episodes: swarm/D/skill/episodes/vid_EP4.json; set: swarm/D/skill/scripts/set_ep4.py (marks + laptop screen/keyboard)
- timing: swarm/EP4/out/timing.json (durations = segment lengths, line times from the burned subtitles)

## QA review (independent, 2026-12-21)
Final scores: seg40 7, seg41 7, seg42 8.5, seg43 8 (details in review.json; attempts + zooms in review/).
Seg 40/41 cannot reach 8 by staging: GRANDPA's hair sculpt (figure_ref/hair, shared engine) is a flat white cap instead
of the ref sheet's swept-up side-parted quiff. Engine fix needed: re-sculpt GRANDPA hair to the hero.png silhouette
(volume on top-front sweeping to his right, short sides, no lump on his left).

UPDATE: engine GRANDPA hair re-sculpted (pompadour). Seg 40/41 re-rendered, both now 8. Remaining nice-to-have: strand grooves + rightward sweep on the hair sculpt.
