# Voice tools

Make, check and lock character voices, and make the spoken lines of an episode. Free and local. Works for any series in `projects/`.

**Tested here:** plans, file handling, checks, and that the tools ask the model for exactly the same as the original scripts (text, language, seeds, batch, reference clip). **Not run here:** the speech models themselves. This rewrite has not made a real take yet, so the first run on the PC is a test.

| I want to | Tool | Python |
|---|---|---|
| Make the lines of an episode, record approvals | `make_lines.py` | Voice Studio |
| The same with fewer takes: stops at a line when enough takes have all the words, never makes a finished line again | `run_takes.py` | Voice Studio |
| Create a new voice (about 10 candidates) | `design_voice.py` | Voice Studio |
| Add an accent to a voice | `accent_voice.py` | Voice Studio |
| Let a locked voice act like a recording (shouting) | `act_line.py` | Voice Studio |
| Turn a performance into a character's voice | `convert_voice.py` | Chatterbox |
| Keep the voice the user picked | `lock_voice.py` | any with numpy |
| Pitch of takes | `check_pitch.py` | any with numpy |
| Words that are heard | `check_words.py` | the one with openai-whisper |
| Same speaker? | `check_closeness.py` | Chatterbox |
| How angry (weak help only) | `check_anger.py` | the one with earshot |
| One file for the user's ear | `listening_file.py` | any with numpy |

Every tool explains itself with `--help`. The tools that make sound, plus `lock_voice.py` and `check_words.py`, have `--dry-run`: it needs no model and no graphics card.

## An episode, step by step
Commands from the repository folder. Replace `SLUG` or `<slug>` with the project and `EP` or `<ep>` with the episode.
```
python studio/voice/make_lines.py --project SLUG --episode EP --dry-run
python studio/voice/make_lines.py --project SLUG --episode EP
python studio/voice/check_words.py --project SLUG --episode EP
python studio/voice/check_pitch.py --project SLUG --episode EP
python studio/voice/listening_file.py --project SLUG --episode EP --pick 1_name=t3,t5 --pick 2_name=t1
   ... the user listens and answers ...
python studio/voice/make_lines.py --project SLUG --episode EP --approve 1_name 1_name_t5.wav --user-words "B is good"
python studio/pipeline/build_audio.py SLUG/EP --use 1_name projects/<slug>/voices/takes/<ep>/1_name_t5.wav
```
- Lines come from `projects/<slug>/episodes/<ep>/config.json`, list `vo_lines`: `id`, `character`, `text` (caption), `say` (only if spoken differently), `voice_settings.language`, `delivery` (a note for people; the engine cannot read it).
- Takes land in `projects/<slug>/voices/work/EP/`. That folder is not in git. Approved ones are copied byte for byte to `voices/takes/<ep>/`, with `approved.json`.
- Stopped halfway? Start the same command again. If a line's words change, its old takes are moved to `old/`, never deleted.
- `python studio/voice/make_lines.py --project SLUG --episode EP --status` shows what is missing.

## A new voice
1. Copy `studio/voice/examples/design.example.json`, write about 10 clearly different descriptions and one or two real script lines.
2. `python studio/voice/design_voice.py --project SLUG --spec FILE`
3. Drop only broken takes. Send the rest, numbered, all saying the same words.
4. The user picks by ear. `python studio/voice/lock_voice.py --project SLUG --name NAME --take FILE --text "EXACT WORDS" --language English --user-words "..."`
5. Write the recipe in `voices/recipes/NAME.json`.

Accent: `studio/voice/examples/accent.example.json`. Offer light and strong together (a proposal: "light" alone was once too weak for the user).

## Settings
Nothing machine-specific is in the code. The first two come from `studio/pipeline/machine.local.json` (copy of `studio/pipeline/machine.example.json`); an environment variable wins.

| Variable | In the machine file | Meaning |
|---|---|---|
| `VOICE_STUDIO_HOME` | `voice_studio` | Folder with `models/`. Caches and temporary files stay in it, off the system drive |
| `VOICE_GPU_LOCK` | `gpu_lock` | One graphics card job at a time. Variable: a whole command. Machine file: path of the lock script |
| `VOICE_WORK_DIR` | none | Put scratch takes elsewhere |
| `CHATTERBOX_MODEL` | none | Folder of the Chatterbox model |
| `WHISPER_CACHE` | none | Where Whisper keeps its model |
| `EARSHOT_DIR` | none | Folder with `hf/` and `earshot_home/` |

## Setup on a new computer
On the user's PC all of this exists already. **Ask before downloading anything.** Python 3.12, the packages in `studio/voice/requirements.lock.txt` (torch 2.8.0 from the cu128 index of PyTorch), and two models of about 4.5 GB each under `models/` with their own names: see `providers/qwen-tts.md`. Test: `make_lines.py` with one `--line` and `--takes 4`.

## Do not change without a reason
- Seeds, batch size and language decide a take. Batch 3 instead of 4 gives other takes with the same seed. Defaults (seed 300, batch 4, 8 takes) are those of the last released approved lines. The length limit default is 300, the episode builder's value; the released lines used 200.
- Other library versions or another card may give other sound with the same seed. Keep approved files; do not count on making them again.
- `studio/pipeline/build_audio.py --reroll` also makes takes. It uses a random seed and records no approval; prefer `make_lines.py`.

## Tests
`python studio/voice/tests/run_tests.py` (numpy only, a few seconds).

Lessons behind all this: `knowledge/audio/README.md`.
