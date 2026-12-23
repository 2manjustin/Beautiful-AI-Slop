# Brick Sitcom rebuild: progress report and render handoff (2026-12-21)

> **UPDATE: Claude B is on the SAME PC.** There is only one RTX 3070, so a second render would only slow both down.
> **Claude B: do NOT run `render_B.sh` or any other GPU render.** Claude A's single queue now renders Episode 3 too.
>
> Claude B's job is read-only QA. As each shot finishes, grade it:
> - Finished shots have a `ROOT/swarm/final/<EP>/sNN.done` marker. Watch `ROOT/swarm/final/queue.log`.
> - Make contact sheets with `final_B/qa_sheet.py`, but point it at the frames in `swarm/final`: copy it into
>   `swarm/final`, or run `swarm/final/qa_sheet.py`.
> - Grade with `ROOT/swarm/QA.md` against the reference sheets.
> - Write your scores and concrete fixes to `ROOT/swarm/final_B/qa/grades_B.json`.
> - Don't edit engine or episode files; tell the user what should be fixed.
>
> Sections 3–5 below only apply if Claude B ever moves to a second computer with its own GPU.

The user's video (`ref2/sample.mp4`, 306 s, 1920x1080, 24 fps) is being rebuilt, keeping its ORIGINAL audio. Every
character segment is rendered in our own full-HD Blender style, so the whole video has one continuous look. The navy
title/progress cards (segments 0, 10, 20, 33, 44, 51) stay as they are. Subtitles and game-HUD boxes are re-composited
on top.

The rendering is split between two Claude sessions:
- **Claude A**: the original session.
- **Claude B**: you, if you were handed this file.

---

## 1. Where everything is

Root: `ROOT = C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad`

