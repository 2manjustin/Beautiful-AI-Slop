# What the four production chats said after (or outside) exports 01 to 04

Snapshot: 2026-12-23, about 06:32 UTC (01:32 user time). All times are UTC. The chats were still running then.

- "Seen in chat" means a chat reported it. Nobody has checked it from this repo. The files are on the user's PC.
- `P` = `D:/AI slop for claude`. `L` = `P/render_work/swarm/look4`. `T` = the same `look4` folder in the Windows temporary folder (`C:/Users/<user>/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4`).
- Authority uses the words of `migration/EXTRACTION_SCHEMA.md`. User quotes keep their spelling.

## Most important

1. **Production is still paused** (EXP-02-S-014). No "continue" was given up to the snapshot.
2. **The current Blender kit is on its way to GitHub** on branch `kit/blender-video-kit`. It was not there at 06:31.
3. **Export 02 cannot render new shots by itself.** Its look code imports files that are in no export or only in others.
4. **A complete Episode 3 was already sent to the user**, with a request not to upload it until the fixed captions version arrives.

## 1. "Video rendering model selection" (export 02)

| Id | Fact | Authority | Changes |
|---|---|---|---|
| CHAT-VIDEO-01 | Pause still stands. The chat offered "continue" or "just finish Episode 3"; the user chose neither. Requests to copy and upload the kit are not permission to render or make voices. | user_approved | confirms EXP-02-S-014 |
| CHAT-VIDEO-02 | 06:26: "PUT IN REPO I NEED IT AL LTHERE just so i cna learn from it". | user_approved | new |
| CHAT-VIDEO-03 | 06:29: "at the end of the day this repo has all the tools nesseary to create more and more videos, vereses having the videos themsleves, we should learna nd tgrade form the program and the code". | user_approved | new; sets what belongs in the repo |
| CHAT-VIDEO-04 | 06:25: "Copy the kit". Done: `P/project_backup/current_kit_2026-12-23/E4/`, 8,540 files, 2.1 GB, all identical to the originals. It loads without the temporary folder. | implemented_verified (seen in chat) | new |
| CHAT-VIDEO-05 | Branch `kit/blender-video-kit`, from `main`, folder `blender-kit/`: about 3,370 files, 422 MB, none over 50 MB. Holds kit, Episode 4 cast and places, 9 Blender scenes, shot examples, light and grade code, render and studio scripts, quality pictures. No videos, no user recordings. | implemented_unverified | new; upload was running |
| CHAT-VIDEO-06 | Eight helpers are adding folders to that branch: `voice/`, `sound_and_captions/`, `story_and_publishing/`, `quality/`, `setup_and_render/`, `characters_and_sets/`, `new_episode/`, `code_review/`. | implemented_unverified | new; still running |
| CHAT-VIDEO-07 | Last import check of the kit (06:31, 195 files): still missing `common` (it is in `P/VoiceStudio/scripts`), and the packages `torch` and `whisper`. `stage3.py` in `E2_v3/b7c` does not parse. Old scripts still hold fixed `C:` and `D:` paths. | implemented_verified (seen in chat) | new |
| CHAT-VIDEO-08 | Episode 3 was sent at 05:23: `P/samples/ep3_final/episode3_final.mp4` (39.5 MB), phone copy, cover, titles, captions, hashtags. The chat then asked the user to hold off uploading until the fixed version. The user has not commented on the film. | implemented_verified (seen in chat) | adds to EXP-02-S-003 |
| CHAT-VIDEO-09 | Fixed captions version: `P/studio/build/ep03/final/ep03.mp4` (983 frames, 1080x1920, same sound). Still to do: look at the caption sheet, "DEGREES?!" alone for about 1 s, **remake `ep03_phone.mp4` (it is cut off)**, copy to samples, send. | implemented_unverified | adds to EXP-02-S-003 |
| CHAT-VIDEO-10 | Before posting Episode 3: the chat warned that "geeked", "sober" and "skunk" may limit reach. The user has not answered. Script words stay as they are. | unresolved | new |
| CHAT-VIDEO-11 | Episode 4: finals passed h1, h2, h3c. h3a has all 58 frames but no final check. h3b 17 of 46 raw. c8a 15 of 24 (1-15 good, 16-24 to repair). c9 waits for a repair. c8c needs a new pose. All other c shots and all voices are open. | implemented_unverified | adds to EXP-02-S-004 |
| CHAT-VIDEO-12 | Episode 4 fault: Leo's resting hands cut into his cuffs. Plan: one shared resting-hand pose (`L/E4_v3/shared/rest_hand.py`). Yardstick: only a hand going through the cuff in a held pose, or a fault visible at normal size, stops a shot. | proposed | adds to EXP-02-S-004 |
| CHAT-VIDEO-13 | Leo's Episode 4 takes exist in `L/E4_v3/leo_voice`. Nobody approved them. The user stopped the voice and sound helpers. Do not restart them without the user. | implemented_unverified | adds to EXP-02-S-004 and S-005 |
| CHAT-VIDEO-14 | Label error, confirmed by its author: EXP-02-K-051 "Natural speed only" is a **current rule**, not a rejected one. The date in EXP-02-K-001 has a typo ("02-22"). | implemented_verified | corrects EXP-02-K-051, K-001 |
| CHAT-VIDEO-15 | The test folder `D:/gputest_633886` remains. A delete was refused. Leave it. | implemented_unverified | new |

