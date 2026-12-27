# Episode 10: Mom Mode

**Script by the user, 2026-12-25** ("Lets make epiusode 10 now", then "Start rendering it"). `script.md` holds it word for word, `config.json` the settings of the final film.

| Beat | Question or answer |
|---|---|
| Opening question | Will Slide 4 be done in five minutes? |
| Second hook | 17.9 s, "I'm the villain?" |
| Answer | About 25 s, six charts in ninety seconds |
| Next problem | Leo wears Mom's red apron in the black laptop screen |

- 36.25 s, 24 pictures per second, 1080x1920. The same free local voices as before, natural speed, measured but not yet heard by the user; the cuts follow the voices.
- Figures, library and movements are built in Blender, the pictures are filmed in Roblox Studio on the user's PC, colour and sound are finished in the cloud.
- Work files and tools: project files `ep10-work`. Film: project files `ep10/final`.

**Film approved by the user on 2026-12-25** ("epsiode 10 looks good. I will map out uploads later"). Not scheduled and not posted: wait for the user's date.

## Grading
Three reviewers who did not build the film judged it from pictures, not motion or sound: 6.5, then 7, then 6.5 of 10. The rule asks for 8. Each one named different faults.

Repaired after the first two: the partner's arms at the headphones, SAVE slam, Leo's sip, Mom's whole face in the red flash, partner sinks behind the table, bubble burst, one skin tone for the partner, captions off the timer and the laptop, larger panels.

Repaired after the third (the user: "keep tryuing to fix it now"), not graded again:
- 12.8 s (`e1`): the partner's sleeve filled the foreground; now Leo alone, both hands on his hips.
- 27.2 s (`g3`): seen from Leo's chair, the partner sets the bottle down in front of the camera, turns and runs.
- 21.2 s (`f2`): two of six moments per picture instead of six, so the typing is sharp (`join_mid.py f2 2`).
- The sipping sound now falls on the sip at the end of `h1b`.

Still open: 12.0 s (`d2`), Mom's hand shows as a pale shape behind Leo's hair.

## Lessons
- Look at five pictures across every arm movement before filming, not only at the first, middle and last one.
- The PC's memory returned the same wrong bit 17 times in 45 seconds. Four shots failed on the first try. `integ.py` checks every filmed picture for damage.
- Put `fix.json` (brightness of walls and ceiling) in place before the test film.
- An old key picture (light reference) used to stay when a shot was exported again, so the lights were matched to the wrong pose. `export10.py` now always makes a new one.
- Sleeve colours baked in a stretched pose give dark red patches. Choose a relaxed picture with `REFAT`.
- `tune.py` measures the partner's skin and gives every shot the same tone.
