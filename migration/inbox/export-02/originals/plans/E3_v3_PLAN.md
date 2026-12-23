# Episode 3 V3 "The Crab Rangoon Manifesto": shot plan (24 fps, 1080x1920, look beauty_v3)
Script: story_research/EP3_EP4_USER_SCRIPTS_2026-12-22.md, "Fix 1" (the user's 40 s version; the only valid order, times and lines). "Geeked" version, no tea.
Lengths are ESTIMATES until the voices are measured (voice_lines.json). Column A = the user's cuts. Column B = DECIDED: same order, same words, cuts moved so that every line runs at natural speed.

| Shot | A: time, frames | B: time, frames | Picture | Built scene | Changes | Missing |
|---|---|---|---|---|---|---|
| s1 hook | 0.0-2.0, 48 | 0.0-2.0, 48 | Morning, tight on Leo: white saucer eyes, soy packet on the cheek, laptop from BEHIND (nothing readable), YALE. Frame 1 is already the peak; fast push that brakes | set and light of clips 7/8 | new camera and face, built here | motion test |
| s2a | 2.0-3.0, 24 | 2.0-4.2, 53 | Screen: YALE_ESSAY_FINAL_V7, two words, cursor blinks | 1a | words already typed, tighter on the page, look | build |
| s2b | 3.0-4.5, 36 | 4.2-5.8, 38 | Forehead slams on Booth Four | 1b | shorter; TV sign no longer says Crab Rangoon | motion test |
| s3 | 4.5-8.5, 96 | 5.8-9.9, 98 | Back alley at night, one huge blocky white puff drifts past, he squints and coughs. NOTHING in his hands or mouth | none | new set: ae88573dd34199c55 (alley/) | motion (me), after the user has seen the stills |
| s4 | 8.5-13.0, 108 | 9.9-14.3, 106 | Lantern planets, tight on Leo's glossy red eyes | 3 | no plate, no look down, tighter, eyes red | motion test |
| s5a | 13.0-16.2, 77 | 14.3-18.5, 101 | God-mode typing, blue fire, equations | 5 | shorter, look; eyes as in s4 | build |
| s5b | 16.2-18.1, 45 | 18.5-21.9, 81 | Grandpa at the next booth stares, confused; Leo's fire in the foreground | 5, new camera | no teapot: hands on the table, only the stare | build |
| s6 | 18.1-22.0, 94 | 21.9-25.0, 74 | Laptop slams shut, finger guns at the YALE pennant | 6 | mouth closed (now voice-over), so the lips built for the old line go; look | build |
| s7 rehook | 22.0-27.0, 120 | 25.0-29.5, 108 | 8:00, daylight, soy packet, wakes, rubs an eye, opens the laptop, proud | 7_r2 | shorter; the opening stays the last action | motion test |
| s8a | 27.0-29.3, 56 | 29.5-31.8, 55 | Screen: MY TRUTH AS A FRIED WONTON, fast push | 8 | shorter, look | build |
| s8b flash | 29.3-30.8, 36 | 31.8-33.3, 36 | FIRST rangoon of the episode: lightning, both fingers at it. Cut lands on "Crab Rangoon" | 4 | no lips, starts on the strike, look | build |
| s8c | 30.8-34.0, 76 | 33.3-35.1, 43 | Back to the screen, closer on the text | 8 | second camera | build |
| s9 | 34.0-38.7, 113 | 35.1-39.7, 110 | Mom leans over and reads, flat | 9_r5 | new line and lips, no Mandarin gesture; small cold rangoon on the table | voice, build |
| s10 | 38.7-40.0, 31 | 39.7-41.0, 31 | Leo stares dead-eyed at us | camera of s1, scene 9 | same framing as s1, now quiet | build |

A = 960 frames, 40.0 s. B = 984 frames, 41.0 s.

## Open loop (hard rule: nothing before 0:27 shows, names or hints at the rangoon)
- The old scenes 1b, 3 and others had a TV sign "Today's Special / Crab Rangoon". Taken out in ep3.py here (TV now shows the standard "Pork Buns").
- s4: plate and rangoon are not built at all. motion/e3.py stops if any object of that name is in the scene.
- s1: the page is never seen. HUD "EPIPHANY UNLOCKED" may stay.
- Cover picture, post caption and title must not give it away either; the episode title itself does.

## Mirror: last shot = first shot
s10 uses the camera, crop and push of s1 on purpose: same face, packet still on the cheek, laptop at the bottom edge, YALE above. s1: saucer eyes, open mouth, fast push, trembling, and the question "what did he write?". s10: half-closed dead eyes, flat mouth, no movement except the slow push, Mom's red apron at the edge. The answer is known and he has dishes to do.
Second pair: s2a (two words) and s8a (the full page), same screen, same crop.

## Voices
All of Leo's lines are voice-over now: no lips for Leo in any shot, mouth closed (s1: frozen open in horror, does not move with the words). Only Mom needs lips (s9).
At natural speed two lines do not fit their slot (voice_lines.json): line 1 (about 3.5 s in 2.0 s) and line 3 (about 6.8 s in 4.5 s). All other lines have room. B solves this without touching a word: line 1 runs on over s2a, and the end of line 3 ("...the greatest essay idea in human history") over the start of the typing.

## HUD (texts of the first table, where they fit)
s2a/s2b WORDS: 2 / 650. s3 STATUS: GEEKED. s4 EPIPHANY UNLOCKED (on "unlocked"). s5 WORDS: 650 / 650. s6 YALE ODDS: 99.9%. s7 STATUS: SOBER. s8c YALE ODDS: -12%. s9 NEW QUEST: DISHES. s1 and s8b: none.
Faces, screen text and pennant stay free; story text above y 1490 of 1920.

## Continuity
- Night, geeked (s4, s5, s6, s8b): the same red eyes. Morning (s1, s7, s8, s9, s10): normal eyes, soy packet on the same cheek.
- s1, s7, s8, s9, s10 are one morning: same light, clock 8:00 to 8:01.
- No teapot, no cup anywhere. Small cold rangoon on the table only from 0:27 on, so NOT in s1 and s7: it lies outside those pictures. s10 has the framing of s1, so it is not in s10 either.
- Screen text of s8 comes from the user's first script (scripts/EP3_Crab_Rangoon.md, with "I am a Crab Rangoon." and "Please."); the shortened quote in the later table leaves these out. Kept until told otherwise.

## Work rules
Own copies only: ep3.py, props_ep3.py, motion/ep3_motion.py (E3v and samples/ep3_clips stay untouched). Build: motion/e3.py SHOT OUT, times in cues3.json. tools/free.sh waits until a slot is really free (Episode 2 first). Nothing on the MacBook. A passed folder is frozen; a new build gets a new folder.

## Decided 2026-12-22, evening
- Column B counts (984 frames, 41.0 s; cuts rounded: s3 99, s4 105, s5b 82, s9 111). Written into studio/config/ep03.json. From now on "shots" and "hud_states" there are edited by this helper, "sfx", music and "vo_lines" by afe491d5a465f8c22; mk_ep03.py is NOT to be run again.
- Laptop lid carries the four Episode 2 stickers in every shot where the lid is seen (motion/e3.py, stickers()).
- s4: the user has seen the still, no fix wanted: red eyes, lids, light, set and framing stay. Only slow blinks, drift and a gentle push. Same eyes in s5a, s5b, s6, s8b.
- Hand against cuff is measured in every frame (motion/e3.py tucks with Episode 2's tuck.py; tools/cuff3.py measures).
- New shots: motion/shots3.py and motion/e3.py. Jobs run through tools/queue.sh, never more than two waiting.

## Builds for the finals (22 Dec, 22:00)
| Shot | Frames | Folder | Code |
|---|---|---|---|
| s1 | 1-5 / 6-48 | s1/e / s1/d | ecd3ba690d / 9aa10462ce |
| s2a | 1-53 | s2a/a | 528308b378 |
| s2b | 1-12 / 13-38 | s2/d / s2/f | f044c40871 / aad6056f4a |
| s4 | 1-105 | s4/d | 12bb0ed09e |
| s5a | 1-101 | s5a/a | 72e02dca4c |
| s5b | 1-59 / 60-82 | s5b/c / s5b/d | 59a96c3bfd / 1e3fb81fef |
| s6 | 1-17 / 18 / 19-39 / 40-74 | s6/b / s6/c / s6/h / s6/e | a432234bf4 / 54ff6625fe / 7348f7e582 / 1c7c471f0e |
| s7 | 1-28 + 43-108 / 29-40 / 41-42 | s7/g / s7/d / s7/e | b2af7e8880 / 33d885e180 / 8cb311e608 |
s3: ae88573dd34199c55. s8a-c: a3bc0c67dad62b83f. s9, s10: ae9245fad6cca7097. These folders are frozen.
