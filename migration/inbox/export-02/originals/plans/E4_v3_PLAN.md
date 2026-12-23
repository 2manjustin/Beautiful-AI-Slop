# Episode 4 "Projectile Motion": plan for the user's script (2026-12-22, with "Fix 2")
Source: story_research/EP3_EP4_USER_SCRIPTS_2026-12-22.md. Words, order and HUD texts are fixed. Look beauty_v3. 24 fps. Voices: voice_lines.json.

## Shot table, script timing (43.0 s = 1032 frames)
Built stills: look4/E4/shots/final (on C, through the link). Motion: look4/E4/motion.

| Shot | Time | Frames | Script beat, HUD | Built scene | Changes | Missing |
|---|---|---|---|---|---|---|
| h1 | 0.0-1.8 | 43 | Hook. NOISE: 120 dB | clip 2, finished motion | new tight camera, frames 110-152 of clip 2, beauty_v3 | review, final |
| h2 | 1.8-4.0 | 53 | Stakes, line 1. QUEST: AP PHYSICS | 1_r2, still only | rings start on frame 1, cup rattles, Leo flinches | all motion |
| h3 | 4.0-7.5 | 84 | Lock-in, line 2 | clip 2, finished motion | whip-pan cut off, frames 61-144, beauty_v3 | review, final; a second camera, because 3.5 s is over the 2.5 s limit |
| c3 | 7.5-13.5 | 144 | Block 1, lines 3 and 4. SANITY: 30% | 3_r2, still not passed | two cameras: Customer 1 (about 2.2 s), then Leo's C-hands (about 3.8 s) | separate Customer 3 from Customer 1; motion; lips of both |
| c4b, c4c, c4d | 13.5-18.0 | 108 | Escalation, lines 5 and 6. SANITY: 5% | 4b_r2 or 4a_r2 and 4d stills; 4c motion test | 4c cut to about 12 frames | lips of Customer 2 and Mom, Mom's pop-out; review of 4c |
| c5a, c5b | 18.0-22.5 | 46 + 62 | Rehook, line 7. MODE: UNHINGED | c5 motion (S4 is on it) | mouth closed, voice-over | second part unseen |
| c6a, c6b, c6c | 22.5-27.0 | 42 + 30 + 36 | Build-up, bell on frame 90 | c6 motion (S4 is on it) | cut from the long version | newest version unseen |
| c7 | 27.0-33.5 | 156 | Climax, line 8. VELOCITY: 11.2 KM/S | 7a-7f stills | slow motion, then flight | all motion; lips "FOR YALE!" |
| c8a, c8c | 33.5-37.5 | 24 + 72 | Fake victory, line 9. TIPS: +$200 | c8 motion test | first second completely still | the cheer does not work yet |
| c9 | 37.5-43.0 | 132 | Payoff, line 10. AP PHYSICS: A+ / YALE ODDS: 0.0% (FELONY) | c9 motion test | Leo reopens the book; graphic; stronger police light | Grandpa's sleeve touches Leo's; open book page |

## Time: line 1 does not fit
"This screaming baby is the reason I just caught a felony while studying for Yale." has 15 words, 22 syllables. At Leo's natural speed that is about 4.6 s (4.2 to 5.0). Line 2 starts 2.4 s later and needs 3.6 s itself.

**Proposal: 45.0 s (1080 frames).** Line 1 runs from h2 over the first wide of Booth Two; the parents then get their own cameras for line 2. No word changes, and the first 10 s get the cuts the brief asks for.

| Shot | Time | Frames | Sound |
|---|---|---|---|
| h1 baby | 0.0-1.8 | 43 | scream |
| h2 Leo, book, rings | 1.8-4.0 | 53 | line 1 starts at 1.8 |
| h3a Booth Two wide | 4.0-6.4 | 58 (clip 2: 24-81) | line 1 ends at about 6.4 |
| h3b mother and phone | 6.4-8.3 | 46 (clip 2: 82-127) | line 2 starts at 6.5 |
| h3c father, baby in front | 8.3-10.0 | 40 (clip 2: 128-167) | line 2 ends at about 10.1 |
| c3 | 10.0-16.0 | 144 | as in the script, 2.5 s later |
| c4 | 16.0-20.0 | 96 (12 fewer) | 0.5 s of the empty 0.9 s after Mom's line goes |
| c5 to c9 | 20.0-45.0 | unchanged | 2.0 s later than in the script |

h3a to h3c use one unbroken stretch of the finished clip 2; only two cameras are new.
- Without the cut in c4 the episode is 45.5 s, over the brief's 45 s.
- Alternative at 44.0 s: line 1 starts at 0.3 over the scream. It moves the user's 1.8 s start and the scream covers the words. Not recommended.
- These are estimates. The lengths are fixed only when the takes exist.

## Builders (22 Dec, 22:00)
| Shots | Builder | Reviewer | State |
|---|---|---|---|
| h1, h2, h3a-c, c9 | aa29025f90eb699ce | a68e24000e854b123 | passed: h1_r3, h2_r3, h3a_r1, h3c_r2, c9_r1; h3b_r2 in review |
| c3a, c3b | ae88573dd34199c55 (folder n3, shots c3a_n1, c3b_n1 ...; before: ae9245fad6cca7097) | a68e24000e854b123 | in work |
| c4b, c4c, c4d | aa29025f90eb699ce | a68e24000e854b123 | c4b_r3, c4c_r1, c4d_r3 built, films wait for the card; final lips when the takes exist |
| c5a-b, c6a-c | movement a1d42fb6898146677, look aa29025f90eb699ce | a68e24000e854b123 | c5a_r1, c5b_r2 (near beam left out), c6a-c_r1 in the new look, films wait |
| c7a-e | a3bc0c67dad62b83f (folder m7) | aa8e9e274dba0b945 | in work |
| c8a, c8c | a1581d98da8faee9f (folder m8) | a68e24000e854b123 | m8/c8a_v2 61e3a47056, m8/c8c_v8 cb5d099af7: films ready, in review |

## Story rules for every shot
- Nothing before 0:18 hints at the kick or the sun; the only hint is the word "felony". No police light, siren, sun or arc overlay before that.
- The baby is a hard plastic toy: no bending, cracks, bruises or pain. The same scream face from the high chair to the sun; at the TING only a sparkle.
- Bleeps cover both swear words in c3, and the mouth is not readable there.

## Ending (c9)
- The physics book returns in the place it had in h2, open on the page with the arc.
- White and red graphic at the corner of the picture: `PARABOLA LAB: PASSED ✓` beside `FELONY PENDING`. It comes after the HUD text, so the two are not read at once.
- The police light answers "felony": red and blue sweep across window, pennant, wall and faces, clearly brighter than in the test, starting within the first second. Colour changes stay under 3 a second (photosensitive viewers).
- Grandpa stays silent. The slurp comes after line 10.

## Decided by the coordinator (2026-12-22)
1. 45.0 s is the hard limit; no word changes. If the real takes are longer than the estimates, time must come from shots without speech.
2. Customer 2 = the big man with the review on his phone (c4b). Still 4a is not used.
3. Customer voices stay proposals; no voice is made yet.
4. Book: title readable, arc small and out of focus. New cover: h2_src/tex/phys_cover_18e26b.png. The old cover said only AP PHYSICS.

## Tools here
- recut4.py: frames of a finished pack, optional new camera, beauty_v3 including the guests; the source is only read.
- still4.py: graded test pictures. specs/: the cameras.
- look4.py: beauty_v3 and the strong police light for scenes that are not packs; flash4.py counts flashes. make_config.py writes studio/config/ep04.json.
