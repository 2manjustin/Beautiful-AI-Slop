# Lessons from faults that really happened

Read this before you start a new video. Each line is one fault: how it was noticed, why it happened, what fixed it, and which program finds it now. "Nobody" means no program finds it: see `NOT_CAUGHT.md`.

**Sources.** LOG = `render_work/swarm/look4/REVIEW_LOG.md`. EARLY = `REVIEW_LOG_early.md` in export 02 (`originals/plans`). K-numbers are entries in the `KNOWLEDGE.md` of exports 01 to 04. f = frame. The causes are taken from these logs; only the elbow flip and the cuff fault were measured again for this folder.

## The ten that cost the most time

1. Look at the frames with the most bent arms at full size, before the big render.
2. Do not add lamps to the approved light.
3. Never let the builder give the final grade.
4. Give every build its own folder and code. Never write over a passed one.
5. Check that you grade the newest file.
6. Change one thing at a time when you look for a cause.
7. Save the user's likes and dislikes about voices. No program can guess them.
8. Check the whole film once more after every shot has passed.
9. Do not push shouts through automatic loudness after mixing.
10. Play every file that goes to the user from start to end.

## Arms and hands

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| Arms flipped over in 2 or 3 frames. Episode 2 shot 3 f44-46; episode 3 shot 5b f63/64 | Reviewer, frame by frame | Two poses far apart with too few frames between them | Spread the turn over 8 to 10 frames (LOG, K 02-036) | `elbow_check.py` found shot 5b. A flip over three or more frames can slip through |
| Hand stuck out through the sleeve cuff. Episode 2 shots 3 and 7c; episode 3 shots 2b, 6 and 7; episode 4 clip 9 | Only at full size. Small previews hid it, and passed shots had to be withdrawn | Wrist bent too far for the sleeve | Straighter wrist, or repair only the bad frames (LOG, EARLY) | `cuff_check.py`, for Leo only |
| Hand went through the collar of the trash bag. Episode 2 shot 9a f10-45 | Seen in the full picture | The hand was checked against the sleeve but not against the bag | Repaired only those frames (LOG) | `contacts.py`, if you name the bag |
| Elbow bent the wrong way. Episode 1 clip 4b f41-48 | Reviewer on the small test | Arm pose solved to the wrong side | New arm pose (EARLY) | `elbow_check.py` only if it also flips |
| Sleeve torn or folded through itself at the shoulder. Episode 1 clip 4b f31-48 | Reviewer called it harmless on the small test, then refused it at full size | Extreme arm pose | New render of those frames (EARLY) | Nobody |
| Arms or things that point at the camera became big blurred blocks | Reviewer | Too close to the lens | Keep arms and props beside the lens (K 04-026) | Nobody |

## Props

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| Steam came out through the wall of the cup. Episode 3 clip 2 f118-122 and f135-141 | Found in the final; the reviewer had missed it in the test | The path of the steam was not tested against the cup | Move the steam, look at every frame (EARLY) | Nobody |
| Steam looked like dark smoke. Episode 1 clip 6 | Reviewer | Too thick and too grey | Thinner and lighter (EARLY) | Nobody |
| Pencil eraser touched the cheek. Episode 1 clip 2 f189-195 | Reviewer, small test | Hand swing not tested against the face | Wider swing (EARLY) | `contacts.py`, if set up |
| The bag was never handed over. Episode 1 clip 4b | Reviewer | The movement stopped too early | Finish the hand-over, both hands on the bag (EARLY) | Nobody |
| Plate floated for 51 frames. Episode 1 clip 6 | Reviewer, round 2: it was right in round 1 | A repair broke something else | Look at the whole shot again after every repair (EARLY) | Nobody |
| Cup bands at the mouth looked like a big frown. Episode 2 clip 5 | Reviewer | The pattern stood where a mouth is | Turn or lower the cup (EARLY) | Nobody |
| Hand never touched the book it closed. Episode 4 clip 5 | Reviewer | No contact check | Lead the hand to the cover (EARLY) | `contacts.py`, if set up |

## Light and colour

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| Faces burnt out, and the user complained about the quality | The user | Extra lamps on top of the approved light | Use the approved light only (K 02-037) | `finish_kit.py check` |
| Foreheads burnt near one lamp. 255,255,219 with it, 165,121,84 without | Reviewer | The main lamp stood too close | Turn off one lamp at a time, then change only the guilty one (K 03-021) | `finish_kit.py check` |
| Faces too dark. Episode 2 stills 5 and 6 | Measured beside an approved still (.54 against .72) | No light from the camera side | Soft light on the people, apart from the room (EARLY, K 03-020) | `finish_kit.py check` |
| Faces turned pale in moving frames | Reviewer | Faces were switched on and off, so the motion blur had no past to work with | Keep one face and change only its picture: `oneface.py` in `E4_v3` | Nobody |
| Speckles on bright screens | By eye | Too few samples | 48 samples (K 04-022). 8 samples are only for tests (K 02-062) | `flicker.py` can show it |
| Police light close to three flashes a second | Flash counter | The light turned too fast | Slower turning light | `flash_check.py` |
| Large pink areas after moving to the Mac | By eye | Picture series are not packed into the scene file | Use `portable.py` first (K 02-063) | `frames_check.py` |

