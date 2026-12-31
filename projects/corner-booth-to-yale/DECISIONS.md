# Decisions: Corner Booth to Yale

What was decided, what was turned down and why. Ids point to entries in `migration/inbox/`. Exact approvals with evidence are in `projects/corner-booth-to-yale/STATE.json`; episode details are in each episode's README.
**How sure:** *confirmed* = the user's words were found. *second-hand* = passed on by a log or another chat. *notes* = only notes or use. *Claude* = Claude's choice, not approved separately.

## Current decisions
| Decision | How sure | Evidence |
|---|---|---|
| Build a reusable studio, not a remake of the old 306 s video. That video is a style reference only | confirmed | EXP-02-D-001 |
| Vertical, 1080x1920 | confirmed | EXP-02-D-003 |
| 24 fps up to Episode 10, 30 fps from Episode 11 on | 24: Claude's answer to choppy 12 fps (EXP-02-K-033). 30: confirmed, the user's rulebook of 2026-12-26 | project chat, 2026-12-26 04:49 UTC |
| 35 to 45 s, after Episode 1 lost viewers at 70 s | confirmed (user's V2 brief) | EXP-02-D-011, K-020 |
| V2 brief wins over older story rules | confirmed | EXP-02-C-010 |
| People and faces from design B, dumplings from design C | confirmed | EXP-04-D-014, EXP-03-D-007 |
| Design E as base, with D's jacket blue and hair white | notes | EXP-04-D-015, EXP-02-D-002 |
| Episode 1 stills are the quality base | confirmed | EXP-02-D-006 |
| Look "beauty", then beauty_v3, from Episode 2 on | notes. The user asked for maximum beauty and saw samples | EXP-02-D-012 |
| Pennant and crest read YALE | confirmed | EXP-04-D-005 |
| Whole film from our own Blender renderer, one look | confirmed | EXP-04-D-009, EXP-02-K-030 |
| Voices locked: Leo 04, Mom strong_4, Grandpa strong_2 | confirmed | EXP-01-D-006 to D-008 |
| Mandarin allowed in Mom's voice, captions in English | confirmed | EXP-01-D-009 |
| Shouting: mad, own pitch, one phrase, about every second line | confirmed | EXP-02-D-020 |
| Music style A, light mix, own sound effects | second-hand. A won because B was noise; 16 of 39 effects were heard | EXP-02-K-056, CHAT-RENDERS-05 |
| Free local tools although the pasted briefs name ElevenLabs | user's rule; applying it to the briefs is Claude's reading | EXP-02-D-014, C-001 |
| One settings file per episode. "3 to 5 times faster" was a goal and was never measured | confirmed as a request | EXP-02-D-013, C-012 |
| Two computers share rendering | confirmed | EXP-02-D-004 |
| Listening tool Earshot only helps, it never judges | Claude | EXP-02-D-026 |
| Project lives on drive D. The old link on C must stay while scripts use it | confirmed (D), notes (link) | EXP-01-D-003, EXP-02-D-029 |
| Episodes 1 and 2 are closed | confirmed | EXP-02-D-027 |
| Episodes 11 and 12 open with the words of the script file "Episodes 1 to 19"; all other lines are the same in both versions | confirmed: the user picked "Opening from the file" | thread of Episodes 11 to 13, 2026-12-26 04:51 UTC |
| Episode 13 opens with the words of the same file | Claude, following the choice for 11 and 12 | 2026-12-26 |
| Scenes built in Blender, filmed in Roblox Studio on the PC ("lets keep making it the new way") | confirmed | project chat, 2026-12-26 04:25 UTC |
| All production paused until "continue". Copying or uploading files is not a restart | confirmed | EXP-02-D-028, CHAT-VIDEO-01 |
| Copying the big Blender work folder: "Not now" | confirmed; a delay, not a no | CHAT-VOICE-01 |

### Per episode
| Ep | Decision | How sure | Evidence |
|---|---|---|---|
| 2 | "The Ten-Minute Timer" replaces "Dishes" | confirmed (V2 brief) | EXP-02-D-010, EXP-01-D-016 |
| 3 | "Geeked" version; rangoon hidden until 0:27 | confirmed | EXP-02-D-015 |
| 3 | Line 1 ends "ruined my entire life" | confirmed | EXP-02-D-018 |
| 3 | Cuts moved to 40.96 s so lines fit at natural speed | Claude | EXP-02-D-016 |
| 3 | Alley: smoke puff only | confirmed for the stills | EXP-02-D-017, CHAT-RENDERS-05 |
| 3 | Sound v4 is good enough here; later episodes must improve | confirmed | EXP-02-D-021 |
| 3 | Cover A | confirmed | EXP-02-D-022 |
| 3 | Film was sent, upload on hold until the fixed captions version | Claude asked for the hold; no answer seen | CHAT-VIDEO-08 |
| 4 | Opening line about the felony | confirmed | EXP-02-D-023 |
| 4 | 45.0 s instead of 43 s | confirmed, "Yea those are all fine", 2026-12-23 | EXP-02-D-024 |
| 4 | Which lines are shouted | proposal, **not heard** | EXP-02-S-005 |
| 4 | Voice and sound helpers stopped by the user. Do not restart them without the user | confirmed as a stop | CHAT-VIDEO-13 |
| 4 | Customer 2 is the big man with the phone | Claude | `projects/corner-booth-to-yale/episodes/ep04/plan.md` |
| 5 | Jail lines stay word for word | confirmed | EXP-02-D-025 |
| 5 | Staged as an unhinged tutor, no lip bite or flirting | Claude, keep it | EXP-02-D-025 |

## Rejected: do not offer again
| What | Why | Evidence |
|---|---|---|
| Windows and Kokoro voices | "they sound like robots" | EXP-02-D-007 |
| Pitch-shifted or sped-up voices, the user's own pitched voice, Chatterbox speech as final voice | "They both sound like shit" | EXP-02-D-008, D-030 |
| High-pitched shouting (samples S1 to S4) | "FORCED AND WHY IS HIS VOICE UP PITCJHED" | EXP-02-D-020 |
| Hip-hop, arcade and funk mixes | The user meant the voice, not the music | EXP-02-D-019 |
| Music B | "sounds like whitenoise" | EXP-02-K-056 |
| Design C as a whole, design A as base | The user chose B; C scored 6 to 6.5 | EXP-03-D-007, D-008 |
| Turning the light tree off to save time | Changes the light on faces | EXP-02-D-005 |
| 12 fps stop-motion | Choppy | EXP-02-D-030, EXP-04-D-004 |
| Extra lamps on the approved light | Burnt-out faces | EXP-02-D-030 |
| Plastic-looking hair, haze bands | Dropped in the beauty tests | EXP-02-D-012 |
| Rangoon visible before 0:27; "0.4%" sticker where it spoils an ending | Gives the ending away | EXP-02-D-030 |
| Spending Higgsfield credits | The user ruled it out | EXP-04-D-002 |

## Replaced by something newer
| Old | Now | Evidence |
|---|---|---|
| Remake of the compilation, with its original audio | Reusable studio and new scripts | EXP-03-C-002, EXP-03-K-010, K-011, EXP-04-C-009 |
| Dark-wood room, first figures, "IVY HALL" | Current figures and room | EXP-04-D-012 |
| Leo voice 01; light accent for Mom | Leo 04; strong accent | EXP-01-D-005, D-007 |
| "The user records the lines, never generate a voice" | Locked AI voices | EXP-02-C-010, EXP-01-C-009 |
| "Dishes"; the tea version of Episode 3; first versions of the Episode 3 and 4 scripts | Current scripts in the episode folders | EXP-02-C-003, EXP-02-P-034 |
| Skill `brick-sitcom-studio`: 12 fps, Kokoro, IVY HALL, 960x540 | `studio/` and the skills in this repo. **Do not install the old one** | EXP-02-C-007, EXP-04-P-003 |
| Older character files with extra characters and grandparents | Approved stills and the project's `projects/corner-booth-to-yale/characters/` folder | EXP-02-C-006 |

## Conflicts and how to handle them
| Conflict | Handle it like this | Evidence |
|---|---|---|
| Leo 17 or 18 | **Open.** Do not state his age | EXP-02-C-002 |
| Grandpa has a voice but must be silent | Silent; keep the voice in reserve | EXP-02-C-004, EXP-01-C-006 |
| "Make him actual smoek" against the smoke puff | Puff only. It was approved an hour later | EXP-02-C-005 |
| Older logs name other voices | Newest entry wins: voices locked on 22 Dec | EXP-02-C-008 |
| Build codes in the plan differ from later repairs | The frames in `finals/` on the PC are what was used | EXP-02-C-011 |
| May Claude approve shots itself after Episode 2 | **Open.** See `projects/USER_RULES.md` | EXP-03-C-004 |
| "Geeked", "sober" and "skunk" may limit Episode 3's reach | **Open.** Words stay; remind the user before the upload | CHAT-VIDEO-10 |
| Real names: Yale, Yelp, TikTok | **Open.** No rights check was made | EXP-04-C-010 |
| Letters A, B, C mean two look rounds | "B's hair, C's figures" is round one. "Design B", "C's dumplings" is round two, the valid one | EXP-04-C-004 |
| Who says "That's my boy!" | Never answered. Only matters for the old compilation | EXP-03-D-011 |

All open questions with a default for the meantime: `projects/corner-booth-to-yale/STATE.json`.

## Weak evidence: ask again before building on it
From the independent reviews in `migration/audit/export-02.md` and `migration/audit/export-04.md`, and `migration/chat-recovery/current-production-updates.md` (the CHAT ids). CHAT facts were seen in chat, not checked on the PC.

- **Quote not found in that conversation:** likeness first (EXP-02-K-031), "the best overall" (D-002), "3 to 5x faster" (D-013). A second source exists for each: the user's own messages in EXP-04 for the first two, their pasted directive for the third.
- **Only "built and used" or project notes:** 24 fps (K-033), baby scene except the scream (K-040), music (K-056), caption style (K-058), D-009, D-011, D-029, W-003, W-008, S-001, S-002, S-006. Voices, length and drive D have better evidence elsewhere. The baby scene and caption details do not.
- **"User-approved" copied from a status list:** most files in `projects/corner-booth-to-yale/PC_FILES.md`. `projects/corner-booth-to-yale/STATE.json` gives the real strength.
- **Approval covers less than the export says** (CHAT-RENDERS-05): alley A-018 (stills, not the film), Episode 4 look A-019 (first look only), effects A-022 (16 of 39), baby K-040 (only the scream), music K-056 (A only because B was noise), captions K-058 (only English), covers W-008 (cover A, not the method), scripts and briefs P-036 and P-037 (supplied, never approved). Unclear: K-031, K-033.
- **Scores for design C** came from its own builder, so they are not independent (CHAT-CHARACTER-03). The user's choice of B stands.
- **Approval covers less than it seems** (EXP-04): likeness was asked for, "caps a frame at 7" is Claude's rule (K-001). Grading and redo under 8 were asked for, the steps are Claude's (W-004).
- **EXP-02-K-051 "natural speed only"** is labelled rejected by mistake. It is a current rule, confirmed by its author (CHAT-VIDEO-14).

## Added from exports 05 to 08 and the PC package
| Point | Valid now | Evidence |
|---|---|---|
| First Part 1 (40 s) with online narrator | Rejected: stutter, "very lackluster", voice "very lacking" | EXP-05-D-001, D-002 |
| Learn from Higgsfield, do not depend on it | Valid. Reason for our own studio | EXP-06-D-007, LOC-D-013 |
| "i ahve credits now" | Replaced by the later ban on spending | EXP-06-C-005 |
| Drafts need no quality check | Only for those free drafts. Now: 8 of 10 with an outside check | EXP-06-C-004 |
| Wide 30 s scenes | Replaced: vertical, 35 to 45 s | EXP-06-C-006, LOC-C-008 |
| Two different Episodes 1 and 2 | Older series used the same numbers. Always name the series | LOC-C-001 |
| Older voices (Edge, Windows) | Never reuse | LOC-C-007 |
| Two sets of YouTube numbers | **Open.** Different uploads; the account was not checked | LOC-C-002 |
| Origin of the first pennant clip | **Open**, matters only for rights | EXP-05-C-007, EXP-06-C-003 |
| Copy the 60 GB work folder | "Not now" | LOC-D-014 |

## 2026-12-25: faster production, first step
| Point | Valid now | Evidence |
|---|---|---|
| Backups and quick wins | Approved: "Yea lets do this Backups and quick wins (my pick) ... I show you the result before doing more." Asset library, set packages and the batch runner are **not** approved yet | user, 2026-12-25, optimisation thread |
| Same picture, sound, panels and captions | Kept: Episode 9 built again with the new finish program is identical in sound and in all 985 pictures of the full-size film (79 s instead of 115 s) | measured 2026-12-25 |
| Old tools | Stay in `tools_backup/` until the new way has finished one full episode | plan the user approved |
| Several shots per Roblox Studio start | Built and tested with stand-ins (`studio/film/README.md`). Not yet tried on the PC | Claude, 2026-12-25 |
| Faulty memory in the PC | Keep working: "Alrighjt jsut run it tho i dont cvar e". So look for damaged pictures after every run | user, 2026-12-25, optimisation thread |
| Film factory | Asked for: "Lets create a film factory workflow that we can run multiple reels at the same time". First version in `studio/FACTORY.md`; not yet used for a real episode | user, 2026-12-25, project chat |
| Faster building of scenes and repairs | Asked for: "make it so building scnenes and fixingf shots can be faster without losing any quality". This includes the shared library. Built in `studio/scenes/`; the kit and approved figures are unchanged | user, 2026-12-25, optimisation thread |
| Several shots per Studio start | Now tried on the PC, no visible difference (replaces the line above) | measured 2026-12-26 |
| Faster scenes and repairs | Approved: "This is good I like this change". Use it for the coming episodes. Merging into main was not asked for yet | user, 2026-12-26, optimisation thread |

## 2026-12-26: Episodes 14 to 16
| Point | Valid now | Evidence |
|---|---|---|
| Work on Episodes 14 to 16 | Asked for: "Lets start working on episode 14-16 too". Same way of working as Episodes 11 to 13 | user, 2026-12-26, thread of Episodes 14 to 16 |
| Four new people (interviewer, delivery driver, hall teacher, crush) | Approved: "Yes that all looks good". They live in `studio/scenes/library/cast/cast_new.py`; do not change them | user, 2026-12-26, project chat |
| Planned posting | Episode 14 on Sunday, December 27 at 3 PM, Episode 15 at 7 PM New York time. The user sees each film first | user, 2026-12-26, project chat |
| Episode number inside films or on covers | Leave it out until the user decides whether public numbers follow the posting order | open |
| Voices of the Yale interviewer (Episode 14) and the delivery driver (Episode 15) | Voice 1 of 3 for both (takes `1405_yal_pb`, `1504_drv_pb`). The user answered "ok sure toi eveeryrhtung but the pc back" to "If voice 1 is fine for both, nothing changes" | user, 2026-12-26 07:42 UTC, project chat |
| Headline of the first 3.5 s | Drawn at the top under the game panel (`ep14-16/scripts/headline.py`); the caption of line 1 shows spoken words instead of repeating it | Claude, from the user's rulebook rule 2 |
| Small choices for the night of December 26 to 27 | The user: "Im goign to sleep now and i automatically approve whaetver you do". Looks and small choices are decided without asking; the finished films are still shown before posting | user, 2026-12-26 08:05 UTC, project chat |
| Red eyes in Episode 14 | Shots b3 and c3 also have bloodshot whites (`redder_` faces), because the script says the eyes only get redder | Claude, after the independent check |
| Energy drink cans in Episode 15 | Neon green and violet, so they look like no real brand | Claude, after the independent check |
| New episode numbers | The Special Brownie = Episode 11 (folder ep14), Four Monsters, Zero Sleep = Episode 12 (folder ep15), The Free Haircut = Episode 13 (folder ep16). Folder and file names keep the old numbers; everything people see uses the new ones | user, 2026-12-26 15:58 UTC: "Use htese as refrence and relabel the episodes" with his episode overview |
| Openings after the newest scripts | Source: Leo_All_Scripts_Ep1-20_plus_specials.pdf (user, 2026-12-26 15:59 UTC). Changed against the older file: lines 1 and 2 of The Special Brownie and of The Free Haircut, to be recorded again in Leo's voice. Four Monsters is word for word the same. Headlines from the list at the front of that file: "4 ENERGY DRINKS. 0 SLEEP." and "FREE HAIRCUT. SCHOOL TODAY." (its caption column still shows the older ones) | user's script file; headline choice by Claude, told the user, who can object |
| Episode 11 (folder ep14), test pictures | Independent grade 6.5 of 10. Repaired: c1 (cup below the eyes), e2 (small window no longer on the eye), f3 (floating things drift beside the face), wrapper smaller and lower on the cheek (h1, h3, i1, i2, i3). Left as the script asks: lanterns circle his head (f1), wrapper on the cheek | Claude, 2026-12-26, under the user's approval "i automatically approve whaetver you do" |
| Teacher and crush of The Free Haircut | Teacher = `1604_tea_rd`, crush = `1606_cru_qb` (samples 3 and 3) | user, 2026-12-26: "teacher 3 and crush3 sound great" |
| Episodes 12 and 13 (folders ep15, ep16), draft pictures | Independent grades 7.5 and 7 of 10 before filming. Repaired: ep15 f2 (broom pushes Leo), i3 (hands off his face); ep16 e1, e2, f2, h1, i2, i3 (crush visible, book seen flying) | Claude, 2026-12-26, small choices approved by the user |
| Repository stays public | The GitHub repository may stay public; sample pictures may be uploaded. New voice takes and passwords still never go there | user, 2026-12-26: "It's okay we'll just make it public" |
| Repairs in Episode 12 (folder ep15) while filming | 13 shots exported again because trembling Leo had a doubled face (see `studio/scenes/README.md`); h2: the dead cans topple towards the camera or sink in, they used to pass through each other | Claude, 2026-12-26 |
| Damaged pictures from the PC | 17 of 1,254 joined pictures of Episode 11 (c1, h1, h3, i1) were damaged by the PC's faulty memory and replaced. From now on every joined shot is joined twice and compared exactly | Claude, 2026-12-26 |
| Episode 11 (folder ep14), first full film | Independent grades 6.5 and 6.5 of 10. Added captions, all from the spoken words (raw white rice, a fortune cookie, gravity's fake bro, you black out, next morning, I passed). Exported again for filming: d2 (Mom beside the booth panel), f1 and f2 (cookie sits on the hand), i3 (Grandpa's hand no longer hides the brownie). Left as the script asks: wrapper on the cheek, floating things | Claude, 2026-12-26, small choices approved by the user |
| Episode 11 (folder ep14), second full film | Independent grade 6.5 of 10, under the limit of 8: cookie looks like a croissant, hand hides the tea cup. Shown to the user with this grade; he decides. Not approved yet | Claude, 2026-12-26 |
| Episode 13 (folder ep16), first full film | Independent grade 7 of 10. i1 exported again (Mom's arm came through her apron), filmed again before the next version | Claude, 2026-12-26 |
| Episode 12 (folder ep15), three more repairs | e2: the can stays in front of Leo; c1: sleeves were torn because hand directions were given in room coordinates while he runs turned by 52 degrees, and the camera now keeps pace; c2: body and head sway slowly, a quick shake doubled the face | Claude, 2026-12-26 |
| Episode 12 (folder ep15), c1, e3, f1, f2 again | c1, f1, f2: the laid table stood inside Leo and Mom, it moves back (`clear_way`); c1: bags hang from low arms, no bounce; f1: Leo's left hand no longer in Mom's cheek; e3: the can is at his mouth and both eyes stay free | Claude, 2026-12-26 |
| Episode 11 (folder ep14), c1, f1, f2, f3, g3 again | New fortune cookie (two fat pointed wings with an open seam, the old one read as a croissant); c1: the hand holds the cup at its side | Claude, 2026-12-26, after the 6.5 grades |
| Episodes 12 and 13, full films | Independent grades 6.5 (Four Monsters) and 6 (The Free Haircut). Repaired and filmed again: ep16 a1 and a2 (hair of thin strands, thick slabs looked like bricks; Leo lower in the picture so the headline does not cover the haircut), c1 (no turn into the shade), h1 (torn sleeve while waving); ep15 c1 (speed trail see-through) | Claude, 2026-12-26 |
| Episodes 11, 12, 13: finished versions | One independent grader, one scale, the finished Episode 10 among them without its name: The Free Haircut 6.5, Four Monsters 6, The Special Brownie 6, Episode 10 5. All under our limit of 8; shown to the user with the grades. Not approved yet | Claude, 2026-12-26 |
| Mixed faces at a change of expression | One picture showed both faces half visible. `ep14-16/scripts/face_mix.py` finds these pictures in scene.json and copies the next one over them; 33 pictures in the three films | Claude, 2026-12-26 |
| All three films again until each has an 8 | Every shot was graded by someone who did not build it; only the shots below 8 are rebuilt and filmed again | user, 2026-12-26 23:09 UTC: "Let's just redo them all until they get an 8" |
| The Special Brownie and Four Monsters: story too far from everyday life | New scripts proposed (acting normal at family dinner; an all-nighter that starts at 2 AM). The last lines stay. **Approved** by tapping "Use the new script" on both cards, 2026-12-27 00:28 UTC. New lines are recorded in the locked voices | user, 2026-12-26 23:12 UTC: "I don't think the brownie one and the four monsters are really that relatable. Can we make it so that it's more relatable and the pacing is better" |
| The Free Haircut, 17 shots rebuilt | Hair that is cut off is a curved lock, not a bundle of sticks. The mirror shows the haircut. The hood has a cord along its real opening. The book flies up in the picture instead of out of it. The crush stands beside Leo in the last shot | shot grades of 2026-12-26 |

- **December 26, 2026 (evening): shorter endings.** The user changed the script sheet: "the script shifted a little and a i added a trim adn was wondeirng ifd tyou could fix that for me and reflect that on the new videos". The happy moment before the end lasts at most 1.5 seconds and is cut off in the middle of a sentence; hard cut to black on the last word. The Free Haircut: "She bought it! Just walk—". The Special Brownie (second script): "Wait… I actually passed?!—", cut off by the foil. Four Monsters (second script): "You sit down. You click START—", cut off by the crash.
- **December 26, 2026 (evening, New York): new voices and the new guide for every episode after 10.** User: "Wait give me a new leo voice awnd everytbody new voice using elven lab and find voices that bvest suit them please" and "Lets change anythign eafter episode 10 so any episode after 10 we do all of trhese cahnges". So The Free Haircut is not finished with the old voices; its 11 shots with moving mouths are filmed again with the new ones (plus b3, whose face stood behind the captions). The user picks the voices by ear before any line is recorded.
- **Scenes changed to fit the guide** (Claude, same day): faces, screens and props stay out of the caption area (63 to 74 % of the height), quick zooms and knocks of the camera on the punchlines (`framed` in `studio/scenes/library/moves.py`), one thing to find on a second look per film: "0 DISHES BY LEO" on the kitchen wall, "LEO PAID IN RICE" beside the booth, "PICTURE DAY! TODAY" in the school hall. School shots get their cooler light from the shared finish kit (branch `claude/project-thread-02g625`), not from a tool of these episodes. Test runs of all three films with that kit: no faults; only the voices and the new pictures are missing. Not yet seen by the user.
- **December 26, 2026 (late evening): ElevenLabs is off again** (word from the project's main chat). New free voices are designed on the PC with Qwen3-TTS; the user picks from the samples, then the final lines are recorded: Midnight Rush, The Special Brownie, Four Monsters, The Free Haircut.
- **December 27, 2026, 00:09 (New York): the voices come from ElevenLabs after all.** User: "Let's redo the voices and let's do Eleven labs I bought the subscription". The free takes of The Special Brownie stay as a fallback only; no speaking shot is filmed with them.
- **December 27, 2026: ElevenLabs lines are in; scenes of Episodes 11 to 13 fitted to them** (45.4, 45.6 and 43.1 seconds). The lines are spoken more slowly, so every shot of The Free Haircut is filmed again too. Long shots are split in two (ep24 b4, c4, h3; ep25 e4; ep16 e4). Silences inside lines are shortened to 0.30 s (`tighten.py`), speech keeps its speed. User about filming: "Alright lets render all of these videos now beacsue we use elven labs for audio now so split them off on macbook and computer and delegate the tasks".
- **December 27, 2026, 03:58 (New York): finals without a separate yes.** Asked "can I finish all 13 films without waiting for you to approve each opening, voice and cut first?", the user answered "yes gp ajead". Nothing is posted before the user has watched it; script words stay as they are.
- **December 27, 2026, 07:45 (New York): The Special Brownie finished, not yet approved.** Independent grades: 6, 6 and 5.5 of 10 (from still pictures). 15 shots were restaged between the grades (a real cracked brownie, rice that reaches the mouth, full cheeks, Grandpa floating off the bench at the end). Shown to the user with the grade and the open points; the user decides whether it is good or gets another round. Four Monsters (12 shots) and The Free Haircut (6 shots) were corrected from their drafts before filming. Lesson: grade the drawn, moving drafts with several pictures per shot before anything is filmed.
- **December 27, 2026, 09:28 (New York): The Free Haircut finished, not yet approved.** Independent grades: 5.5, then 5.5 after e1 (run through the door) and i3 (last picture) were filmed again. Weak: the same centred hallway view from f1 to h2, the crush partly hidden at the end, scissors over the face in a1. The older version had 6.5 from another grader; the grades are not directly comparable.
- **December 27, 2026, 09:27 (New York): no people chatting in the background of any film; the music of the past films instead.** User: "Take out the customer chatting itnn the background its so useless for all of the videos and make it soit has the music in the past". Lofi of Episodes 2 to 4 as the bed, the arcade piece in the wild stretches, no room sound.
- **December 27, 2026, 10:12 (New York): Four Monsters, Zero Sleep finished, not yet approved.** Independent grade 5.5 of 10 from still pictures. Weak: nearly every shot in the same booth, the five cans crashing (i2), the still last picture (j3), g2 drinking. The user was asked for each of the three films: post it, or rebuild the weak parts.
- **December 27, 2026, 11:45 (New York): the weak parts of all three films are rebuilt before posting.** User: "Rebuild the weak parts".
- **December 27, 2026, 13:10 (New York): Four Monsters rebuilt, not yet approved.** 10 of 29 shots new: cans die and slide off the table (i2), new last picture (j3), new angles in b2, c1, c2, d1, d4, g2, i1, j1. Counter text 20% bigger inside the same row (60 px high). Independent grade 6 of 10 from still pictures. Still weak for the grader: static clock at the start (a1), same booth all film, hands and face merge in j3.
- **December 27, 2026, 14:05 (New York): The Free Haircut and The Special Brownie rebuilt, not yet approved.** Haircut: 11 of 26 shots new (hood comes off in d2, new hallway angles, new ending with Mom, crush and Leo all visible). Brownie: 7 of 28 new (phone moments show Leo, other sides of the table, Mom from below). Independent grades 5 and 5 of 10 from still pictures, before 5.5 and 5.5; each time another grader. Lesson: three rounds of new shots did not move the grade; the graders name the stiff block figures, similar talking shots and small corner tags (their row is 60 px high in the user's guide). More rounds of the same kind are not worth the filming time.
- **December 27, 2026, 16:29 (New York): no posting yet, the figures' movement is reworked first.** Asked "Post these three films, or keep working on them?", the user tapped "Rework how figures move".
- **December 27, 2026, 16:53 (New York): the new movement is approved for all three films.** User, after a before-and-after sample of three shots: "Yea this sis the type of movememnt i want this works". Whole-body poses (`studio/scenes/library/gestures.py`) and flowing movement (`acting.py`); all shots of Episodes 11 to 13 are filmed again.
- **December 27, 2026, 18:09 (New York): new opening rule.** The person in trouble is in the very first picture together with the prop, face visible, already mid-chaos; never a sign, screen or prop alone; for the first 3 seconds one caption and at most one other short text, counters only after that. User, asked whether the opening rule may change: "Yes fix it all up do whatever you need then". Applied: Four Monsters a1 (Leo behind the 2:00 AM clock instead of the clock alone), The Special Brownie a1 and a2 (red-eyed Leo with the bitten brownie), counters of all three films start after 3 s. Words unchanged; the yes does not cover posting.
- **December 27, 2026, 22:55 (New York): all three films finished with the new movement and openings, not yet approved.** Independent grades of 10, from still pictures (movement cannot be judged from them): The Special Brownie 7 (before 5), Four Monsters 5, The Free Haircut 5. On mute, fresh viewers understood each opening. Weak: Brownie: busy last picture, small counters, some hands merge; Four Monsters and Haircut: same places, repeated poses, small counters. The Brownie grader also warned that red eyes and the title can read as a drug joke to a platform. The user was asked whether they are good to post.
- **December 28, 2026, 01:33 (New York): counters 1.25 times bigger.** User: "I think we should make the little indicators ont he top right a little bigger in my opinion". Pill 75 px high (y 220 to 295; 355 to 425 while the headline shows), same in all new films. The Free Haircut has a second version with only that changed; the user decides which one is posted. Four Monsters and The Special Brownie get it when they are picked up again. A 38-second cut of The Free Haircut was started and dropped the same night: "Theres no need for a cut if its already made btw".
- **December 30, 2026 (New York): Four Monsters is improved until it reaches 8, then shown; no posting.** User, asked "Do you want me to improve Four Monsters next, so it reaches 8 before you post it?": "yea do yhsay irght now for me pelas e". From existing pictures: headline "2 WEEKS TO STUDY. STARTED NOW.", study books in plastic (wrap.py), counters 1.25 times bigger, captions off the laptop screens (crop.py), "start what?" no longer shown early. Fresh viewer with the weights of the ratings doc: 7.1 (The Free Haircut 8.0 in the same sitting); weak: first 5 seconds 6.5, fun to watch 5.5. So six shots are filmed again without new voice lines (bundle 008): a1 Leo rips the wrapped book open, i2 five countable cans, i3 face on the keyboard and G keys fly out, j1 clock 8:00 PM, j1 to j3 a readable G on the forehead.
- **December 31, 2026 (New York): Four Monsters is posted; the six new shots are not filmed.** User: "Go upload a video now the next one and jujst put it up on both isntagram and tiktok". The coordinator reports that `Four_Monsters_Zero_Sleep.mp4`, the version before the better cut, went live on TikTok and Instagram. Bundle 008 and `Four_Monsters_better_cut` stay saved; film them only if the user asks for a new version.
