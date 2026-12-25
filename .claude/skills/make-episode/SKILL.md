---
name: make-episode
description: Run a whole episode from the user's script to a film ready to upload, in the right order with the stops for the user. Use when the user hands over a script, asks for the next or a new episode, or asks what order the work goes in. For one stage only, use that stage's skill; for picking up unfinished work, start with resume-production.
---

# Make an episode

## Before anything
1. `python3 projects/check_state.py --summary`. **Paused means no voices, renders or films** until the user says the resume word. Planning is fine.
2. Read `projects/USER_RULES.md`, and the project's `PROJECT.md` and `rules/`.
3. Which computer is this? New pictures and new voices need the user's PC. Everything else works anywhere. Say early what cannot be done here.

## Order
Sound comes before pictures, because real voice lengths decide the cuts.

| # | Step | How | Done when |
|---|---|---|---|
| 1 | Save the script word for word, check it | skill `write-script-notes` | **the user approves the script** |
| 2 | New episode folder | `python studio/pipeline/new_episode.py SERIES/EP --title "..."` | `config.json` exists |
| 3 | Shot plan: one entry per shot, with speaker, expressions, beats | `config.json`, `plan.md`, `studio/pipeline/HANDOFF.md` | `check_config.py` shows no FAULT |
| 4 | Voices | skill `voice-lines` | **the user chose by ear** |
| 5 | Real timing: cuts, silences, effects, panels | skill `assemble-episode` | sound mix and preview with grey cards |
| 6 | Stills | skill `render-shots` | review 8 or more, **the user approves the look** |
| 7 | Moving sample, low size | skill `render-shots` | every frame looked at, sample shown to the user |
| 8 | Final frames | skill `render-shots` | every shot passed, `check.json` says ok |
| 9 | Film and automatic check | skill `assemble-episode` | `CHECK ... OK` |
| 10 | Whole-film review by someone who did not build it | skill `review-quality` | 8 or more |
| 11 | Cover, title, caption, upload pack | skill `publish-and-learn` | handed over; **the user uploads** |

Run `python studio/pipeline/handoff.py SERIES/EP` before step 6 and after every change of timing. Give helpers `handoff.json`, not a retyped list.

## While working
- After each step update `projects/<series>/STATE.json` and run `python3 projects/check_state.py`. Write approvals with the user's own words.
- One owner per render queue. One graphics card job at a time. Processor work can run beside it.
- A passed folder is never overwritten. Each new build gets a new folder.
- Few helpers, short rounds, notes after each round: usage limits stop helpers without a message.
- Save Claude usage, never quality. Measured on Episodes 4 and 5 (2026-12-23): about 30% went into helpers that waited for renders and then loaded their whole conversation again. So:
  - No helper waits for a render. It starts the script, writes a short note and ends. A fresh helper goes on from the note.
    Result: Episode 6 used 43% less than the first Episode 5. A third of that was still waiting; the new Episode 4 had none.
  - Scripts check a shot before any reviewer sees it. A fault found by a script never costs a review.
  - One reviewer takes a group of related shots: one contact sheet each, plus full-size crops of risky spots. The whole-film review stays full size.
  - A smaller model may do measuring and file work. Never reviews.
  - Report results and problems, not hourly progress.
- Voice too long for its shot? Move the cut. Never speed it up. If the film passes 45 seconds, ask the user.
- Under 8 goes back. Builders score themselves too high.

## Never
Change a word of the script, skip a user stop, treat silence as approval, lower quality to save time, use a paid service, post.
