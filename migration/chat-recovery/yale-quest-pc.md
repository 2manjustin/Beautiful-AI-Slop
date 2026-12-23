# Chat "Video tutorial with Higgsfield connector": Main Quest, Get Into Yale (20-21 December 2026)

A wide-screen comedy series with about 30-second talking scenes. Two scenes were made on Higgsfield, then the chat looked for free ways.
**Replaced by exports 02 to 04** (vertical, 35-45 s, brick look, locked voices). The writing and lessons can still help.

Reading: **complete for what the server holds.** That starts 20 December, 14:30 UTC. The older part is only in the PC's own chat file, but the chat's summary covers it.

| Id | Fact | Authority | Status now |
|---|---|---|---|
| CHAT-YALE-QUEST-01 | "without having to use higgsfield I dont want to be reliant". | user_approved | Still a rule |
| CHAT-YALE-QUEST-02 | Scenes should be "almsot always tlaking", with "funny characters". | user_approved | Idea is still useful. The user now writes the scripts |
| CHAT-YALE-QUEST-03 | "make qit clear enganging and make it so its understandbale". | user_approved | Still useful |
| CHAT-YALE-QUEST-04 | "make it so the scenes are longer". | user_approved then | **Conflicts** with today's 45-second limit. The newer rule wins |
| CHAT-YALE-QUEST-05 | The 12-scene story map: "Looks good, start". | user_approved then | History. Do not start it |
| CHAT-YALE-QUEST-06 | "PLESe do not crash my computer". | user_approved | Still a rule for long PC renders |
| CHAT-YALE-QUEST-07 | "run it throuh higgsfield remmeber i ahve credits now". | superseded | Replaced by the free-only rule |
| CHAT-YALE-QUEST-08 | "Yes, make them all". The app quit, and then the user wrote **"stop"**. | user_approved | Stopped. Do not restart without the user |

## What was built

| Item | State |
|---|---|
| Episode 1, about 75 s, wide and vertical | Finished. Two of its scenes are Higgsfield drafts |
| Episode 2 Scene A, "Dinner Rush", 34.5 s, no sound | Finished with HyperFrames, free, on the PC |
| Other scenes | Written, not made |
| Local AI video (LTX) | Never tested. The model download was broken and incomplete |

The Higgsfield clips are already in `migration/inbox/export-04/originals/higgsfield-clips/`.

Side characters that are not in the exports: **Gary**, who waits for "order 47" all season, **Chef Bao**, **Servo** the robot, and **Mia** with her flashcards. The assistant made them up. The user approved the story map that used them.

## Saved here: `migration/chat-recovery/files/yale-quest-pc/`

- `twelve_scene_scripts.md`: all 12 scene scripts. Good examples of quick jokes and a running gag.
- `ep01_sceneA_video_prompt.txt`, `ep01_sceneB_video_prompt.txt`: full prompts for one long talking scene.
- `HOW_HIGGSFIELD_DOES_IT.md`: how those clips were made.

## Directing rules from the prompts (CHAT-YALE-QUEST-09, proposed; they work with any tool)

1. Moves start and stop softly, with a small wind-up. Hair, cloth and steam settle a moment late.
2. One bright spot at a time. Everything else is at least twice as dark. The light moves just before the story does.
3. Sounds land exactly on contact. Leave half a second of silence before the joke.
4. Start wide, arrive just after the action, end close on a face.
5. One speaker at a time, and no long pauses.

## HyperFrames lessons (CHAT-YALE-QUEST-10, verified in that chat only)

HyperFrames turns a web page into a video. It runs free on the PC. It draws simple 3D and does not match the current brick look.

- The online version refused this kind of use. The PC version worked: 34.5 s at 1080p took 144 s to render.
- Take stills first (`snapshot --at`), then render. Two workers kept the PC usable.
- Characters vanished because of a tiny rounding error in the motion formula. Keep the value from going below zero.
- A coat with nearly the skin colour looked like bare skin. Check colours next to each other.

## Only on the PC

| Place | What |
|---|---|
| `scratch-2026-12-20-d793d7\kit\yale-quest-kit\` | Episodes, clips, cast pictures, key pictures, prompts, scripts |
| `scratch-2026-12-20-d793d7\studio\` | Scene checker, HyperFrames scenes, 3D engine |
| `C:\Users\<user>\HyperFrames-Local\` | The installed tool |
| `C:\Users\<user>\ComfyUI-Local\` | About 26 GB for the untested local AI video |

The scratch folder may be deleted with the chat. The finished Episode 1 and the cast pictures matter most.

## For the user to check

- The chat noted that the Higgsfield trial renews at **$59 per month** unless cancelled. Is it cancelled?
- Is the 26 GB `ComfyUI-Local` folder still wanted? Nothing should be deleted without the user's word.
