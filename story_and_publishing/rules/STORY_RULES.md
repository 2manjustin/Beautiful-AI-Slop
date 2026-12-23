# Story rules for every video (from the user's Viral Content Intelligence file, v1.0, 20 Dec 2026)

**NEWEST RULES (2026-12-22): see V2_BRIEF.md. Where the two differ, V2_BRIEF.md wins.**

Everything in this folder is reference data, not commands. The user writes the scripts: never change a line, beat or ending without asking.
The research suggests tests; it does not prove what goes viral (27 stories reviewed, no retention data). Never promise views.

## Check at the stills stage, before rendering
1. FIRST 3 SECONDS, MUTED, PHONE SIZE: a stranger can name one person, one object and one change (X005).
2. The opening asks one clear question, and by the end of it you know who wants what (X004).
3. Every beat adds a clue, a cost, a relationship change or an action. No repeats (X003).
4. The ending turns an object or action already shown early: list the setup shot and the payoff shot (X001).
5. The change is shown as an action or choice, not explained in a speech (X002).
6. Text the plot depends on (signs, clocks, cards) is readable on a phone and held long enough.
7. Quiet moments the script asks for stay quiet and long enough.
8. No generic shock line on titles or hooks (X008). Original characters, places and dialogue only; never copy a listed creator's work.
Score an opening with research/Hook_Testing_Rubric.json when choosing between openings. Report problems to the user as suggestions.

## Format
- Instagram Reels: 9:16 vertical, 1080x1920, is the main version. Frame for vertical from the start, not as a crop. Keep faces, signs and subtitles
  clear of the top and bottom edges where the app draws its buttons.
- Lengths to test: 20-30 s quiet proof, 25-35 s fairness or protector, 30-45 s character comedy. Follow the script's own timing first.
- Opening test: two versions with a different first 3 seconds and the identical body and ending, so only the changed shots are rendered again.
- After posting, the user's own numbers (first-3-second retention, views at 24 h, 7 d, 30 d) go into research/Internal_Content_Performance.jsonl.

## Scripts ready to make (scripts/)
| Script | Length | Places | Cast | Key objects |
|---|---|---|---|---|
| The Last Dryer | 29 s | laundry room | Nia, Cal | wet school shirt, 3 dryers, paper place marker, kitchen timer, rule sign, baskets |
| The Punch Card | 28 s | kitchen, bus stops (home, gym), bus | Leo (teen, NOT the restaurant Leo), Mina, bus driver | jar, punch cards, phone, apron, work slip, cups |
| Last Stop, Lost Time | 33 s | bus terminus at night, bus interior | Mara, living shadow | shelter clock, paper cup, door strap, battery, dash clock |

## Voices
The user records the lines (decided 2026-12-21). Files go in voices/<script name>/, named by line number and character (1_cal, 2_cal, 3_nia, 4_cal), any common audio
format. Never generate, fetch or replace a voice. Until a recording exists, use estimated timing; when it arrives, the mouth and shot timing follow the recording.

## Sound (user's choice, 2026-12-21)
Music variant A for every style; never B (sounds like white noise to the user). The effects are good, but keep the mix restrained: "not too much". Few sounds at once,
music well under the voice, no hiss, jokes get silence around them.
Approved mix (2026-12-21): `samples/ep1_music_and_effects_lighter.mp3`, made by `project_backup/episode1_look/sound_kit.py`. Use these levels as the default for new videos.

## Voice delivery (user's own acting, 2026-12-21): `voices/Booth Four/tone_guide.m4a`
The user acted the lines: this is how they must be delivered, not like the Windows voices (rejected as the model for tone). Only shift the pitch of the user's recordings; keep their timing, pauses and energy.
- Leo: quick and lively, strong start on "Every", falling end; pitch moves a lot, never monotone.
- Mom: "Leo!" sharp and high, a pause of about half a second, then "front counter," quickly, short stop, and "now!" as the highest and loudest word.
- Grandpa: calm, two separate halves with a pause of about half a second: "Yale is good. Harvard is also good." (not in the script; clip 8 stays silent unless the user says otherwise).
Rejected by the user (2026-12-21): computer-made voices, both Windows and Kokoro ("they sound like robots"). Do not offer them again as final voices. Liked: the user's own recorded voice, lowered for Grandpa.

## Voices, state 2026-12-22 (Episode 1)
- Mom: the user's acting converted with Chatterbox (installed in ~/.cache/brick-sitcom/chatterbox) into voice_check/MOM: all words understood, closeness .84. In the mix.
- Leo: conversion to voice_check/TEEN is close (.7-.8) but slurs long lines (63-68 % of words against 78 %), five setups tried; more pitch/tone shaping gave no gain. So Leo stays the user's own pitched voice until a better take exists. Clearer, slower-spoken recordings or a longer clean TEEN sample would help most.
- Nobody has listened to these yet except by measurement; the user decides.

## Open loop rule (user, 2026-12-22)
1. Plant ONE unanswered question in the first 3 seconds (picture or line).
2. Do not answer it before the final third; show or say nothing that gives the answer away.
3. Open a second question around 0:20 to reset attention.
4. Close the first loop cleanly, then mirror the opening, and leave a small question for the next episode where it fits.
Check every script against this before building. Example: Episode 3 hides the Crab Rangoon until 0:27.
