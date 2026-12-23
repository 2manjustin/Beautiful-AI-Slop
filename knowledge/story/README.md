# Story

How to write short vertical stories that people keep watching. This folder is for every series.
Facts about one series (cast, places, running jokes, length) live in `projects/<slug>/`.

| File | Use it for |
|---|---|
| `knowledge/story/story-rules.md` | The rules: opening, open loop, props, pace, story engines, endings |
| `knowledge/story/script-format.md` | How a script is written down, and how each part becomes an episode config |
| `knowledge/story/script-checklist.md` | The check before any picture or voice is made |
| `knowledge/story/anti-patterns.md` | What went wrong before, and the repair |
| `knowledge/story/check_words.py` | Proves that the config says exactly the user's words |

Skills that use this folder: `.claude/skills/find-ideas/SKILL.md` and `.claude/skills/write-script-notes/SKILL.md`.

## Who decides

- **The user writes the scripts.** Claude checks and suggests. No word, beat or ending changes without a yes (`EXP-02-K-010`).
- The newest brief of the user wins over this folder. If they differ, follow the brief and correct this folder.
- Research gives ideas to test. It does not prove what goes viral. Never promise views (`EXP-02-K-025`).

## Example scripts

Three pilot scripts from the user's research file show one engine each: `projects/corner-booth-to-yale/script-ideas/`.
They are stand-alone stories, not produced. To make one, use `.claude/skills/new-project/SKILL.md`.
