---
name: new-project
description: Start a new video series or a one-off video as its own project folder. Use when the user wants a new series, a different story world, a new channel, or a restart with another cast, or wants to produce one of the unused pilot scripts. Not for the next episode of an existing series (use make-episode).
---

# Start a new project

`studio/pipeline`, `studio/voice` and the lessons in `knowledge/` work for any series. **`studio/render/kits` does not:** it builds the Corner Booth cast and restaurant. A new series needs its own figures and rooms. Only `projects/<slug>/` is new.

## 1. Ask, briefly
Skip what the user already said. One message, with your suggestion for each:
1. Name of the series, and what it is about in two sentences.
2. Is there a script? The user writes scripts. Offer ideas only if they ask (skill `find-ideas`).
3. Same format as before (vertical 1080x1920, 24 fps, 35 to 45 s) or another?
4. Does this replace the current series as the main work, or wait beside it?

## 2. Copy the blank project
Choose a short slug: small letters and hyphens. The command does nothing if the folder already exists.
```
test ! -e projects/<slug> && cp -r projects/_template projects/<slug>
```
In the new `STATE.json` set `project` to the slug, `title`, `updated`, and the title of `ep01`. Fill in `PROJECT.md`.

**Only one project may be active.** Set `active` to true only if the user wants to switch, and set it to false in the other project. Leave the other project's pause as it is. If the user has paused all production, ask whether the new project may start.

## 3. Save the script
Put it word for word in `episodes/ep01/script.md`. For a script that is already in the repo, copy the file and keep the original. Set the `script` stage: `approved` only if the user said this is the final text.
Then check it with skill `write-script-notes`. Report problems as suggestions.

## 4. Decide what carries over
| Carries over | Does not, unless the user asks |
|---|---|
| `projects/USER_RULES.md` | Cast, faces, clothes, places |
| `studio/pipeline`, `studio/voice`, `knowledge/`; from `studio/render` the queue, grading and checks | Locked voices, `studio/render/kits` |
| Format and quality bar | Running jokes, signs, panel texts, name of the series |
| General sound rules | Approvals. Each project needs its own |

## 5. Samples before building
1. Cast: skill `design-character`. Show stills.
2. Look: two or three clearly different stills of the same scene.
3. Voices: skill `voice-lines`. The user picks by ear.

Record each choice with the user's words in `STATE.json` (`approvals`) and `DECISIONS.md`. Then go on with skill `make-episode`.

## 6. Check
```
python3 projects/check_state.py
python3 projects/check_state.py --summary <slug>
```
Both must run without problems. Search the new folder for leftover `<` placeholders and for names from the old series.
