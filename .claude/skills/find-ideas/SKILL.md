---
name: find-ideas
description: Find and score ideas for new short story videos, so the user can choose. Use when the user asks "what should we make next", wants ideas, premises, openings or a trend check for a series, or wants to start a new kind of video. Not for writing or checking a finished script (use write-script-notes).
---

# Find ideas

Result: a short scored list. **The user chooses. The user writes the script.** No pictures, voices or renders here.

## 1. Load little

1. The project: `projects/<slug>/PROJECT.md` and `projects/<slug>/rules/` (cast, places, limits, what was made).
   For a new series, ask who it is for and what it must never contain.
2. Our own results: run `python knowledge/publishing/log_report.py`. They count more than outside research.
3. `knowledge/story/story-rules.md`, sections 1 to 6.
4. From `knowledge/research/README.md`, only the file you need. Usually `database/hook-families.csv` or
   `database/frameworks.csv`. Never the whole workbook.
5. Ideas that already exist: `projects/<slug>/script-ideas/` and `projects/<slug>/ideas.md` if they exist. Only for Corner Booth to Yale or the unused pilot scripts: `knowledge/research/what-to-post.md` and `projects/corner-booth-to-yale/script-ideas/`.

## 2. Look outside only if it helps

- For a dated event or a trend, search the web with the free tools of the session. Write link, date and who reported the number.
- Mark a number you did not see at the source. No paid tools. No downloads of other creators' videos.
- Take the structure, never characters, lines or sounds.

## 3. Write 8 to 12 ideas, keep the best 5

One idea is one block:

- **Name**, engine, hook and framework ID
- **First 3 seconds**, as a picture that works without sound
- **Opening question** in one sentence
- **Object** that opens and closes the story
- **Lead's decision**
- **How it grows**: three steps, each with a new cost
- **Ending**, and what it brings back
- **Length** inside the project's limit
- **New work**: sets, characters, props that do not exist yet
- **Send-to test**: who would someone send this to?

Drop an idea if the question or the object is missing, or if it repeats a story already made.

## 4. Score

Use `knowledge/research/database/scoring-weights.csv`. Score each factor 0 to 10.

- Leave a factor empty when there is no evidence. Then show two numbers: the score over the known weight, and the
  floor with unknown as zero.
- Give the evidence in a few words: "our log, 6 videos", "one outside video", "opinion".
- A score is an opinion that helps to sort. It is not a forecast. **Never promise views.**

## 5. Show the user

One table: rank, name, first 3 seconds, question, ending, new work, score and floor, evidence.
Then your pick with one reason, and one risk. For the top idea add three different openings.
Mix safe and new: about one idea in four tries something we have not done.

Ask: "Which one do you want to write?"

## 6. Save

- Write all shown ideas, with date and status (`proposed`, `chosen`, `rejected` and why), to `projects/<slug>/ideas.md`.
- A chosen idea is still not a script. Next: the user writes, then `.claude/skills/write-script-notes/SKILL.md`.
- New outside examples go in `knowledge/research/inspiration-videos.csv`.