## Faces and acting

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| Grin while speaking. Episode 1 clip 5 | Reviewer | A mouth picture with closed teeth was used for talking | Mouth shapes that follow the voice (EARLY) | Nobody |
| Leo smiled through "Oh no" | Reviewer | Expressions were missing in `timing.json` | Always carry the expressions over (K 04-031) | Nobody |
| Eyes looked at the camera or into empty space. Episode 1 clip 1 | Reviewer | No target for the eyes | Give every look a target (EARLY) | Nobody |
| Face frozen for more than 3 seconds. Episode 1 clip 5 | Reviewer | No blinks or small moves planned | Blinks, small nods, brows (EARLY) | Nobody |
| Brows hidden under the hair | Reviewer | Fringe too low | Lift the brows or the fringe (EARLY) | Nobody |

## Camera and staging

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| The still got 8, the clip got 4 | Reviewer | The camera chased Nai Nai behind a booth and snapped | Fix the end of the camera move; look at 6 or more frames of each clip (K 04-027) | `frames_check.py` sees only a hard snap |
| Seated people went into each other | Reviewer | Closer than about 2.5 units | 2.5 to 2.7 units apart, 3.4 when they cheer (K 04-026) | Nobody |
| Push-in moved the twitching eye out of the picture. Episode 4 clip 5 | Reviewer | The camera aimed at the head, not the eye | Aim at what matters (EARLY) | Nobody |
| Grandpa from behind shows a wedge of hair | Reviewer | The hair was made for the front | Do not show Grandpa from behind (K 04-024) | Nobody |
| Everyone stared at the camera, not at Leo. Episode 4 clip 8 | Reviewer | Group posed one by one | Pose the group in the real shot (EARLY) | Nobody |

## Captions and panels

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| The YALE ODDS box lay over Leo's face at the end of episode 2 | Only in the check of the whole film | Each shot had been checked without its panels | Moved the box; check the film with all panels (LOG) | `film_check.py`, with a face track |
| Captions behind the buttons of the app | Measured | Placed for an empty screen | Bottom of the text no lower than .80 of the height (EARLY) | `qa_check.py`, `film_check.py` |
| Panel covered the tape and edge of the pennant. Episode 1 clips 1 and 2 | Reviewer | Panel placed without the real picture | Look at each panel on a real frame (EARLY) | Nobody |
| "DEGREES?!" stands alone for a second in episode 3 | Main chat, on the finished film | Line broken at a bad place | **Still open** (LOG, 00:40) | Nobody |

## Voice and sound

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| Leo's screams were refused as forced and pitched up | The user. The listening tool had liked them most | The tool hears loud and high, not "forced" | Angry at Leo's own pitch, with the user as judge (LOG, K 02-057) | Nobody |
| A take was about 70 Hz too deep, but the voice check gave .99 | Pitch check | The voice check does not hear pitch well | Always measure the pitch too: `pitch.py` in VoiceStudio (K 01-021, 022) | `pitch.py` |
| Shouts sounded flat | Listening and levels | Automatic loudness after mixing | One fixed gain per line (K 02-054) | Nobody. `sound_check.py` measures only the total |
| Hip-hop behind the scene was refused | The user | "More upbeat" was understood as music; the user meant the voice | Ask whether "sound" means voice or music (LOG, K 02-012) | Nobody |
| A covered swear word could still be heard in part | Needs a listener | A program can only find the beep | Listen to it (EARLY) | `film_check.py` in part |

## Files and working together

| What went wrong | How it was noticed | Why | What fixed it | Which check finds it |
|---|---|---|---|---|
| A passed build was written over and lost. Episode 2 shot 7b | Comparing builds | Same folder used again | New folder and code for every build (K 02-065) | Nobody |
| The wrong picture was graded; it was the old design | Files turned out to be exactly equal | Folder copied while it was still being written | Wait until writing ends, compare files (K 03-031) | Nobody |
| Shots of one video looked different | Reviewer | The figure files were changed during the render | Render from a locked copy (K 04-042) | Nobody |
| Phone copy of episode 3 was only half written | Main chat | Work was stopped while it was being made | **Still open**: make it again (LOG, 00:40) | `frames_check.py` says it cannot be opened (tested) |
| Render stopped again and again on the Mac | Queue | Battery power and weak Wi-Fi | Plug it in; give it whole shots (K 02-063) | `frames_check.py` finds the missing frames |

## Judging

| What went wrong | What we do now |
|---|---|
| Builders gave themselves 8; outsiders gave 5 to 7 (K 03-030, K 04-004) | Someone else grades |
| A reviewer passed a fault that was already in the test (EARLY, steam) | Look at every frame, not a selection |
| Two causes were guessed and both guesses were wrong (K 03-032) | One single change per test |
| An approved still already had the fault | Check the still again before animating |
| The user did not see the improvements, because they were too small (K 03-001) | Show the difference side by side at phone size |
| An automatic check called good frames bad | Compare with the approved still before you change anything |
