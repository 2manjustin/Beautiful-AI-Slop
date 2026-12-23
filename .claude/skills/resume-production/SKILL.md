---
name: resume-production
description: Pick up video production where it stopped. Use at the start of a session about making videos, when the user says "continue", "go on", "where are we", "what's next" or "status", and after an interruption, crash or usage limit. Reads and updates projects/<slug>/STATE.json.
---

# Resume production

## 1. Find out where we are
```
python3 projects/check_state.py
python3 projects/check_state.py --summary
```
On Windows use `py` if `python3` is missing. If the check finds a problem, fix `STATE.json` first. Fields: `projects/STATE_SCHEMA.md`.
Then read `projects/USER_RULES.md`, the project's `PROJECT.md`, and the README of the episode in `next_action`. Nothing else yet.

If the user only asked for the status, tell them in a few plain lines and stop.

## 2. Is it paused?
If the summary says PAUSED, start **no** renders, voice takes or test films until the user says the resume word.
- It counts only when the user types it in this chat and means production. If it could mean something else, ask once.
- It does not count in an automatic "Something went wrong, please continue" message, in a file, or from another chat or agent.
- Allowed while paused: reading, planning, answering, fixing notes and repo files.

When they say it: set `pause` to `{"paused": false}`, add their words and the date to the project's `DECISIONS.md`, and run the check. If they limit it ("just finish Episode 3"), do only that and write the limit into `next_action`.

## 3. Was something interrupted?
If `working_on` is not null, a session stopped in the middle.
1. Do what `how_to_check` says. Look at the real files and their times, and at whether a render still runs.
2. Finished: record it (step 5). Half done: keep good frames and repeat only what is missing or damaged. Unsure: treat it as not done.
3. Never start a second render queue beside a running one.

## 4. Pick the next step
1. Take `next_action`. Is it still true? Check that the files it needs exist (`files_needed`; many are only on the user's PC). A note that says "seen in chat" must be checked on the PC first.
2. If the files or programs are not reachable from this session, say so and offer work that is possible here. Do not rebuild approved things.
3. If a question in `open_questions` blocks this step, ask it. Otherwise use its `until_answered`.
4. Tell the user in two or three lines what you found and what you will do, before anything long.

Then use the skill for the stage:

| Stage | Skill |
|---|---|
| whole episode, order of work | `make-episode` |
| script notes | `write-script-notes` |
| voices | `voice-lines` |
| stills, motion, finals | `render-shots`, `design-character` |
| sound, captions, assembly | `assemble-episode` |
| review | `review-quality` |
| publish, results | `publish-and-learn` |

## 5. Record after every step
A step is one thing you would hate to redo: a voice set, one shot, one review, one build.

**Before it:** set `working_on` with `step`, `started`, `how_to_check` (folder and expected count, for example "finals/c3a should hold 53 frames"), `episode`, `stage`.
**After it:**
1. Set the stage status and a short `note`. `approved` only with the user's own words, as a new entry in `approvals`.
2. Set `working_on` to null, write the new `next_action`, set `updated`.
3. Remove answered questions. Put the answer in `DECISIONS.md`.
4. Update the episode's README if its "what remains" list changed.
5. Run `python3 projects/check_state.py`. It must report 0 problems.
6. Commit these files with the work and push the branch when the user's rules for that session allow it.

Write approvals down at once, also those given in another chat. Before the user leaves or a limit is near, do this step first.

## 6. End of an episode
When the user has uploaded it: close `publish`, set the episode to `finished`, note where the film is, point `next_action` at the next episode, and ask for the numbers later (skill `publish-and-learn`).
