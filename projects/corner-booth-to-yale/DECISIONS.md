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
| Scripts of Episodes 15, 17 and 18 | Source is the user's Google Sheet of 2026-12-26 (tabs Full Scripts, Claude Render Config, Claude Import Shots); it replaces the older script files | user, 2026-12-26: "use these scripts now or try to" |
| Episode 15 (folder ep15_translator, The Unpaid Translator) | Headline "16 YRS OLD. $600 OFF RENT." from the Render Config, because the other version in the sheet gives away the ending. "AC" is recorded as "A-See" | Claude, 2026-12-26 |
| Landlord of Episode 15 | Look is a proposal (`landlord`, `landlord_pale` in `cast_new.py`: green suit, big moustache, red face when furious). Three voices p, q, r are prepared for the user to choose by ear | open |
| Episode 15 (folder ep15_translator), test pictures | Independent grade 7 of 10. Repaired after it: pennant falls beside Leo and stays crooked, egg roll with less napkin and more ice, Mom grips his jacket lower, paler landlord, banner off the AC, open hand. Not graded again; the finished film is | Claude, 2026-12-26 |
| Episode 17 (folder ep17_page, What Page Are We On?) | New classroom (`places_school.classroom`), teacher and voices as approved for The Free Haircut. The receipt total is $42.35. Test pictures checked by Claude only, no outside grade yet | Claude, 2026-12-26 |
| Episode 18 (folder ep18_question, Question One) | Same classroom with the sign AP EXAM TODAY, Leo writes with a yellow pencil and Devon with a green one so the two papers stay apart. Test pictures checked by Claude only, no outside grade yet | Claude, 2026-12-26 |
| Episodes 15, 17, 18 fitted to the user's guide of 2026-12-26 | Classrooms blue-grey, and the school hallway too from Episode 15 on; the restaurant stays warm. Fast zooms, hit shakes and room for the captions come from `studio/scenes/library/kinetics.py`. Hidden jokes: 15 "Section 10: no donkeys" in the lease, 17 the phone with 14 missed calls, 18 the board "$12.95 crab rangoon ÷ 2 egg rolls = X". Leo keeps his approved open blue jacket with gold trim in every shot; the guide says zipped, asked, not answered yet | User's guide, done by Claude, 2026-12-26 |
| Leo's jacket, Episodes 15, 17, 18 | Stays open over the white shirt | User, chose "Keep it open" on the decision card, 2026-12-27 |

## 2026-12-27: the pipeline guide, for every episode after 10
| Point | Valid now | Evidence |
|---|---|---|
| Scope | "any episode after 10 we do all of trhese cahnges". Episodes 9 and 10 stay as they are | user, 2026-12-27, project chat |
| Texts, sound, camera moves, checks | New shared kit `studio/finish/`, numbers in its `rules.py`. It replaces the copies in the episode folders | user's guide, 2026-12-27 |
| No end card, no Follow screen | Replaces every earlier end card for Episode 11 and later. The film ends on the last word | user's guide, 2026-12-27 |
| Music | A driving beat without a break under Episode 11 and later. Replaces "no hip-hop beats" there. The user has not judged the new beat yet | user's guide, 2026-12-27; beat by Claude |
| Before a final | The user says yes to the muted opening and the picture pairs around each cut | user's guide, 2026-12-27 |
| Leo's jacket, zipped or open | **Open**, decided by the user (see the line above) | user, 2026-12-27 |

