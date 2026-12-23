# Renderer smoothness + polish pass — plan

Project: `...\scratch-2026-12-20-2784e1` (call it ROOT). Scratch: `C:\Users\justi\AppData\Local\Temp\claude\s\164568186216\scratchpad\smooth\`
Owned files: `scripts/render_episode.py`, `scripts/enhance_clips.py`, `scripts/common.py`, new `scripts/check_cadence.py`. Enhanced outputs in `assets/clips/enhanced/`. Do NOT touch config/, generate_*.py, source clips.

## Done so far (measurements, backups)
- Backups: `smooth\before_part1_{vertical,horizontal}.mp4`, `smooth\backup_scripts\*.py`.
- Before cadence (in-memory probe, 160x90 luma MAD): `output/part1_horizontal.mp4` 30 fps, 1200 frames, **160 duplicate frames** (every 5th frame = 24->30 pulldown + 0.76x slowdowns), whip smear/flash spikes at every cut.
- Source findings:
  - `assets/clips/p1_c2a.mp4`, `p1_c2b.mp4`: 832x480 **16 fps**, 81 frames (5.06 s).
  - `assets/clips/enhanced/p1_c2a.mp4`: 30 fps minterpolate mci (warps).
  - `assets/clips/fallback/p1_c3.mp4`: 24 fps but **32 baked-in dup frames** (16->24 `fps=` conversion of p1_c2a/b inside; frames 1-37, 108-153, 173-191). `fallback/p1_c4.mp4`: 13 dups (frames 160-196). (Coordinator: these belong to the OLD story and will be removed at integration; still used by clip_sources for ids p1_c3/p1_c4 for now.)
  - reference: 24 fps, 0 dups.
- RIFE: `D:\CornerBoothAI\ComfyUI` is being installed right now (no custom_nodes/ComfyUI-Frame-Interpolation, no venv inside, GPU RTX 3070). Not usable yet.
- 16->24 evaluation on p1_c2a (strips in `smooth\interp\*_86.png`, frames 86-97 = laptop-open hand motion):
  - `fps=24` (dup): 1 frame in 3 repeated -> 2:1 judder (rejected).
  - `minterpolate mci/aobmc` (current): interpolated frames 92/94/95 show blocky tearing/warping of hands and laptop lid — reads as glitch (rejected; `obmc/epzs` variant produced byte-identical output).
  - `framerate=fps=24` (linear blend): every 3rd frame is a pure source frame, the other two are 1/3-2/3 blends; fast hand motion shows double-exposure that reads like motion blur, no geometry warps, even cadence, zero dups. **Chosen** fallback until RIFE exists.
- New story (config/STORY_READY): Part 1 ~58 s, ids p1_c1..p1_c8; `hud.objective` ("" = hide), `hud.orders`; p1_c5..c8 have no clips -> Ken Burns fallback on reference; p1_c3/c4 hit old fallback clips. `make_extras.py` imports `RE.build_timeline`, `RE.take_list` (unpacks 4-tuples), `RE.parse_range`, `RE.GRADES`, `RE.episode_final_state()[0]` — keep these signatures.

## Changes

### common.py
- `FPS = 24`.
- `video_info(path)` -> (w, h, fps, nb_frames, duration) via ffprobe.
- `clip_meta(path)` reads enhance sidecar `<enhanced>.json` ({src_fps, method, real_fps, dups_repaired, version}).
- `INTERP_VERSION = 2`; `interp_16_to_fps_filter()` = `framerate=fps=24` (shared by enhance + renderer on-the-fly fallback).
- `_enhanced()` only prefers an enhanced copy whose sidecar version is current (old 30 fps mci outputs are ignored until regenerated).

### enhance_clips.py (rewrite)
- Probe fps; low-res luma dup scan of every clip.
- fps >= 24: Lanczos scale to 1280x720 only if smaller (keep higher), `unsharp=5:5:0.45`; no interpolation. If baked-in dup frames are found (fallback clips), repair them: group dups into regions (not crossing cuts), keep unique frames, re-space them evenly over the region and synthesize the in-between frames by linear blend (same method as framerate; frames within 8% of a source frame use it directly). Streaming numpy implementation, piped to libx264 crf 14.
- fps < 24: RIFE if available (`RIFE_CMD` env template `{in} {out} {fps}`; auto-detect reports whether `D:\CornerBoothAI\ComfyUI\custom_nodes\ComfyUI-Frame-Interpolation` / rife weights exist), else `framerate=fps=24` blend + scale + mild unsharp.
- Sidecar json per output (method: native | dedup-blend | blend | rife, real_fps, dups_repaired). Re-runs when sidecar missing/old version or source newer. Docstring documents the mci-vs-blend-vs-dup decision.

### render_episode.py
1. Timing (frames-based, 24 fps):
   - `take_info(clip)` -> takes with fps + `slow_ok` (real >= 24 fps & method native/rife; reference = native). `take_list` keeps its 4-tuple API.
   - `build_timeline`: play takes at 1.0x. Use ALL takes of a segment (as many as fit with >= MIN_PART_SEC each); water-fill the segment frames across takes (each part <= its available frames). If total < segment: if all takes `slow_ok`, uniform slowdown down to MAX_SLOW=0.85x via `framerate` resample (blend, never dup); remaining shortfall -> **hold** on the last part. `warn()` with seconds missing + "add shots / shorten time_range".
   - Conservative frame counts (floor, -1 frame safety when resampled) so decode never runs short.
   - Remove `frame_map` ping-pong entirely; `idx` = identity + held last frame.
2. Hold: last part ends on the cleanest frame among its last 8 live frames (least motion from analysis diffs) and continues with a smooth digital push-in (zoom velocity ramps up from 0 over 1 s starting ~1 s before the hold, ~3%/s, capped 1.12x, PIL bicubic box resize) — no freeze, no reversal.
3. Ken Burns fallback: 1.0x (was 0.7x with dups), hold last frame while the KB zoom keeps moving.
4. Decode chain: `fps=24` only when source fps == 24 and speed 1.0; otherwise `framerate=fps=24` (blend). Analysis uses the identical chain so head-tracking/face maps stay frame-exact.
5. Cuts: remove whip smear + white flash (segment cuts) and take-cut flash; hard cuts. Optional 3-frame dip only when adjacent clips both declare different `location` (or `transition: "dip"`). Remove auto `whoosh.wav` at every cut from the audio mix (it accompanied the whip; story now places whooshes explicitly). Alert slam shake kept but smooth decaying sinusoid instead of per-frame random jitter.
6. HUD:
   - Quest panel: position chosen per shot, switched instantly at the cut frame, no re-boot/scan, no duplicate; boot only at episode start. Higher hysteresis + min 3 s between relocations + fewer horizontal candidates to stop churn. Remove random 1-frame flicker dips (read as glitches); keep subtle shimmer.
   - New `hud.objective`: small cyan holo sub-line under quest panel; typewriter (time-based ~30 chars/s with cursor) on change; quick erase before retype; "" hides (collapse 0.2 s). Carries forward.
   - New `hud.orders`: chip "ORDERS: N" under the stamina bar; fade/slide in on first appearance (after title card), bump (ease-out-back scale) + white flash 0.4 s on change. Carries forward. Both included in HUD layout rects (face avoidance).
   - All animations time-based (t), END_FADE -> 0.42 s.
7. Write cut sidecar `output/_tmp/part{N}_{fmt}_cuts.json` (segment cuts, take cuts, intra-take shot cuts, hold spans, dips) for check_cadence.
8. Keep: head-tracking vertical crop, caption face-avoidance, audio mix/loudnorm, ending fade.

### check_cadence.py (new)
- Decode video(s) at 160x90 gray; per-frame MAD.
- Duplicate: d < max(0.3, 0.12*min(neighbour motion)) while neighbours move (> 0.8) -> fail. Report runs.
- Reversal: palindrome test MAD(f[i+1], f[i-1]) < 0.5*d with motion -> fail (ping-pong turnaround). Global-motion (phase-correlation) direction flips reported as info.
- Spikes: d > max(12, 4x local median) not at a cut (sidecar cuts ±1 or auto-classified scene change via low correlation); outlier frames (frame differs from both neighbours, neighbours similar) -> fail.
- Holds listed from sidecar; summary + `--json`; exit 1 on problems.

## Verification
1. `check_cadence.py` on before files (expect ~160 dups, spikes) and on sources (fallback dups).
2. `enhance_clips.py --force`, re-check enhanced clips (0 dups).
3. `render_episode.py --part 1 --format both` (re-run if config schema changes), log render time.
4. `check_cadence.py` on both outputs with sidecars -> 0 dups, 0 reversals, 0 unexplained spikes.
5. Frame strips around every cut + objective/orders change + relocation + hold, viewed with Read.
6. Report changes, before/after numbers, render time, shot-list guarantees (e.g., takes must cover each segment at 1.0x: sum of take lengths >= time_range span; 5 s clips => >= ceil(span/5) shots per segment; >= 1.5 s per shot).
