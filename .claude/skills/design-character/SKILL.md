---
name: design-character
description: Create a new figure, or repair one that no longer looks like its approved picture. Use for a new cast member or guest, reference sheets, a character description file, or complaints such as "that does not look like her".
---

# Design a character

Uses only existing pictures and Blender. No paid picture or video generator (`providers/higgsfield.md`).

## Read
- `projects/<slug>/characters/README.md`: current rules, and which picture decides.
- `knowledge/production/look-and-light.md`: what makes a figure look right.

## Repair an existing figure
1. Open the deciding picture and the new render side by side, same crop. `studio/render/review/crops.py` shows how.
2. List differences in the order a stranger sees them: hair, face, clothes, hands, proportions.
3. Fix the first ones only, then compare again.
4. Sources disagree? Follow the approved picture and add the point to "Open points". Do not decide silently.

## Make a new figure
1. **Collect.** One line from the script on who this is, plus pictures the user gave.
2. **Write the facts** in `projects/<slug>/characters/<ID>/dna.json`. Copy the form of `projects/corner-booth-to-yale/characters/MOM/dna.json`: only what a camera sees, colours as hex, height compared with the others, and a `never` list.
3. **Hero picture:** full body, front. Built in Blender on the user's PC (skill `render-shots`).
4. **Show the user.** Two or three clearly different versions side by side. Go on only after they choose.
5. **Sheets** in `refs/`: turnaround, expressions, actions, details. `studio/render/review/sheets.py` builds them from crops. Write `SOURCES.txt`: where each crop came from.
6. **Lineup** next to the existing cast, same light, true heights.
7. **Short moving test** with a turn, a blink, a talk and a grip.
8. **Voice:** skill for voices and `knowledge/audio/`. The user's ear decides.
9. **Independent review** with skill `review-quality`: 8 or more for likeness.
10. **Record:** row in the project's `characters/README.md`, entries in `look/ASSETS.json`, approval with the user's words and date.

Steps 1, 2 and 5 were used for all eight figures (EXP-04-W-001). Lineup and moving test were planned but never run in that form.

## Rules
- If the hero picture changes, all later sheets are out of date.
- Every fault found later becomes a line in `never`.
- Keep a guest simple: one strong shape, one strong colour, one hair idea.
- No trademarked toy or game names, no real people.
- State missing views openly. Do not invent the back of a figure nobody has seen.
