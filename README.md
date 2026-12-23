# Beautiful-AI-Slop

A free, local studio for making short animated videos with Claude, and the home of the series "Corner Booth to Yale".

- **Continue working:** open this repository in Claude Code and say what you want, for example "where are we?".
- **Use it somewhere else** (a chat without access to this repository): see `START_HERE.md`.
- **What each stage can do today:** `docs/PIPELINE_MAP.md`.
- **Check the repository:** `python3 tests/check_repo.py`.

| Folder | What it is |
|---|---|
| `projects/` | One folder per series: scripts, characters, voices, decisions, progress |
| `studio/` | Reusable tools for sound, captions, final files, Blender and voices |
| `knowledge/` | What was learned, usable for any video |
| `providers/` | Outside tools and whether they may be used |
| `.claude/skills/` | Step-by-step guides Claude loads when it needs them |
| `migration/` | The original exports from earlier chats, kept unchanged, and a ledger of where everything went |
