# CLAUDE.md: "Main Quest: Get Into Yale" video series kit

You are helping the user turn one 10-second animated clip into a 5-episode short series,
and make the videos bigger (higher resolution). Everything is already scripted. Your job is to
run the tools, fix problems on the user's machine, and keep the user moving. The user is
not technical, so explain things in plain words and do the work for them.

## What is in this folder

| Path | What it is |
|---|---|
| `clips/ep01/shot01.mp4` | The user's ORIGINAL clip (1280x720, 24fps, 10s). **Never modify or delete it.** |
| `series_plan.json` | **Source of truth** for the series: style, characters, 5 episodes x 4 shots, prompts, HUD text, quest % |
| `SERIES_SCRIPT.md` | Readable script, generated from the JSON (`python make_series.py script`) |
| `prompts/epNN_shotNN.txt` | One ready-to-paste video prompt per shot (style + characters + action) |
| `refs/leo_reference.png` | Still of the main character, for "reference image"/"ingredients" in video tools |
| `upscale.py` | Makes any video bigger: 1080p / 1440p / 4k, `--vertical` 9:16, `--best`, `--ai` |
| `make_series.py` | `status`, `script`, `generate` (Google Veo API), `build` (assemble episodes) |
| `clips/epNN/shotNN.mp4` | Where each shot's video goes. File name = episode + shot id from the JSON |
| `episodes/` | Finished episodes are written here |

## First run (do this when the user first opens the folder)

1. Check tools: `ffmpeg -version`, `ffprobe -version`, `python3 --version` (on Windows try `python`).
   - Missing ffmpeg? Install it for them: macOS `brew install ffmpeg`, Windows `winget install Gyan.FFmpeg`
     (then open a new terminal), Linux `sudo apt install ffmpeg`. Ask before installing.
2. Make the original video bigger right away (quick win):
   `python3 upscale.py clips/ep01/shot01.mp4 --size 4k --best -o episodes/original_4k.mp4`
   `python3 upscale.py clips/ep01/shot01.mp4 --size 1080p --vertical -o episodes/original_vertical.mp4`
3. Run `python3 make_series.py status` and tell the user how many clips exist (1 of 20 at the start).
4. Build a preview so they can see the whole series structure:
   `python3 make_series.py build --placeholders --season`
   Missing shots show as labeled slates. Show them where the files are.
5. Ask how they want to make the missing 19 clips (see next section).

## Making the missing clips (two routes)

**Route A: by hand, free or on their own plan (recommended to offer first).**
The original clip looks like it came from Google's Veo (Flow / Gemini). The user pastes each
`prompts/epNN_shotNN.txt` into their video tool, downloads the result, and drops the files in an
`inbox/` folder. Then you rename and move each file to the right `clips/epNN/shotNN.mp4`.
If the order is unclear, use the file modified times plus a frame grab
(`ffmpeg -ss 2 -i file.mp4 -frames:v 1 check.png`) to match each one to its shot description. Confirm
the mapping with the user before moving files.

**Route B: automatic, through the Google Veo API (costs money per clip).**
- Needs `pip install google-genai` and an API key in `GEMINI_API_KEY` (https://aistudio.google.com/apikey).
- **Always tell the user it is paid and get a clear yes before running `generate`.** Start with one
  episode: `python3 make_series.py generate --episode 1`, then let them review it before doing the rest.
- The default model id is `veo-3.1-generate-preview` (override with `--model` or `VEO_MODEL`).
  Model names and the SDK change. If generation errors, check Google's current Veo docs and fix
  `cmd_generate()` in `make_series.py`. Do not guess at the model id.
- A shot that comes back blocked or with no video usually means the prompt was filtered. Soften the
  wording in `series_plan.json`, run `script`, and retry with `--episode N --force` only for that shot.

## Building episodes

```
python3 make_series.py build                      # all episodes that have every clip, 1080p
python3 make_series.py build --episode 3          # one episode
python3 make_series.py build --size 4k --best     # bigger + best quality (slower)
python3 make_series.py build --vertical           # 9:16 for TikTok / Reels / Shorts
python3 make_series.py build --season             # also one long FULL_SEASON file
python3 make_series.py build --placeholders       # preview with slates for missing shots
python3 make_series.py build --no-cards           # no title / progress cards
```
Each episode = title card (3s) + its shots (upscaled and fitted, audio kept, silence added if a
clip has none) + a quest-progress card (3.5s) showing the % and the next episode's title.

## Changing the story

- Edit `series_plan.json` only, then run `python3 make_series.py script` to refresh
  `SERIES_SCRIPT.md` and `prompts/`. Never hand-edit the generated files.
- Keep the `style` and `characters` text the same across shots. That repeated wording is what
  keeps Leo, Mom, Nai Nai and Mr. Whitfield looking consistent between clips.
- To add an episode: copy an episode block, bump `number`, set `progress_start/progress_end`,
  give shots ids `shot01`...`shotNN`. Episodes can have any number of shots.
- Shots with `"generate": false` use an existing clip (like the original).

## "Make it bigger" notes

- Plain upscaling (default) uses Lanczos scaling plus light sharpening. It looks clean but cannot
  invent detail the 720p source doesn't have.
- `--ai` uses Real-ESRGAN (`realesr-animevideov3`, made for animation) for real added detail.
  It needs `realesrgan-ncnn-vulkan` on PATH (download from github.com/xinntao/Real-ESRGAN/releases).
  It is slow on machines without a decent GPU. Offer it, and don't install it without asking.
- Encodes use H.264 `veryfast` by default. Add `--best` for `slow`/CRF 16.

## Rules

- Never overwrite or delete `clips/ep01/shot01.mp4` or any clip the user made. Write new
  outputs to `episodes/`.
- Ask before anything that costs money (Veo API) or installs software.
- After each build, report the output file path and its length, and offer to open it.
- If ffmpeg fails, read its error, fix the cause, and rerun. Don't just retry.