| What | Path |
|---|---|
| User's video and segment table (52 segments, absolute times) | `ROOT/ref2/sample.mp4`, `ROOT/ref2/segments.json` |
| Render engine (shared, do not edit) | `ROOT/swarm/D/skill/scripts/` (`director.py`, `brick_engine.py`, `figure_ref.py`, `figure_hq.py`, `likeness_fixes.py`, `set_ep2..5.py`) |
| Episode shot lists | `ROOT/swarm/D/skill/episodes/vid_EP2.json` ... `vid_EP5.json` (soon also `vid_EP1.json`, `vid_EP4hq.json`, `vid_EP5hq.json`) |
| Python (Blender bpy 5.3.1, Python 3.13) | `C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe` |
| Claude A's render output | `ROOT/swarm/final/<EP>/shots/sNN/0001.png ...` and the queue log `ROOT/swarm/final/queue.log` |
| **Claude B's render output** | `ROOT/swarm/final_B/<EP>/shots/sNN/` and the script `ROOT/swarm/final_B/render_B.sh` |
| QA rubric and look bible | `ROOT/swarm/QA.md`, `C:/Users/justi/OneDrive/Desktop/AI slop for claude/src_extract/brick-sitcom-studio/references/look-and-qa.md` |
| Character reference sheets | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/src_extract/brick-sitcom-studio/characters/<ID>/refs/*.png` |
| Subtitle/HUD overlays and splicer | `ROOT/swarm/splice/overlay.py`, `ROOT/swarm/splice/splice.py`, `ROOT/swarm/final/build_plan.py` (all overlay times live there) |
| Grades so far | `ROOT/swarm/final/qa/grades.json`, contact sheets `ROOT/swarm/final/qa/*.jpg` |
| Previews sent to the user | `C:/Users/justi/OneDrive/Desktop/AI slop for claude/samples/preview_EP4.mp4`, `preview_EP5.mp4` |

## 2. Progress

| Part | Segments | Status |
|---|---|---|
| Ep 4 rebuilt shots | 40–43 | Rendered full-HD, graded 8 / **4** / 8.5 / 8. Shot 2 (seg 41) failed on a camera bug, now fixed (`cam.frame_end`); re-render queued (Claude A). |
| Ep 5 rebuilt shots | 45, 46, 47, 49, 50 | Rendered and graded 8 / 8 / 8.5 / 8.5 / **7**. Shot 5 (seg 50) had expressions missing, now fixed in timing.json; re-render queued (Claude A). |
| Ep 2 rebuilt shots | 11–19 | **Rendering now on Claude A**, started 13:12. Known issues fixed beforehand (confetti, receipt). |
| Ep 3 rebuilt shots | 21–32 | **Claude B: render now** (section 3). Fixes are already in (tray, booth wall, walk-in camera). |
| Ep 1 (ex-Higgsfield) | 1–9 | An agent is staging stills in `ROOT/swarm/EP1/`. **Claude B renders these after the user approves the stills.** |
| Ep 4 / Ep 5 (ex-Higgsfield) | 34–39, 48 | An agent is staging stills in `ROOT/swarm/EP4hq/`, `ROOT/swarm/EP5hq/`. Claude A renders after approval. |
| Final splice | all | Claude A, once everything is graded 8 or higher. |

Speed: about 9–10 s per 1920x1080 frame on the RTX 3070 (24 samples).

The split, about half each:
- **Claude A**: Ep 2 (49.8 s), the two redos (17.5 s) and segs 34–39 + 48 (35 s). Total ≈ 102 s.
- **Claude B**: Ep 3 (51.8 s) and Ep 1 (71.1 s). Total ≈ 123 s.

**Important: one GPU.** If Claude B runs on THIS same PC, both renders share one RTX 3070 and nothing gets faster.
Each one just slows down to about half speed. The split only saves time when Claude B runs on **a second computer with
its own GPU** (section 5).

## 3. Claude B: render Episode 3 now

```bash
bash C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/final_B/render_B.sh ep3 > C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/final_B/ep3.log 2>&1
```

- Run it in the background. It takes about 5–6 hours.
- It is resumable: it skips shots with a `final_B/EP3/sNN.done` marker.
- Shots 1 and 10 use 48 samples (bright laptop screens); the rest use 24.
- Episode 3 segment ↔ shot map: shot k = segment 20 + k (shot 1 = seg 21 ... shot 12 = seg 32). The `final/EP3/sNN.done` files on Claude A's side only mark the shots as claimed by B, so Claude A's queue skips them. Do not delete them.

**Grade every shot** as it finishes. The user's rule: grade every clip 1–10 and redo anything under 8.

1. Make a contact sheet:

   ```bash
   C:/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/final_B/qa_sheet.py EP3 <shot>
   ```

   It writes 6 frames spread across the clip to `final_B/qa/EP3_sNN.jpg`, plus a flicker number. A top-band diff over about 5 means a camera jump or cut.
2. Look at the sheet and grade it with `ROOT/swarm/QA.md`: likeness 3, set/light 2, framing 2, polish 2, story 1. An off-model detail caps the score at 7. Check every frame, not just the middle one.
3. Record the grade in `final_B/qa/grades.json`.
4. To redo a shot: fix only `vid_EP3.json` or `set_ep3.py` (back up first), delete `final_B/EP3/sNN.done`, and run again.

Things the user cares about most:
- Likeness to the reference sheets.
- Smooth motion.
- The YALE crest pennant.
- Faces never covered.
- Expressions that match the line, e.g. "Oh no" must look worried.

## 4. Claude B: Episode 1 (after the user approves its stills)

1. When `ROOT/swarm/EP1/NOTES.md` has a render recipe and the user has approved `ROOT/swarm/EP1/board.jpg`, copy `ROOT/swarm/EP1/timing.json` to `ROOT/swarm/final_B/EP1/timing.json`.
2. Check the recipe for any per-shot environment variables. If it needs some, add them to the `ep1` case in `render_B.sh` as `run EP1 <shot> 24 VAR=value`.
3. Run `bash .../final_B/render_B.sh ep1`, then grade the shots as in section 3.

Claude A's `build_plan.py` already reads Episode 1 and Episode 3 from `final_B`.

## 5. If Claude B is on another computer

1. Unzip `render_package_B.zip`.
   - It contains the engine (`swarm/D/skill`), `final_B` and the docs.
   - Place it so `swarm/` keeps its layout.
2. Change `R` and `PY` at the top of `render_B.sh`.
3. Make a Python 3.13 venv and run `pip install bpy==5.3.1 numpy pillow`.
4. Make sure ffmpeg is on PATH.
5. Set `BRICK_GPU=1` for an NVIDIA GPU (OptiX/CUDA).
6. When it finishes, send back each shot as a lossless or near-lossless clip and Claude A will splice it in. For example:

   ```bash
   ffmpeg -framerate 24 -i shots/s01/%04d.png -c:v libx264 -crf 12 -pix_fmt yuv420p EP3_s01.mp4
   ```

   Alternatively, copy the `final_B/EP3/shots` folders back into the same path on this PC.

Episode 1's shot list comes from the staging agent on this PC: copy `vid_EP1.json`, `set_ep1.py` and `EP1/timing.json` over when they're approved.

## 6. Rules (from the user)

- Never spend Higgsfield credits; never enter passwords; no downloads without asking the user.
- Don't delete anything outside your own output folders.
- Show the user samples/stills before full renders of new material.
- Likeness to the Higgsfield cast and one continuous look are the top priorities.
