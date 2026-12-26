---
name: publish-and-learn
description: Prepare the post package for a finished episode (title, caption, cover choice, subtitles, checklist) and learn from the results afterwards. Use when a film is finished and the user wants to upload it, when the user sends views, retention or an analytics screenshot, asks how a video did, or wants to test two openings. Claude never posts.
---

# Publish and learn

**The user uploads. Claude never posts, comments, replies or signs in to an account.**

## Part A: package a finished film

1. Check that the film is ready: reviewed at 8 or more by someone who did not build it, automatic check without FAIL, seen
   by the user. If not, stop and say what is missing.
2. Read `knowledge/publishing/post-package.md` and the last package of the project, to keep one voice.
3. Check the open questions in `projects/<slug>/STATE.json` and remind the user of those that matter for posting.
4. Look at the date in `knowledge/publishing/platform-rules.md`. Older than three months, or still under "Not checked yet":
   look it up at the platform's own page and correct the file.
5. Make the package: full film, phone copy under 30 MB, SRT, three covers, text file. Copy the film, never recompress
   the full version.
6. Read title, caption, cover and pinned comment once more: does anything give away the answer? Then run the bait and
   caption checks named in `knowledge/publishing/content-skills.md`.
7. Give the user the files, two other titles, the cover choice and the short upload list.
8. Ask them to tell you the app, date, time and version after uploading.

## Part B: log the numbers

1. Moments: 24 hours, 7 days, 30 days. Per app. Ask the user for a screenshot or the numbers.
2. Add one row per video, app and moment to `knowledge/publishing/performance-log.csv`. Columns are explained in
   `knowledge/publishing/analytics.md`. **Unknown stays empty. Never guess, never fill in 0.**
   Times in UTC, like `2026-12-22T21:00Z`. No account names, emails or links to private pages.
3. Never overwrite an older row. A new moment is a new row.
4. Run `python knowledge/publishing/log_report.py`. Repair every FAULT.

Offer a reminder for the next moment. Set one up only if the user says yes.

## Part C: read and decide

1. Use the tables in `knowledge/publishing/analytics.md`, in their order: opening, middle, ending, sharing.
2. Watch the second where people leave. Name what is on screen there.
3. Tell the user in this form:
   - The numbers, with app, moment and how many videos they are compared with.
   - What probably held or lost people, and how sure you are.
   - **One** change for the next script.
4. Few videos or few views: say "too early to tell". Do not promise views.

## Part D: test an opening

Follow `knowledge/publishing/open-tests.md`: only the first 3 s change. Ask the user before making a second version,
because it costs rendering time and they post it. Log both versions as A and B.

## Part E: feed it back

- New fault: `knowledge/story/anti-patterns.md`. Test result: `knowledge/publishing/open-tests.md`.
- Which engine or opening did best: use it in `.claude/skills/find-ideas/SKILL.md`.
- A new or changed rule needs the user's yes, then goes into `knowledge/story/story-rules.md` or the project's decisions.
- Update the `publish` stage in `projects/<slug>/STATE.json`, then run `python projects/check_state.py`.
