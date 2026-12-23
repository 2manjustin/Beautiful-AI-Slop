# Plan: Corner Booth to Yale, rebuild to reference quality

## Context
The user rejected Part 1 v1 as "lackluster". It stuttered (0.75x frame-repeat slow-mo, back-and-forth playback, ffmpeg minterpolate warping, a 30 fps output from 24/16 fps sources, white-flash smears at cuts), and the narrator didn't sound like the reference. The reference voice is Veo's native narrator reading the Part 1 opening line. The user wants an expanded story: balancing study and restaurant work, serving customers, and bracing for the boss-wave rush so he can't study. Nothing below needs an API key: the RTX 3070 (8 GB), 32 GB RAM and D:\CornerBoothAI make fully local generation possible.

Five Opus agents are already running in parallel; they share the GPU through `scripts/gpu_lock.py`:
1. **Story:** rewrites `config/part1..4.json` (45–60 s, 3–4.5 s shots, ≥ ceil(segment/4.5) shots per beat, `objective`/`orders` HUD fields), writes `config/keyframes.json`, then creates `config/STORY_READY`.
2. **Voice:** isolates the reference vocals and clones them with a local permissively licensed TTS (scored on speaker similarity and WER). Adds `--engine clone` (default) to `scripts/generate_audio.py` and regenerates all VO once STORY_READY exists.
3. **Keyframes:** local image-edit model (Qwen-Image-Edit GGUF preferred) plus `scripts/make_keyframes.py`; generates every keyframe in `config/keyframes.json` with 2 candidates and auto-pick.
4. **Video:** ComfyUI + Wan 2.2 I2V A14B GGUF + Lightning LoRA + RIFE in D:\CornerBoothAI. Adds provider `local` to `scripts/generate_clips.py` (`--candidates`, `--seed`), with 24 fps smooth output.
5. **Renderer:** 24 fps pipeline, no slow-mo by frame repetition, no ping-pong, hard cuts, no doubled HUD panel, new HUD fields, `scripts/check_cadence.py`.

## Status (latest)
- **Story:** done. Parts 1–4 are about 58 s each, with 62 new shots and 16 keyframes; `config/STORY_READY` exists.
- **Voice agent:** paused when plan mode came back on. The `D:\CornerBoothAI\venv-tts` torch install was in progress, and Chatterbox (MIT) is the chosen candidate. On approval, resume it with SendMessage: install Chatterbox, demucs and the scoring tools, build the voice prompt, score clone vs edge-tts, add the `--engine clone` default, then regenerate all VO (STORY_READY now exists).
- **Keyframes, video, renderer agents:** still running. Any of them paused by plan mode gets resumed the same way.
- **Added agents:**
  - Music and ambience: one premixed `assets/sfx/bgm_part{N}.wav` per part (ACE-Step, Apache, or procedural), and sets `music_bed` in the configs.
  - Extras: `make_extras.py` titles, posting kit and thumbnails matched to the new story.
- **Integration to-do:** move the old-story `assets/clips/fallback/p1_c3.mp4` / `p1_c4.mp4` (and `fallback_staged/`, plus their `enhanced/` copies) into `assets/clips/_old_story/` so they can't appear under the new beats. The last attempt was blocked when plan mode came back on, so retry it.

### Plan mode toggling stalls the swarm
Every time plan mode turns on, all running agents stop. Last time that hit voice, video, keyframes and extras. On approval, resume each paused agent with SendMessage ("plan mode is off, execute your plan"):
- **Voice agent:** already resumed once. Re-send if it paused again.
- **Video agent:** downloads are still running (about 38 GB). Resume to finish the install, workflow, `gen_local`, benchmark, then the Part 1 generation run.
- **Keyframe agent:** resume with Qwen-Image-Edit-2511 GGUF (Apache) and two-pass encode then generate (RAM-safe). Decision on its question: keep the navy banner's "YALE" lettering wherever the source frame already shows it, for continuity with p1_c1, p1_c2a and p1_c2b. Exclude the banner region from the OCR text penalty, and never ask the model to write new text.
- **Extras agent:** resume its approved plan. Run with `--no-thumbs` now, and again after the final VO and render.
- **Music agent and renderer agent:** resume if their reports show they paused.

## Remaining steps (after agents report)
1. **Integrate.** Read each agent's report and check for conflicts in shared files (`generate_clips.py`, `common.py`). Fix anything broken. Confirm that `config/STORY_READY`, the keyframes and the VO exist.
2. **Generate clips (background, several hours).**
   `.venv\Scripts\python.exe scripts\generate_clips.py --provider local --parts 1 2 3 4 --candidates 2`
   Part 1 runs first so it can be reviewed early. Each clip chains from its keyframe or the previous clip's last frame (`resolve_init`).
3. **Select takes.** For each shot, pick the best candidate (identity/style consistency vs the reference, no morphing, no on-screen text) using contact sheets; promote the winner to `{take}.mp4`. Delegate per part to agents if the volume is large.
4. **Render** each part in both formats: `scripts/render_episode.py --part N --format both`. Then run `scripts/check_cadence.py` on every output, which must report zero duplicate-frame runs or reversals.
5. **Independent review agent (fresh, Opus)** per part, compared against `assets/reference/clip1_reference.mp4`:
   - smoothness
   - identity and style consistency
   - HUD and caption legibility and placement
   - voice match and sync
   - mix loudness of -14 LUFS
   - story clarity

   Regenerate weak shots (new seed) and re-render. At most 2 loops per part.
6. **Extras:** `scripts/make_extras.py --parts 1 2 3 4` (SRT, thumbnails, posting kit).
7. **Deliver:** send all 8 MP4s plus thumbnails. Re-enable or delete the `CornerBoothToYale-Daily` task (it has been obsolete since the move to local GPU), and update README.md.

## Critical files
- `config/part1..4.json`, `config/keyframes.json`
- `scripts/generate_clips.py` (`resolve_init` supports `kf_*`; `local` provider)
- `scripts/generate_audio.py` (clone engine)
- `scripts/make_keyframes.py`
- `scripts/render_episode.py`, `scripts/enhance_clips.py`, `scripts/check_cadence.py`
- `scripts/common.py` (`clip_sources`, FPS)
- `scripts/gpu_lock.py`

## Verification
- `check_cadence.py` passes on all 8 outputs.
- ffprobe: 24 fps, expected duration, AAC present.
- ebur128 ≈ -14 LUFS, true peak ≤ -1.5 dBTP.
- Contact sheets every 0.5 s around each cut, viewed for identity and style drift and HUD overlap.
- Voice similarity score (clone vs reference) beats the edge-tts baseline.
- The reviewer agent signs off per part.

## Note on permissions
`claude --dangerously-skip-permissions` is a terminal launch flag. In this app the permission mode is set in the mode picker by the message box; Claude cannot change it for the user.
