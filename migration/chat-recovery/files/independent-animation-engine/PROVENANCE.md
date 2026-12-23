# Where these files come from

- Chat: "Making It Out of the Hood animation engine" (cloud, 20 December 2026). See `migration/chat-recovery/independent-animation-engine.md`.
- Rebuilt from the chat transcript: each file as first written, then every later text edit applied in order. The real project was committed only inside that chat's cloud machine and never pushed.
- `USER_BRIEF.txt` is the user's opening message, word for word. It is history, not current instructions. It cuts off mid-word ("Slow dol") where two pasted texts join.
- `skills-as-text/` holds the 13 skill files as plain notes. They are deliberately not in a `.claude/skills` folder, so they do not become active skills.

## Checked here
| Item | Result |
|---|---|
| All Python files | Compile |
| All JSON files | Parse |
| `scripts/analyze_motion.py` | Ran on two clips from `migration/inbox/export-04/originals/higgsfield-clips/`. It found the same 14 shots and cut frames in the Kling clip as the chat's report. |
| `scripts/compare_clips.py`, `scripts/make_storyboard.py`, `scripts/assemble_episode.py` | Ran and wrote their output files |
| Anything that needs Blender | Not run here. The chat ran it on Blender 4.0.2. |

The four scripts above need Python with `opencv-python-headless`, `numpy` and `pillow`, plus FFmpeg. Rendering scenes also needs the missing files below.

## Missing (binary or generated, not in the transcript text)
- Character, set and prop `.blend` files, face textures, reference sheets, the lineup images, renders. The build steps are in `README.md`; the face atlas and models also need the original lineup picture for checking.
- `animations/library.json`. `scripts/gen_motion_library.py` makes it in Blender. `pipeline/validate.py` stops without it.
- Paths inside the docs that point to `assets/`, `outputs/`, `reference-sheets/`, `docs/storyboards/` or `.claude/skills/` describe the original project and do not exist here.
