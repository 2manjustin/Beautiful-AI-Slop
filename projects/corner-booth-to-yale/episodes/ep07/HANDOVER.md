# Handover from Episode 7 to Episode 8

Reported from the PC, 2026-12-24. Full text on the PC: `D:/AI slop for claude/samples/ep07_v2_2026-12-24/HANDOVER_EP07.md`. Copy the files, do not edit them.
`L4` = `D:/AI slop for claude/render_work/swarm/look4`, `E7` = `L4/E7`.

## Files
- Finished scenes: `E7/<pack>/pack/<code>.blend`, code in `E7/<pack>/built.json`. Version 3 packs end in `_v3`.
- Shot code: `E7/build/<shot>.py` on `base7.py`; ending `dev8.py`, `s8x.py`, `hand8.py`; details `detail9.py`.
- Devon: `E7/cast/cast_ep7.py`, guide `E7/notes/devon.md`. `C7.make("DEVON")`, `C7.face(dev, mood, viseme)`. Red head: `e_skin_DEVONred`, `tear8`, `red8`.
- Leo, Mom, Grandpa: `C7.make(name)`, from `L4/E6/cast/cast_ep6.py`.
- Street, cars, restaurant front: `E7/places/places_ep7.py`; use `street7()` from `poses7.py`. Episode 6 places: `L4/E6/places/places_ep6.py`.
- Tray and wings: `wing_tray()`, `wing_glow()` in `places_ep7.py`, `E7/build/tray7.py`; bitten wing `d8b_*` in packs s8i, s8j, s8k.

## Last seconds of version 2 (56.08 s, 24 fps)
| Time | What |
|---|---|
| 46.96 | Devon: "I'll pay it... if you survive one wing." |
| 49.46 | Leo: "You first." |
| 50.96 | Crunch. Devon freezes at 51.46 |
| 52.57 | Devon, tiny squeak: "Leo... call my mom." |
| 54.46 | Tray pushed at Leo, panel YOUR TURN, black from 55.63 |

Last picture: night, outside the restaurant front. Devon at the left edge with a red face and tears, tray in one hand, bitten wing in the other. Leo in the middle, scared, empty hands, has not eaten. One wing is bitten.

## Voices
Qwen3-TTS 1.7B, local, in `VoiceStudio`. Leo and Devon English, Mom Chinese setting. Devon: `E7/voice/devon/`, designed, about 152 Hz, not a real person. Squeak: take `15_dev_q1b`. Takes and choices: `E7/voice/takes`, `E7/voice/PICKS.md`. Bleep: `bleep_1khz` with a length in the plan; `build_audio.py` silences the voice under it.

## Tools
Stills `jobs/still8.sh`, motion test `motion7.py`, final `final7.py` (1080x1920, 48 samples, beauty_v3, 8.5 to 13 s a frame), checks `chkfin7.py`, `fz7.py`, `ray8.py`. Plan `E7/mk_ep07.py`. Everything in one: `E7/jobs/v2_all.sh`. Graphics card only through `gpu.sh`, 7-minute turns shared with the Roblox series.

## Traps
1. Camera pushes depend on shot length: a new length makes finished frames jump. Fix the old length in the camera call.
2. Visibility of some parts is animated: empty the mesh instead of hiding it.
3. Word times can be a frame or two off: check bleeps and mouths against the sound.