### Which files are current (CHAT-VIDEO-16, the chat's own statement, implemented_unverified)

| Need | Current | Not current |
|---|---|---|
| Kit | `T/E4/motion/kit` (loads through `kit_env.py`; take the whole folder) = the copy in CHAT-VIDEO-04 | `T/N`, `N2`, `S2`, `S5`, `E2`; `project_backup/episode2_look` to `episode4_look` |
| Cast and places | `E4/cast/cast_ep4.py`, `E4/places/places_ep4.py`, each with `tex/` and `NOTES.md` | |
| Shot examples, reviewed | `L/E3_v3/m7/ep3_motion.py`, `L/E3_v3/motion/e3.py` (need `ep3.py`, `props_ep3.py`, `cues3.json`, `E2_v3/b7c/tuck.py`) | |
| Shot examples, newest but unreviewed | `L/E4_v3/n3/` (`ep4.py`, `c3m.py`, `lips.json`), `L/E4_v3/m8/c8m.py` | |
| Light and grade | `L/BEAUTY/` (`beauty.py`, `beauty3.py`, `dress.py`, `post.py`, `post3.py`), `L/E2_v2/look.py`, `L/E4_v3/look4.py` | |
| Rendering | `L/farm3/` (`final3.py`, `farm3.py`, `run3.py`, `make.py`, `parts3.py`), `P/studio` | |

`render_farm/farm.py` and `farm3/workers.json` hold the Mac's address. Mask it before any push.

## 2. "AI voice creation app" (export 01)

| Id | Fact | Authority | Changes |
|---|---|---|---|
| CHAT-VOICE-01 | 06:20: "Not now" to copying the big Blender work folder (54 to 60 GB). | user_approved | new; a delay, not a permanent no |
| CHAT-VOICE-02 | 06:21: "no need to store te actal videso i think thats much, rather you need to import eveyrhyign thats nesseasry to creat e video". | user_approved | new |
| CHAT-VOICE-03 | 06:29: "Go ahead" to a smaller package for `migration/local-environment`: 39 sound effects, the missing pieces, links to files already in exports 01 and 02, and a setup guide. It was being built. | user_approved (package), implemented_unverified (result) | new; still running |
| CHAT-VOICE-04 | **Possible clash:** another chat on the PC, "Local session (from a project)", is making an export for the same branch. The voice chat was asked to pause its push. No answer was seen. | unresolved | new |
| CHAT-VOICE-05 | Mom's voice recipe needs `P/VoiceStudio/voices/unused/mom_no_accent`. `voices/mom/voice.wav` now holds the accented voice, so a rerun from it gives a different result. | implemented_verified (seen in chat) | corrects EXP-01-P-004, W-002, K-032 |
| CHAT-VOICE-06 | Small: EXP-01-K-011 cites line L1052, the figure is at L1044. EXP-01-P-001 answers the open question in EXP-02-P-012: Leo 04 came from description number 4. | implemented_verified (seen in chat) | corrects EXP-01-K-011, EXP-02-P-012 |
| CHAT-VOICE-07 | Test from a slimmed copy of the Episode 4 kit: 20 of 21 scenes built. Scene 6d only needed more time (82 s). Scene 2 failed with "Not freed memory blocks"; a rerun was started, result not seen. No picture was rendered. | implemented_unverified | new |
| CHAT-VOICE-08 | The kit can redraw the `face_K*` pictures. The five `torso_*.png` base pictures (GIRL, GRANDMA, GRANDPA, MOM, TEEN) must be kept. | implemented_verified (seen in chat) | new |
| CHAT-VOICE-09 | `studio/scripts/build_audio.py` and `lib/tts_local.py` need `P/VoiceStudio/scripts` and hold fixed PC paths. The 39 sounds in `P/studio/assets/sfx` are in no export. | implemented_verified (seen in chat) | adds to EXP-02-S-007 |

