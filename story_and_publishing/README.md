# Story and publishing: from an idea to a post

This folder takes you from an idea to a finished script, and later from a finished video to a post.
Making the pictures and the sound is in the other folders of this repository.

**Two kinds of rules.** "Your decision" means you said it. "Suggestion" means Claude or the research proposed it and you can drop it.
Nothing here can promise views.

## The steps

| Step | What to do | Where |
|---|---|---|
| 1. Idea | Write one sentence: who wants what, and what gets in the way. Pick one object that can come back at the end. | below |
| 2. Script | Copy `script_template.md` and fill it in. You write the lines. | [script_template.md](script_template.md) |
| 3. Length | Count the words. If the talking is too long, cut before anything is drawn. | `tools/word_budget.py` |
| 4. Opening | Go through the hook test, first on paper, later with the real first pictures. | [hook_test_checklist.md](hook_test_checklist.md) |
| 5. Lock it | Say "this script is final". From then on nobody changes a word without asking you. | |
| 6. Make it | Voices first, then pictures. Judge every clip with the "would you want it" list. | [rules/WOULD_JUSTIN_WANT_IT.md](rules/WOULD_JUSTIN_WANT_IT.md) |
| 7. Cover and texts | One picture, two to four words, title, caption, first comment. | [covers/README.md](covers/README.md), [publishing/README.md](publishing/README.md) |
| 8. Post | You post it yourself. | [posting_checklist.md](posting_checklist.md) |
| 9. Learn | Write down the numbers after 24 hours, 7 days and 30 days. | [publishing/lessons_from_episode_1.md](publishing/lessons_from_episode_1.md) |

Step 3 in full (Python is enough, nothing to install):

    python tools/word_budget.py my_script.md --length 42

## Your decisions so far

- You write the scripts. No line, beat or ending changes without asking you.
- Vertical video, 35 to 45 seconds from Episode 2 on. Tight fairness or suspense jokes may be 25 to 35.
- Start in the middle of the action on the first frame. No slow introduction.
- One open question in the first 3 seconds, not answered before the last third. A second question at about 0:20.
- One object from the first 4 seconds comes back for the ending.
- Leo does something. He does not only complain.
- Someone who never saw another episode must understand it.
- In the first 10 seconds, a new camera angle every 1.5 to 2.5 seconds.
- What is said matches what is on the screen.
- Captions are always English, also when Mom speaks some Mandarin.
- Never use trademarked toy or game names in posts.
- Only free voices that run on your own computer.
- You do the uploading.

## Which file wins

1. Your newest message.
2. The script of that episode in `scripts/`.
3. `rules/V2_BRIEF.md`, the short version of your brief. The full text is `rules/V2_BRIEF_full_text_as_pasted.md`.
4. `rules/STORY_RULES.md`. Older: its parts about voices and music are out of date. Use `cast/CAST.md` for voices.

`rules/V2_BRIEF_full_text_as_pasted.md` names ElevenLabs settings. Do not use them: you chose free local voices.

## What is in here

| Folder | Content |
|---|---|
| `rules/` | Your brief, the story rules, the quality list (unchanged copies) |
| `scripts/` | Your scripts for Episodes 1 to 5 as **examples**, and your three pilot scripts. See [scripts/README.md](scripts/README.md) |
| `cast/` | Who the characters are and how they talk |
| `research/` | What the research says, in short, plus your research database (xlsx) and its PDF. They hold notes and links about other videos, not the videos |
| `covers/` | Cover rules, code and examples |
| `publishing/` | Profile texts, title and caption guide, texts of Episodes 1 to 3, lessons |
| `tools/` | The word counter |

## Not in here

- Older scripts that you replaced: the 60-second Episodes 2, 3 and 4, the tea version of Episode 3, and Claude's drafts.
- Voice recordings and finished videos.
