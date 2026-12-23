# Chat "Open Skydive video creation": Leo's Quest (21 December 2026)

A 20-second vertical test about Leo, made on the user's PC. First a drawn 2D version, then a Blender 3D version.
**The look and story are history.** Exports 02 to 04 replace them. The code and the quest-card layout can still help.

Reading: **complete**, 03:46 to 05:42 UTC.

| Id | Fact | Authority | Status now |
|---|---|---|---|
| CHAT-LEOS-QUEST-01 | The user wanted entertainment in the style of a sample short: "juist like a multi parter animated style", "20 second clip no audio needed". | user_approved | Fits the vertical format. The length is replaced by 35-45 s |
| CHAT-LEOS-QUEST-02 | The user asked for "a 3d version now". | user_approved | Done in Blender |
| CHAT-LEOS-QUEST-03 | Open Skydive cannot make videos. It was not installed. | verified | Same result as CHAT-SKYDIVE-06 |
| CHAT-LEOS-QUEST-04 | GitHub rule: "don't change anything in my Git unless I tell you so. Always ask for approval on that." The user also wants to accept uploads first, write submission notes, and see no merge until asked. | user_approved | **Still a standing rule** |
| CHAT-LEOS-QUEST-05 | The user later said by voice to put Leo in their GitHub "as a submission". It did not happen: the GitHub tool on the PC was not signed in. | user_approved, unfinished | Open. Ask if it is still wanted |
| CHAT-LEOS-QUEST-06 | The user asked to open the result and gave **no opinion** on the look. | unknown | Do not call it approved |

## What was built

- 2D and 3D videos: 20 s, 1080x1920, 24 fps, no sound.
- Leo as a reusable Blender character: about 60 parts, movable arms, four mouths, normal and shocked eyes.
- Layout: the 16:9 shot sits in the middle. A blurred zoom of it fills the top and bottom. A game-style card shows "MAIN QUEST" and a percentage.
- Story: Leo tapes up a chef contest poster, gets a main quest, then a side quest (300 dirty dishes), plates crash, "To be continued".

Saved here: `migration/chat-recovery/files/leos-quest/` (code, notes and `PROVENANCE.md`).

## Lessons (CHAT-LEOS-QUEST-07, verified in that chat only)

- A quest card must never cover a face. Place it on the empty side and check stills from every shot that has a card.
- Text on a see-through card was hard to read over a busy picture. Making the card nearly solid (244 of 255) fixed it.
- Render 2 or 3 stills first, fix, then render everything.
- Put the card and layout code in one file, used by both the 2D and the 3D version.
- Speed on the RTX 3070: about 1 to 2 s per frame, so 480 frames in about 12 minutes, plus 2 minutes for the layout. The 2D version took about 1 minute.
- Start Blender with `--factory-startup` so personal settings cannot change the result.
- In Blender 5.3 the fast renderer is named `BLENDER_EEVEE`.
- Hiding a parent object does not hide its children. Hide each child too.

## Only on the PC

In the chat's scratch folder, `scratch-2026-12-21-29e11d\leos-quest\`. **Deleting that chat may delete the folder.**

| File | Why it matters |
|---|---|
| `leos_quest_part1_3d.mp4`, `leos_quest_part1.mp4` | The finished videos |
| `leo_character.blend` | The character. The saved code can rebuild it |

## Unfinished

Sound, Part 2, the GitHub upload, and the user's verdict on the look.
