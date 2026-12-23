# Chat "Making It Out of the Hood animation engine" (20 December 2026)

A complete free video engine: scene file in, checked video out, made with Blender and FFmpeg.
**Its look is history.** Exports 02 to 04 replace it. Its checking and measuring tools are the useful part.

Reading: **complete**, 18:57 to 21:28 UTC, from the first message to the last.

| Id | Fact | Authority | Status now |
|---|---|---|---|
| CHAT-ENGINE-01 | Goal: "a functioning animation production engine that can support the entire Making It Out of the Hood series for years to come." It must work without Higgsfield or paid credits. | user_approved | Same goal today |
| CHAT-ENGINE-02 | "Never make purchases or activate paid services without my explicit approval." | user_approved | Still a rule |
| CHAT-ENGINE-03 | "Do not classify a temporary free trial or promotional credits as a permanently free production solution." | user_approved | Still a rule |
| CHAT-ENGINE-04 | "Never use previously drifted AI-generated images as the new canonical reference." | user_approved | Still useful for character sheets |
| CHAT-ENGINE-05 | "Do not create documentation that describes a workflow that has never been tested." | user_approved | Still useful |
| CHAT-ENGINE-06 | "Do not force me to regenerate an entire video if I only want to change a camera angle, facial expression, or individual movement." | user_approved | Still useful |
| CHAT-ENGINE-07 | The user's four-person family picture was the "absolute source of truth" for the characters. | user_approved then | Check against the newer character approvals in the exports |
| CHAT-ENGINE-08 | Four 3D characters were built from that picture. The user never approved them. | proposed | Do not use as approved characters |

The user's full opening message is saved as `migration/chat-recovery/files/independent-animation-engine/USER_BRIEF.txt`.

## What was built and tested there

- 4 characters, 36 movements, 21 camera presets, 12 lighting looks, a restaurant set, 10 props, 13 skills.
- A copy of one Higgsfield clip's camera move, then a new late-night scene. Together 22.4 s.
- The camera copy was close: final zoom 0.47 against 0.45, timing within 0.13 s.
- A second agent repeated 6 stills from a clean copy. All were pixel-identical.
- Speed without a graphics card: about 2.4 s per 640x360 frame and 8.5 s per 854x480 frame.

## Tools worth reusing (CHAT-ENGINE-09, tested again during this recovery)

All in `migration/chat-recovery/files/independent-animation-engine/scripts/`. They are free and work on any video.

| Script | Use |
|---|---|
| `analyze_motion.py` | Finds cuts, shot lengths and camera moves in any clip. Good for studying viral videos |
| `compare_clips.py` | Puts two clips side by side and measures how their camera moves differ |
| `make_storyboard.py` | Makes a picture sheet with 3 images per shot |
| `assemble_episode.py` | Joins clips with cuts, fades or whip moves |

`engine/qc.py` in the same folder checks a Blender scene before rendering. Not run again here.

## Lessons (CHAT-ENGINE-10, verified in that chat only)

- **Check before rendering.** Stop the render if a character changed, feet slide, bodies overlap, the camera jumps or something blocks the subject.
- **Animate first, place cameras after.** A new angle then never changes the acting.
- **Pull walls away.** Hide a booth or wall that blocks the camera, for that scene only.
- **Refuse overlapping lines.** Captions may stay 0.3 s after a line but must end before the next one.
- **Keep a timeline for faces.** Otherwise a blink can bring back the wrong expression.
- **Camera habits measured in the 7 Higgsfield clips:** slow push-ins for emotion, pull-outs for reveals, a tiny drift even in still shots. The Kling clip cut about every 2 seconds. Details: `migration/chat-recovery/files/independent-animation-engine/references/motion-analysis/REPORT.md`.
- **Joining clips:** give every clip the same frame rate and time base first, or fades fail.
- **Colour:** matching colours by number against the reference picture cut the average error from 22.5 to 8.2.
- **Known flaw:** feet slide when a character turns at the end of a walk.

## Only in that chat's cloud machine

The project was committed there but **never pushed**. It was about 189 MB and may already be gone.
The text part is rebuilt in `migration/chat-recovery/files/independent-animation-engine/`; `PROVENANCE.md` there lists what is missing.
Missing: `.blend` files, face textures, 34 reference sheets, the family picture and four sheets, and the renders.

## Unfinished

The push to GitHub, approval of the four characters, real voices (robot placeholders were used), and a full-quality render.