The reference voices' origin was asked in this chat's inbox at 06:31 (AI-made or from the user's recordings?). No answer was seen (CHAT-VOICE-10, unresolved). All 21 user messages in the chat's own list match export 01; no missing voice decision was found.

## 3. "Continue brick sitcom renders" (export 03)

| Id | Fact | Authority | Changes |
|---|---|---|---|
| CHAT-RENDERS-01 | Final export 03 commit is `2ef6795`, not `ffb45b2`. This branch already contains it. | implemented_verified | replaces the old hash |
| CHAT-RENDERS-02 | 06:27, asked about copying 369 old Blender scenes: "not now, the repo should cosnsit of the tools to create". | user_approved | new |
| CHAT-RENDERS-03 | Those 369 scenes (8 to 9 GB) exist only in the temporary folder. **No cleanup tool should run on that PC.** 451 code and note files found only there were copied to `P/migration_export_03/at_risk_copies/temp_only_code`. | implemented_verified (seen in chat) | adds to the at-risk list |
| CHAT-RENDERS-04 | Branch `tools/video-studio` **will not exist**. The chat stopped in favour of `kit/blender-video-kit`. It will test that branch from a fresh copy and asked the user not to merge it before then. | implemented_verified (seen in chat) | new |
| CHAT-RENDERS-05 | Export 02 approvals that say too much, by a second reader: A-018 (stills only, not the film), A-019 (first look only), A-022 (16 of 39 sounds), K-040 (only the screaming), K-056 (A chosen only because B was noise), K-058 (only English captions), W-008 (cover A, not the method), P-036 and P-037 (supplied, never approved). Unclear: K-031, K-033. | proposed | limits those EXP-02 entries |
| CHAT-RENDERS-06 | The older repo `brick-sitcom-rebuild` (`0587ccb`) must be kept. Export 04 points to 246 of its files. | proposed | new |
| CHAT-RENDERS-07 | Advice, not decided by the user: do not merge pull requests 1 and 2. Number 2 has an older `STORY_RULES.md` and three full videos by other creators, one showing account details. Its 60 to 90 s ideas clash with the 35 to 45 s rule. | proposed | new |
| CHAT-RENDERS-08 | Outside every export: `AI SLOP TIME` on the desktop (4.2 GB, another video engine), and `leos-quest` and `yale-quest-kit` in the app's workspace folder. Not opened. | unresolved | new |

## 4. "Character creation refinement" (export 04)

| Id | Fact | Authority | Changes |
|---|---|---|---|
| CHAT-CHARACTER-01 | 06:28: "the improatntn thign aboutt this is that the repo has the tool tgo creat emore and more videos and succeed". | user_approved | new |
| CHAT-CHARACTER-02 | EXP-04-K-040: three "not kept" values are 1.03 (OptiX), 1.04 (1440) and 1.14 (1280). | implemented_verified (seen in chat) | corrects EXP-04-K-040 |
| CHAT-CHARACTER-03 | EXP-04-D-013: the grades for C came from C's own builder, so they are not independent. EXP-04-K-007: 12/24 frames per second was Claude's idea, not the user's. | implemented_verified (seen in chat) | corrects EXP-04-D-013, K-007 |
| CHAT-CHARACTER-04 | EXP-04-F-220 is in the temporary folder although it is marked not at risk. F-221 is an identical copy. | implemented_verified (seen in chat) | corrects EXP-04-F-220 |
| CHAT-CHARACTER-05 | Export 02 was set to REQUIRES REVIEW in the staging registry (`c23ae09`). Exports 01, 03 and 04 are READY. The missing look modules were all found on drive D. | implemented_verified (seen in chat) | registry status |

Missing modules, newest by date (not proof of use):

- `L/BEAUTY/`: `beauty.py`, `dress.py`, `post.py`. `L/farm3/farm3.py`. `L/E3_v3/props_ep3.py`.
- The kit copy, `motion/kit/`: `kit_env.py`, `props_day.py`, `props_desk.py`, `studio_build.py`, `grade_a.py`.
- `P/project_backup/episode4_look/cast/kit/skill/scripts/`: `brick_engine.py`, `figure_b.py`, `figure_sculpt.py`, `hairshell.py`, `newhair.py`, `props_a.py`, `room.py`, `move_kit.py`.
- `L/E2_v2/`: `ep2.py`, `acts_ep2.py`, `props_ep2.py`, `room2.py`, `look.py`; in `motion/`: `ep2_motion.py`, `contacts.py`, `mandarin.py`. `L/E2_v3/`: `beauty_v3.py`, `look.py`, `props.py`.

## Still running at the snapshot

1. Upload of `kit/blender-video-kit` and its eight helpers, then a joint check.
2. The package for `migration/local-environment`, plus the possibly competing one.
3. Two separate fresh-copy tests of the kit, waiting for the push. A test picture needs the user's word, because production is paused.

## Open questions for the user

- Carry on with production, or finish only Episode 3?
- From EXP-02-S-011, still unanswered: the name "Golden Lantern", baby shaking in Episode 4, stickers and poster, profile picture, second Episode 4 look, second MacBook, the old copy on C.
- Do the older projects count (Higgsfield videos, Open Skydive, "Making It Out of the Hood")?
- Pull requests 1 and 2: close, hold or merge?

## How complete the reading was

**Truncated.** Newest pages of all four chats were read. Each chat's own list of user messages was compared with its export.

- Video chat: read 05:23 to 06:32 on 23 December, with a gap 05:49 to 06:13 covered only by its summary. Earlier work relies on export 02's `originals/plans/REVIEW_LOG.md`.
- Voice chat: read 22 December 20:39 to 23:15 and 23 December 05:48 to 06:32, with a gap 05:52 to 06:14.
- Renders and character chats: only the newest pages. Older pages were not read in full.
