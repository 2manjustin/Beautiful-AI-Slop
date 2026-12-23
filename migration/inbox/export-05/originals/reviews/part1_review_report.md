I reviewed Part 1, fixed the HUD, vertical crop, caption placement, ending and audio mix, and re-rendered both formats. Three render iterations were used, which is the full budget. The final render exited cleanly (about 90 s), and I checked both before/after comparison sheets.

**Changed files**
- `scripts/render_episode.py`: all the fixes below are general and data-driven, so Parts 2–4 get them too.
- `config/part1.json`: only the `vertical_focus_x` values (c1 0.40, c2a 0.33, c2b 0.33, c3 0.38, c4 0.35). These are now just starting values; the automatic head tracking does the real framing.

The original files are backed up as `render_episode.py.orig` and `part1.json.orig` in `C:\Users\justi\AppData\Local\Temp\claude\s\164568186216\scratchpad\review\`.

### Findings

| # | Issue | Severity | Fixed? How |
|---|---|---|---|
| 1 | Horizontal: the quest panel covered the "LE" of the YALE pennant (top right) | High | **Yes.** The panel position is now chosen per shot to avoid covering the pennant and faces, with a resistance to moving so it doesn't jump around. It moves to the right-middle when that frees the pennant (e.g. 13 s, 26 s, 29 s); otherwise it stays top-right. Pennant covered went from 15–31% to 0–18%. |
| 2 | Quest panel text smaller and dimmer than the reference | High | **Yes.** The panel now sizes itself to its text. Body text is 64 px vertical / 56 px horizontal (was 46), header 40/34. The outline is brighter with a near-white core, and the glow, fill and progress bar are stronger. Close-ups match the reference look. |
| 3 | Vertical crop cut the character off (c2a, ~14.5 s in c2b, the third shot of c3, the first shot of c4) | High | **Yes.** The vertical crop now follows the head automatically, keeping a 12% margin and showing as much pennant as fits, and it resets at each cut. **Trade-off:** in vertical medium shots the pennant mostly falls out of frame, because the narrow crop can't hold both the head and the pennant. |
| 4 | Captions covered the face in the c3 close-up (~19.5–22.5 s), both formats | High | **Yes.** Each caption chunk is placed where it hides the least face. Vertical captions move above the head; horizontal ones move to the left third or a lower line. 8 vertical and 6 horizontal chunks moved. |
| 5 | Vertical stamina box sat over the hair | Medium | **Yes.** It now stacks under the quest panel and moves with it. |
| 6 | Alert banner covered the face (vertical) and the banner hero prop (horizontal) | Medium | **Yes.** Vertical alert moved to y=880; horizontal alert moved to the bottom (y≈966), and the caption moves out of its way. |
| 7 | Popups (+30 INT, +15 XP) collided with captions | Medium | **Mostly.** They now avoid the captions, alert and quest panel. **Not fixed:** in vertical, +30 INT at 14.5 s overlaps the top of the hair and +15 XP at 22.5 s sits on the forehead. Both are small and the eyes stay clear. |
| 8 | Ending: the alert flew out at ~36 s, leaving ~4 s of dead air, and the boss-wave music was cut off hard at 40 s | High | **Yes.** An alert in the last segment now holds to the end as a cliffhanger. The picture dips to black over 10 frames and the audio fades over 1.2 s. The voiceover ends at ~33.7 s, so no word is clipped. |
| 9 | Mix: sound effects at −2.5 dB, louder than the voiceover; background music too low (−10.5 dB plus ~10 dB ducking); loudness normalization not truly linear | High | **Yes.** Each effect now has its own gain (−5 to −13 dB). The music sits at −6 dB and drops another 7 dB under speech and 10 dB under the music stings, timed from the word timings. A limiter before normalization keeps the final pass linear, and the log confirms `normalization_type=linear`. |
| 10 | Caption timing vs audio | Low | **No change needed.** Word highlights land about 30–70 ms early. Line breaks are fine (at most 4 words per chunk). |
| 11 | Title card small | Low | **Yes.** Larger text (title 48/46 px, shrinks to fit). |
| 12 | Quest panel flicker too strong | Low | **Yes.** Toned down, and the panel replays its boot-up animation when it moves. |
| 13 | Colour consistency between the reference and the generated clips | — | **OK.** Both are consistently warm; nothing to fix. |
| 14 | Out of scope, not touched | Info | Stopgap c3/c4 footage (c4's ping-pong loop plays the taping in reverse); a cyan glint at the right edge of the c3 close-up; small HUD-like artifacts baked into the generated clips; vertical softness from upscaling a ~263–405 px-wide crop. |

### Measured loudness (EBU R128, final mp4s)

| File | Integrated | True peak | Loudness range |
|---|---|---|---|
| `output/part1_vertical.mp4` | −13.9 LUFS | −1.8 dBTP | 10.0 LU |
| `output/part1_horizontal.mp4` | −13.9 LUFS | −1.8 dBTP | 10.0 LU |

Before the fix it was −14.5 LUFS, −1.4 dBTP (over the −1.5 ceiling), LRA 12.5. Now the background music sits about 10 dB below speech during pauses.

### Before/after comparison sheets
- `C:\Users\justi\AppData\Local\Temp\claude\s\164568186216\scratchpad\review\compare_vertical.jpg` (2.0, 10, 14.5, 19.5, 21, 22.5, 26, 33.6, 39 s)
- `C:\Users\justi\AppData\Local\Temp\claude\s\164568186216\scratchpad\review\compare_horizontal.jpg` (10, 13.8, 19.5, 21, 26, 29.1, 34, 39 s)

The original renders are kept as `before_vertical.mp4` and `before_horizontal.mp4` in the same review folder.