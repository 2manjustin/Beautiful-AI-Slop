# Episode 9: Tab Two

**Script locked by the user on 2026-12-25** ("Episode 9 lets produce it"). `script.md` holds it word for word, `prompts.md` the prompts for the 19 net-new shots.

Order from the user: settings file, nine separate voice lines, prompt list, automatic check, then a 540x960 preview. **No final (1080x1920) before the user has seen the muted first 3 seconds and the silence at 20.3 s and says yes.**

| Beat | Question or answer |
|---|---|
| Opening question | Did Mom really submit Leo's unfinished Yale application? |
| Second hook | 20.5 s, why is Mom so calm? |
| Answer | About 28 s, she ordered duck sauce on Tab Two; the Yale portal is untouched |
| Next problem | 400 boxes block the door |

- Voices: approved free local voices of Leo and Mom, natural speed. When a line is longer than its beat, the cuts move, not the voice.
- The bleeped word is spoken and covered by `bleep_1khz`.
- Open point for the user: Episode 8 ends with "Yale interview. Tomorrow. Nine AM.", while in Episode 9 Leo only now sends the application.

## Preview, 2026-12-25 (waiting for the user)
41.04 s, 540x960. Automatic check: 0 faults. Music drops to zero at 20.3 s, 0.6 s of complete silence before Mom speaks. Not graded by a second reviewer; voices were measured, not heard.

- Built in Blender on the cloud computer as a draft: 540x960, a new picture every second frame. The final needs new full-size pictures.
- `config.json` uses two small additions that are not in the shared studio programs on the PC yet: `captions.fixed` (the user's own caption texts) in `scripts/lib/manifest.py` and the "no silent gap over 3 s" check in `scripts/qa_check.py`. They wait beside the episode, in `look4/E9/studio_files`, so that Episodes 7 and 8 are not disturbed. The same goes for the three new entries in `pronunciations.json`: "APs", "Control-Z" and "Fifteen-sixty". They could make old voice lines count as changed.
- Cuts follow the voices: line 1 is 2.08 s long, so its beat ends at 2.2 s instead of 1.8 s. Beats 3, 4 and 6 start where the script says.

## Final, 2026-12-25 (approved by the user: "Episode 9 looks good"; not posted)
41.0 s, 1080x1920, automatic check 0 faults. The 14 room shots were filmed in Roblox Studio, screens drawn separately. Work files and steps to repeat: project files `ep09-work` (`roblox/README.md`); film: project files `ep09/final`.

- Graded twice from stills. Repaired after the second grading and not graded again: Mom's caption moved off the tablet, smoother blur on the pop-up and the falling boxes, Leo's face brighter at 6 to 8 s, laptop larger at 31 s.
- Still true after the second grading: Mom only stands and moves her hands at 3.8 to 5.6 s, she does not walk.
- Lesson: a shot exported again keeps its old light reference picture if one exists. Move the old picture away first, otherwise the light is matched to the old framing.

## Version without end card, 2026-12-26
The user's new script file asks for no end card and a hard cut to black on "extra zero". The scheduling thread made it and put it in both posts for 7 PM New York: project files `ep09/no-end-card/ep09_no_end_card.mp4`. The 41 s film stays in `ep09/final`.
