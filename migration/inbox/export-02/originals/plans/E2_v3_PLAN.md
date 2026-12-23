# Episode 2 V3 "The Ten-Minute Timer": shot plan (24 fps, 1080x1920). Script: ../../../../story_research/V2_BRIEF.md
Lengths are ESTIMATES until the voices are measured (timing.json here, written by the sound helper). Build so that a length can change without re-animating.
Base: figures, room and look "beauty" from E2_v2 release builds (motion/work_05, work_beauty). Same cast, same room, same laptop stickers (0.5%). Never edit E2_v2 files or BEAUTY/*.py used there: copy.

| Shot | Frames | Picture | Base | Builder |
|---|---|---|---|---|
| s1 | 36 | Extreme close-up laptop screen `YALE ESSAY: 642/650 WORDS`, blinking cursor. About f10 the dripping yellow sponge slaps down beside the trackpad, squashes, droplets fly. Must work as a still at f1-12 | new | ae88573dd34199c55 (+ props) |
| s2 | 36 | Whip-pan up to Mom towering at the table, dead-eyed. "Dishes. Now." low camera | old 4 | aa29025f90eb699ce |
| s3 | 60 | Tight on Leo's hands: takes the red timer, twists hard to 10:00, slams it between sponge and laptop. Leo's face partly in the picture for "Ten minutes. Eight words left." | new, old 2 | a3bc0c67dad62b83f |
| s4a | 36 | Wide: Mom nods, turns, walks to the counter; Leo typing, timer ticking on the table | old 2b, 1 | aa29025f90eb699ce |
| s4b | 20 | Hard cut, close: timer `09:15` beside the laptop, two words appear (`644/650`) | s1 set | ae88573dd34199c55 |
| s4c | 64 | Mom's head POPS up behind the divider next to Leo's ear. "So… you're not doing the dishes?" Leo freezes | old 3 (1st half) | aa29025f90eb699ce |
| s5a | 100 | Two-shot: Leo silently points down at the timer `09:10`. Mom hands on hips, eyes narrow. "Am I annoying? Be honest. I work twelve hours," | old 4 | aa29025f90eb699ce |
| s5b | 40 | Grandpa at the next booth slowly raises the teacup until it hides his face, slurp. Mom's voice goes on: "I ask one tiny thing—" | old 5 | a1d42fb6898146677 |
| s5c | 64 | Close on Mom, rising: "and you set a timer on your own mother?" | old 4 | aa29025f90eb699ce |
| s6 | 132 | REHOOK, close on Leo: turns the timer round to face Mom (towards camera side), taps `08:55`, "Eight minutes fifty-five. Then I'm all yours.", types furiously. Slow push-in | old 2 | a3bc0c67dad62b83f |
| s7a | 24 | Screen: words run to `650/650 WORDS - SAVED`, flash | s1 set | ae88573dd34199c55 |
| s7b | 36 | Leo shuts the laptop, grabs the yellow sponge, out of the picture | old 7 | a3bc0c67dad62b83f |
| s7c | 132 | Kitchen speedrun, giant plate tower, bubbles, 2x speed, 2-3 cuts (old shot 6 builds, mouth closed, sponge yellow) | old 6 | a3bc0c67dad62b83f |
| s8 | 120 | Medium, Booth Four: Leo comes back, drops the clean sponge beside the timer as it hits `00:00` and rings (shakes). Sits, smiles under the pennant. Laptop CLOSED | old 7 | a3bc0c67dad62b83f |
| s9a | 84 | Mom leans in with the black trash bag, twists the SAME timer to `10:00`, sets it on the closed laptop. "Trash. Ten minutes." | old 8, 4 | a1d42fb6898146677 |
| s9b | 60 | Slow zoom on Leo's dead-eyed face, timer ticking on the laptop in front | old 9 | a1d42fb6898146677 |
Total about 1044 frames = 43.5 s.

## Continuity
- Timer: red plastic, twist dial, big readable display. Place on the table: between sponge and laptop from s3 on; faces Leo until s6, then faces Mom/camera. From s9a on it stands on the closed laptop.
- Sponge: yellow, wet, beside the laptop from s1 until s7b; clean in s8.
- Display times: 10:00 (s3), 09:15 (s4b), 09:10 (s5a), 08:55 (s6), 00:00 (s8), 10:00 (s9a, b).
- Tea cup of the beauty look: remove it from the table if it stands in the way of timer or sponge (then in ALL booth shots).
- Every shot: slow camera movement, never static. YALE readable wherever the pennant is in the picture. Panels and captions leave faces, timer and screen free.

## Work rules
Processor jobs only through cpu.sh (one slot per helper), low-res tests with GPU_TEST=1 bash gpu.sh. Everything on D. Folders: E2_v3/<shot>/. First 1 small still per shot, then motion, then test, then the reviewer a68e24000e854b123 (8+ in every category), then finals.

## Known look fault to avoid (found in the old shot 1)
The beauty look burns the top of Leo's shoulder (picture right) to almost white (238/213/205 on the blue jacket), jumping while he types; also a faint violet patch on the red booth back. ae88573dd34199c55 makes a fixed copy of the look for E2_v3 (rim / hair_warm light). Every builder checks the jacket in the stills: no near-white patch on blue.

## Timer direction (decided 18:10, replaces the line under Continuity)
From s3 to s5c the timer stands at ONE fixed angle in all shots: turned towards Leo's side (picture left), about 50-60 degrees away from the camera, so that the viewer can still read the display. In s6 Leo turns it right round to Mom's side (picture right, where she stands); the turn is large and clear, and the display is full to the camera when he taps 08:55. s7b, s8: as s6 left it. The angle value lives in props.py (TIMER_LEO, TIMER_MOM), nobody uses an own one. a1581d98da8faee9f sets TIMER_LEO with the s4c still and tells the others.

## Timer and sponge place (18:15)
The old shared place is out of Leo's reach. Candidate: timer at (.86, .40), right beside the laptop, sponge in front of it. a3bc0c67dad62b83f proves it in s3 (hand really touches it) and then writes the final values ONCE into props.py as shared constants. Until a3bc says "proven", keep building, but do not send a booth shot (s2, s4a, s4b, s4c, s5a, s8, s9a, s9b) to the reviewer with another place.

## Computers (18:17)
Finals go to the MacBook first. Low-res motion tests and stills use the PC card; if more than two tests are waiting there and the Mac has no final running, send stills to the Mac with still_mac.sh.

## 18:24
- Voices are chosen by the user (B, B, the other four as in the mix). timing.json is final except the lengths of s4a and s7b.
- Timer display and other story text: above y 1490 of 1920 in every shot (apps cover the picture below).
- s8, s9a, s9b: the clean sponge lies beside the laptop at the same place. No tea cup in any booth shot.
- A passed folder is frozen; a new build gets a new folder.
- 18:27 Sponge: yellow with a thin green scouring side at the bottom, in EVERY shot (props.py). Builds with the old plain yellow sponge must run again. s4b only: timer turned towards the lens.

## Tests on the MacBook's processor (18:37)
bash "D:/AI slop for claude/render_work/swarm/look4/E2_v3/mactest/mac_test.sh" SHOT ["[frames]"]
Same output as pic2.py / pic3.py (432x768, 12 samples: SHOT/look.jpg, or motion/ + SHOT.mp4 + SHOT_sound.mp4 + sheet.jpg). Needs SHOT/base.json and SHOT/<base>/built.json + pack. No gpu.sh / cpu.sh around it. Pictures equal the PC's (0.07 of 255). Up to 5 s per frame plus 15 s. ONE job at a time, never more (Mac memory is nearly full); finals on its graphics chip go on beside it.
Use it when mactest/maccpu.lock does not exist and somebody is waiting for the PC card (L/gpu_tests/*.wait); if it is taken, stay with the PC card. If it fails it leaves the old pictures alone: use the PC card.
- 18:41 Wet sponge: softer coat in props.py (weight .30, roughness .50), because it mirrored lights as hard pale rectangles. Every shot with the wet sponge (s1, s2, s3, s4a, s4b, s4c, s5a, s5c, s6, s7a, s7b, s7c) needs a build after 18:41 for the final; a finished motion test need not be repeated, a look at 2 stills is enough.
- PC card: gpu.sh now runs two low-res tests at once by itself.
- 19:02 Mac tests PAUSED (mactest/PAUSED): they slowed the finals from about 14 to 20.5 s per frame. Tests run on the PC only until the finals are done.
