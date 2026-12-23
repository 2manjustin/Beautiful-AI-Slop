# Script format, and how it becomes an episode config

One episode has one folder: `projects/<slug>/episodes/<ep>/`. The approved script lives there, and the settings in
`config.json` are made from it. Real example: `projects/corner-booth-to-yale/episodes/ep02/script.md` and
`projects/corner-booth-to-yale/episodes/ep02/config.json`. Blank ones: `projects/_template/episodes/ep01/script.md` and
`studio/pipeline/templates/episode_config.json`.

## The script file

`script.md` holds the user's text exactly as they gave it. This form is the easiest to build from. Offer it, never force it.
If the user's text lacks one of the top lines, note it in the episode's `README.md`, not in the script.

```markdown
# Episode NN: "Title" (NN s)
Engine: mirrored fairness | care with a proof object | visible threat
Opening question: one sentence?
Second question (about 0:20): one sentence?
Answered at: 0:34
Props: object, planted 0:03, returns 0:39
Lead's decision: one sentence

| Time | Picture (must read without sound) | Dialogue and sound | HUD |
|---|---|---|---|
| 0:00-0:01.5 | One action per row | NAME (how to say it): "Exact words." SFX: sound | `TEXT` |
```

- Put spoken words in "double quotes", and only spoken words. Put screen text in `code marks`.
- Write a bleep as `f—[BLEEP]—ing`.
- Keep old versions out of this file, so only one script is valid.

## Before the script is built: a story table
One line per scene with "what happens" and "hook", shown to the user before any work. They accepted this at once (EXP-06-D-009).
Length check: about 0.45 s per spoken word plus 1.5 s per shot, at most two speakers and three lines in one shot (EXP-06-K-010, a rule of thumb).
To make it clear for strangers, add the explaining words around the user's lines and keep the lines exact; ask first (EXP-06-K-009).

## From script to config

| Script | Field in `config.json` | Notes |
|---|---|---|
| Number, title | `episode`, `title` | |
| Length limit | `max_seconds` | From the project's rules |
| Opening question | `open_loop.question`, `.opens` | `opens` = shot where it starts, by 3 s |
| Second question | `open_loop.second_loop` | About 20 s. The check warns outside 15 to 25 s |
| Answered at | `open_loop.answered` | Goal: final third. The check warns before 55% and fails before 40% |
| Things to hide | `open_loop.hidden`, `.hidden_until` | A reminder for people. The check does not read it |
| Props | `props[].name`, `.planted`, `.returns` | Planted by 6 s and back in the last third, or the check warns |
| One picture | `shots[]`: `id`, `beat`, `frames`, `visual` | `frames` = seconds x fps. One script row may need several shots |
| Moments in a picture | `shots[].beats` | Seconds from the start of that shot: `"slap": 0.375` |
| One spoken line | `vo_lines[]`: `id`, `character`, `text`, `delivery`, `at` | One line per breath of one character. `text` = the user's exact words, also used for captions |
| Said in another way | `vo_lines[].say` | Only for bleeped words or an approved phrase in another language |
| Loud part | `yell_from`, `scream` or `yell` | Red captions |
| Sound effect | `sfx[]`: `sound`, `at`, `gain`, `bus` | |
| Silence before a joke | `music_mute_windows[]`: `before`, `seconds`, `why` | Usually 0.2 s |
| HUD | `hud_states[]`: `title`, `lines`, `color`, `from`, `to` | Exact text from the script |

**Times** are names, so everything moves together: `s3` (shot start), `s3.slam` (a beat), `2_leo.end` (end of a line),
`4_mom:thing` (one spoken word), each with an optional `+0.1`. Plain seconds also work.
The blank config explains every field, and `studio/pipeline/check_config.py` checks it. If this table and the builder
differ, the builder is right.

## Prove that no word changed

```
python knowledge/story/check_words.py projects/<slug>/episodes/<ep>/script.md projects/<slug>/episodes/<ep>/config.json
```

It ignores capital letters and punctuation. FAIL means a word differs. Then the config is wrong, or the user approved a
change. An approved change must stand in the episode's `README.md` with its evidence, because the script file stays exact.
Tested on 2026-12-23: Episodes 2 and 4 are OK. **Episode 3 shows one FAIL that is expected:** "life" instead of "future"
in line 1, with the user's yes (`EXP-02-D-018`).
