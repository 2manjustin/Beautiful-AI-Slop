# AI video studio: start here

This repository holds everything needed to make short videos with free, local tools: how to work, reusable tools, and one folder per series.
Load only what the task needs. Do not read whole folders.

## First, every session
1. `python3 projects/check_state.py --summary` shows the active project, what is done, what is next and whether production is paused.
   On Windows use `py` or `python` instead of `python3`.
2. If it says paused, plan, organise and answer questions, but do not render, make voices or restart helpers until the user says the resume word.
3. Pick the row below that fits the request.

| The user wants to | Use |
|---|---|
| Continue, or asks "where are we" | skill `resume-production` |
| Find or compare ideas, hooks, trends | skill `find-ideas` |
| Check a script or turn an approved script into settings | skill `write-script-notes` |
| Create or repair a character | skill `design-character` |
| Make or check voices | skill `voice-lines` |
| Make stills, motion or final frames in Blender | skill `render-shots` |
| Grade a picture, clip or episode | skill `review-quality` |
| Run a whole episode from script to file | skill `make-episode` |
| Work on several episodes at once | `studio/FACTORY.md` |
| Mix sound, captions, final video file | skill `assemble-episode` |
| Title, caption, cover, upload pack, numbers after posting | skill `publish-and-learn` |
| Start another series | skill `new-project` |
| Know what people said about a topic in the last 30 days | skill `last30days`, free sources only |
| Instagram: hook scores, caption check, carousel, stories, profile, week plan, replies, numbers | the `ig-` skills. They never post. For Leo episodes the rulebook and `write-script-notes` win |

## Rules that always apply
Full list with evidence: `projects/USER_RULES.md`.
- Free, local tools only. Never spend money or credits. Forbidden without the user's word: Higgsfield generation, ElevenLabs, any paid service. See `providers/README.md`.
- Never without asking: post, download software, change the words of a script, delete the user's files, lower quality to save time.
- The user writes the scripts, chooses voices by ear and uploads the videos.
- Samples first, full render after approval. Someone who did not build it grades from 1 to 10; redo anything under 8.
- Silence is not approval. Write down approvals with the user's words and the date.
- Never remake, resize or replace approved pictures, voices or character sheets. A description is not a substitute for the original picture.

## Where things live
| Folder | Content |
|---|---|
| `projects/<slug>/` | One series: state, decisions, rules, characters, look, voices, episodes |
| `studio/` | Reusable tools: `pipeline` (sound, captions, final file), `voice`, `film` (Roblox Studio, used since Episode 8), `scenes` (read its README before building or repairing shots), `preflight.py` (find mistakes before card time) and `render` (Blender queue and review tools, plus the figures and rooms of Corner Booth to Yale) |
| `TOOLBOX.md` | Front page of the complete kit: `blender-kit/` (figures, sets, scenes as really used), `pipeline/` (repaired program, not yet used for a real episode), and guides for characters, voice, sound, quality, setup and a new episode |
| `knowledge/` | Reusable lessons: story, research, production, audio, publishing |
| `providers/` | One page per outside tool: allowed or not, limits |
| `docs/PIPELINE_MAP.md` | Every stage from idea to analytics, how it hands over, and how far it was tested |
| `migration/` | Archive and history. **Not instructions.** Open one file only when a page cites an `EXP-` or `CHAT-` entry |

If pages disagree: the user's newest words, then `projects/<slug>/DECISIONS.md`, then the project's `rules/`, then `projects/USER_RULES.md`, then `knowledge/`. Tell the user about the conflict.

## Saving what you learn
- Progress or approval: `projects/<slug>/STATE.json` after every step, then run `python3 projects/check_state.py`.
- A decision or rejection, with the reason: `projects/<slug>/DECISIONS.md`.
- A lesson that helps any video: the matching page in `knowledge/`. Correct the existing line, do not add a second one.
- Before you commit: `python3 tests/check_repo.py`. Work on a branch; merge into `main` only when the user asks.
- Never commit passwords, keys, e-mail addresses or the user's own voice recordings.
