# Corner Booth to Yale — 4-part short-form pipeline

```
config/        episodes.json, part1..4.json   (sanitized visual prompts, VO, SFX cues, HUD states, keyframe chain)
scripts/       generate_clips.py  enhance_clips.py  generate_audio.py  generate_sfx.py  render_episode.py  daily_job.ps1
assets/        reference/ (your verified Clip 1 + keyframes)  clips/ (+enhanced/, fallback/)  voiceover/  sfx/
output/        part{N}_vertical.mp4 (1080x1920)  part{N}_horizontal.mp4 (1920x1080)
```

## Run

```powershell
.venv\Scripts\python.exe scripts\generate_clips.py --parts 1 2 3 4 --no-alts   # visuals (image-to-video, keyframe-chained)
.venv\Scripts\python.exe scripts\enhance_clips.py                              # 16fps->30fps interpolation + 720p upscale
.venv\Scripts\python.exe scripts\generate_sfx.py
.venv\Scripts\python.exe scripts\generate_audio.py --parts 1 2 3 4              # edge-tts VO + word timings
.venv\Scripts\python.exe scripts\render_episode.py --part 1 --format both      # add --preview for a fast half-res check
```

## Clip providers (first one with a key wins; force with `--provider`)

| provider | env var | notes |
|---|---|---|
| veo | `GEMINI_API_KEY` (`VEO_MODEL` optional) | best quality |
| runway | `RUNWAYML_API_SECRET` | gen4_turbo i2v |
| fal | `FAL_KEY` | Kling 2.1 i2v |
| wan | none (`HF_TOKEN` raises quota) | free Wan 2.2 HF Space — ~2 clips/day anonymously |
| ltx | none | free LTX-Video Space (shares the same ZeroGPU quota) |

Every clip starts from a keyframe (`init`): a reference frame or the last frame of an earlier clip,
so character, booth, banner and lantern lighting stay consistent. Prompts are visuals-only and pass
`sanitize_prompt()` (no "Yale", "student", "blocky", game IP, etc.). "Yale" lives only in VO, captions and HUD.

## Auto-continue

Windows scheduled task **CornerBoothToYale-Daily** runs `scripts/daily_job.ps1` daily: it spends the
free GPU quota on the next missing main clips (Part 1 first), enhances them, and re-renders any part whose
footage changed. Log: `output/daily_job.log`. Remove it with:

```powershell
Unregister-ScheduledTask -TaskName CornerBoothToYale-Daily -Confirm:$false
```

Until a clip is generated, the renderer uses `assets/clips/fallback/<id>.mp4` (cut from real footage) or a
slow push on the reference, so every part always renders.