## 2026-12-27: Episodes 21, 22, 23, 25, 27 and Big Game, Small Ring (folder ep21-27)
| Point | Valid now | Evidence |
|---|---|---|
| Start | Several episodes are built at the same time | user, 2026-12-27: "Lets start building several episodes once" |
| Words | Source is the user's Google Sheet of 2026-12-27, not one word changed. 22, 23 and 27 are final. The line fixes for 21, 24, 25, 26 and SP-04 are only suggestions until the user says yes | user's sheet; suggestions of the pipeline thread |
| Not built because of open fixes | 25 d2 to d4 (which teacher takes the phone), SP-04 b1 to b3 (picture at 0:02), all of 24 and 26 | open |
| Headlines | Taken from the sheet's captions: 21 "LOCKED IN. PARTY OF 40.", 22 "FIRED BY MOM—IN A VIDEO GAME.", 23 "98%. MOM WANTS THE OTHER 2.", 25 "NO PHONES. MOM FOUND A WAY.", 27 "ACT COOL. DIFFICULTY: MOM.", SP-04 "DIAMOND RING IN 300 WINGS." | Claude, 2026-12-27, easy to change |
| New people | Proposals: `miller`, `babyleo`, `crushdad`, `beau`, `bride` in `cast_new.py`, football fans in `stage.py` | open, not approved |
| Mom in Episode 22 h1 | Open palm for "stop" instead of the raised finger of the sheet, because the finger looked like a rude gesture on a blocky hand | Claude, 2026-12-27 |
| Voices | ElevenLabs, recorded by the voice thread, not the free voices | user, 2026-12-27, as passed on by the voice thread: "Let's redo the voices and let's do Eleven labs I bought the subscription" |
| Test pictures | Outside grade 1 (all 157 shots, stills only): film averages 21 7.5, 22 8.0, 23 7.8, 25 7.9, 27 7.7, special 7.3; 49 shots under 8. Repaired. Outside grade 2 (53 repaired shots): 21 at 8 or more, 32 under 8, mostly 7. About 30 repaired again and checked by Claude, outside grade 3 (35 shots): 19 at 8 or more, 16 at 6 or 7. Those 16 repaired and checked by Claude (new close-fitting apron in 22). Motion is graded once the real voices set the lengths | Claude, 2026-12-27 |
| Which episodes | Only 22, 23 and 27 are finished now, on the PC. 21, 24, 25, 26 and Big Game, Small Ring wait for the user's word | user, 2026-12-27: "Whatever is beign runned now we will do it and then stop it after everythign is done", read this way by the coordinator |
| Real voices, 22, 23, 27 | Lengths from the recorded ElevenLabs takes: 40.50 s, 43.83 s, 43.67 s. Mouths follow the measured words | done, 2026-12-27 |
| Grades in motion, 22, 23, 27 | Outside grade 1: 7.6, 7.4, 7.3, with 35 of 79 shots under 8. All 35 repaired. Outside grade 2: 22 of them at 8 or more, 13 at 6 to 7. Those 13 repaired again and checked by Claude only | done, 2026-12-27 |
| Staging grades, 22, 23, 27 | Outside look at whole films, asked for because arms, props and hidden text went wrong: 6.5, 7, 7. 41 shots repaired. Second outside look at those: 7.5, 7.5, 7. The 11 weakest (22 e1; 23 f1, f2, f3, g2, i1; 27 h1, e1, d2, d3, e3) repaired again and checked by Claude only. The remaining sevens are filmed as they are | done, 2026-12-27 |
| First film test, 22 | All 24 shots looked at next to their drawings: brightness 94 to 105%, 23 good. h1 staged again, Mom's raised arm looked loose from her body | Claude, 2026-12-27 |
| No customers chatting, 22, 23, 27 | No chatter in the background. The other room sounds, voices and effects stay. The room sound without chatter comes from the finish kit (made for Episode 14); the murmur of the aunties in 23 d3 is taken out | user about Episode 14, 2026-12-27, 14:25 UTC: "Take out the customer chatting itnn the background its so useless", and 14:27 UTC for all videos: "make it soit has the music in the past in the past videos inm th ebackground not whater we havbe right now please". So the music of the earlier videos comes back, from the finish kit |
| First film test, 23 | 28 of 29 shots good. e2: the counter cut through the teacher, now he walks in in front of it. 22 h1 framed again so that Mom's whole hand is seen | Claude, 2026-12-27 |
| Episode 22 finished | 40.5 s, check 0 faults, outside grade of the whole film 7.5. The FIRED screen flips once instead of five times (`scripts/calm.py`), because fast full-screen flashes are hard on the eye. Waits for the user to watch it, not posted | Claude, 2026-12-27 |
| Episodes 23 and 27 as whole films | Outside grades 7.5 and 7. Five shots built and filmed again: 23 f3 (tray through the fist), 23 d3 (an arm through an auntie), 27 h1 (the wipe missed the forehead), 27 c1 (Leo stood in the table), 27 e1 (menus on the wall too early). Three captions of 27 stand at the top (`UP` in `scripts/mk_ep27.py`), because they hid the baby photo that is the joke | Claude, 2026-12-27, outside graders |
| Episodes 23 and 27 finished | 43.8 s and 43.7 s, check 0 faults each. The five repaired shots were looked at by the builder, the whole films were not graded a second time. Wait for the user to watch them, not posted | Claude, 2026-12-27 |
| Known faults in 22, 23 and 27 | Repaired after they were finished: 22 e1 (the grab went by too fast; now both pull on the controller, 1.73 s instead of 1.33 s, d2 is shorter by the same time), 23 d3 (a sleeve through a sleeve), 27 e2, f3 and g2 (Leo's back, floating hands, an arm on the table), and in the edit a punch-in in 22 c2, 23 h1 and 27 d3 and one more caption at the top. Not a go-ahead for new films or for posting | user, 2026-12-27: "yea just fix everything" |
| Version 2 of 22, 23 and 27 | 40.6, 43.8 and 43.7 s, check 0 faults each, files `Leo_EpNN_.._v2.mp4`. Five new shots filmed on the MacBook and looked at by the builder, no new outside grade. Wait for the user to watch them, not posted | Claude, 2026-12-27 |
| Text and captions | Papers, photos and phones stay above the caption band (64 to 74% of the height): move the camera target down, not the caption | Claude, 2026-12-27, outside grader |
| Sounds of people | `gasp`, `slow_clap` and `angel_choir` are made by code, so 23 and 27 use `record_scratch`, `cheer` and `dreamy_harp` instead. The user said the new voices "will sound empty without any background" | Claude, 2026-12-27, follows the finish kit |
| Finishing 22, 23, 27 overnight | Finish the films without a separate yes to each opening, voices and cut. Nothing is posted before the user has watched it. Script words stay as they are | user, 2026-12-27, 08:58 UTC: "yes gp ajead", to the question "can I finish all 13 films without waiting for you to approve each opening, voice and cut first?" |
| Episodes 24 and 25: new words | The user rewrote both rows of the Google Sheet shorter (35.0 s test cut, 88 words). That settles the open points of the first script check. 35 s wins over the 38 to 44 s of the rulebook for these two | user, 2026-12-27, 21:39 UTC: "Lets now make episode 24 and 25 and look at the google sheet it has been rewriten to be shorter" |
| New figure movement | Episodes 24 and 25 use `acting.py` and `gestures.py` (`LIFE = True` in `plan.py`) | user, 2026-12-27, 21:53 UTC, about the sample: "Yea this sis the type of movememnt i want this works" |
| Cast of 24 and 25 | 24: the statistics teacher is Mr. Miller, the interviewer is the approved alum, the hipster and the adult customers are new. 25: Ms. Parker is the approved hall teacher, Mom speaks through the school loudspeaker | Claude, 2026-12-27, the new figures are not approved by the user yet |
| Outside grade of the shots of 24 and 25 | First 7 and 6.5: 24 of 56 shots under 8. After the repair 11 under 8, those were repaired once more and looked at by the builder only | Claude, 2026-12-27 |
| Break after these films | Finish 24 and 25, then stop and look at everything again. 21, 26 and SP-04 are not started | user, 2026-12-27, 22:45 UTC: "After all the videos you create now lets take a break adn revaluate everything because retention is now at an all time low and my hooks are an all time low too" |
| New opening rule | Whoever is in trouble is in the very first picture together with the prop, face visible, already mid-chaos. Never a sign, screen, photo or prop alone, no whip-pan. For the first 3 s one caption and at most one other text, counters come later. Test the first 3 s on mute with a fresh viewer. Openings since Episode 4 with a face kept 61 to 73% of the people, those with a screen or object 42 to 59% | user, 2026-12-27, 23:09 UTC: "Yes fix it all up do whatever you need then", to the question if the opening rule may change |
| New openings of 22, 23, 24, 25 and 27 | 22 Mom grins over the FIRED screen beside Leo, 23 Leo with the 98 and Mom glaring, 24 Leo with his poster and the whole line behind him, 25 Leo under the loudspeaker while the class laughs, 27 his crush laughs at the photo. Spoken lines unchanged. Two mute tests: second one 7, 7, 5, 6, 6 of 10; the viewer named who is in trouble and why in all but 24, which then got a poster that can be read (not tested again) | Claude, 2026-12-28 |
| Everything stops | Filming and all work on 24 and 25 stop. 22, 23 and 27 are finished as v3 with the new openings and not posted by this work | user, 2026-12-28, 04:42 UTC: "Alright stop on my mac and we'll stop with everythign right now" |
| Rewritten openings of 22 and 23 | The two rewrites in the script document are approved, with their titles and three new lines: 22 "Dishes! Now! Pause it!" and "Mom, it's online! I can't pause it!", 23 "Ninety-eight? Where's the other two?". Both films are finished as v4 and not posted. 24, 25, 27, 21, 26 and SP-04 stay paused | user, 2026-12-28, 05:46 UTC: "ASlright these arer all good lets hvae 3 videos done by tronight" |
| How the new openings were made without filming | 22: the old first picture is out, Mom shouting at Leo comes first; Leo gets a scared face and a talking mouth on filmed pictures (`scripts/face.py`). 23: Mom's mouth moves with the new line. A fresh viewer on mute understood both: 23 got 8, 22 got 7 twice. After that Mom's arm, which ran into the wall in the first three pictures of 22, was repaired, and that version was not graded again | Claude, 2026-12-28 |
| Bigger counters | The counters at the top right are a quarter bigger in every new film: 75 pixels high instead of 60, y 220 to 295, right edge x 1000; y 355 to 425 while the headline shows. 22 and 23 are v5 with it | user, 2026-12-28, 06:33 UTC: "I think we should make the little indicators ont he top right a little bigger in my opinion" |
| Opening of 22, second version | The bank heist with a police car, a BUSTED bar and climbing money runs above Leo and Mom for the first 4.8 s, greasy trays stand on the table, Mom takes hold of the controller. Six new viewers on mute: 6.5 for the version before, then 7 five times, so under the mark of 8. All understood who is in trouble and why. What they still miss: a game picture in which the police really catch up, real dirty plates, a bigger grab for the controller (all need filming), and no headline that repeats Leo's line (user's choice) | Claude, 2026-12-28 |
| Rewritten opening of 27 | Built from filmed pictures (`scripts/face27.py`): Mom holds the baby photo out to his laughing crush, Leo reaches for it; then the old first picture; one new voice line. Two versions, two new viewers on mute: 6.5 and 6.5, so under the mark of 8. Both understood who is in trouble and why. What is missing: an escalation inside the first 3 s, one clear grab and faces that change (needs filming). Stopped here as agreed; the finished v3 is untouched. `mk_ep27.py` holds the draft; its check still has one fault (background sound under Mom's line) | Claude, 2026-12-28 |
