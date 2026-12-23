# Look bible + frame QA (Lane A, local renders)

Learned from matching the user's Higgsfield/Seedance clips. Read this before staging or rendering any shot.

## 1. Character likeness comes first
- Every figure must match its `characters/<ID>/refs/` sheets (hero, turnaround, expressions, actions, details) and the
  Higgsfield clips. Off-model hair, face print, outfit print, glasses or proportions = the frame fails.
- Figures: `figure_ref.py` (sheet-projected parts, `BRICK_FIG=ref`) with sculpted hair (`BRICK_HAIR=sculpt`).
  Face expressions are decals toggled per frame.
- Hair: GRANDMA = mid silver-grey #9A9B9F, glossy (roughness 0.34), low bump (0.12); lighter greys read as white foam.
  GRANDPA = #ECEBE7 white. Shared fixes live in `likeness_fixes.py` (e.g. CHEF's modelled toque + rounded tufts).
  Keep Nai Nai turned toward camera; her curls cover the face side-on.
- Grandpa = tall rounded swept-back pompadour, combed ridges, full sides over the ears (never a flat cap).
  Compare hair silhouettes against the turnaround sheet: a flat or lopsided hair mass is the most common likeness fail.
- Arms are single hinged blocks (minifig style). Cheer = forward-up V (pitch about -165, splay +/-22). Never swing arms
  sideways past 90 degrees: they detach visually. Plate stacks use `carry` (arms about -48), not `hold` (-80).

- Review lessons:
  - Classroom/cool sets: add a soft camera-side fill, or Leo's face goes dark tan.
  - Very close macro framing blurs arms and props into blocks; medium framing at f/0.35 reads better.
  - Keep heads clear of the wide boss bar.

## 2. Set and light (match the HQ clips)
- Dark varnished wood walls, red channel-tufted booths, many ribbed red lanterns with gold tassels, framed landscapes,
  red posters, a navy pennant with the Yale crest + "YALE".
- Warm lantern key, soft bloom and vignette (director `grade()`), neutral skin (day grade about [0.99, 1.0, 0.99]).
  Night exposure 0.35.
- 24 fps, OIDN denoiser, shallow depth of field.

## 3. Framing
- Close and medium shots like Seedance, not wide stage shots. Two-shots side by side at the table.
- Nobody between camera and the main character. No arm actions reaching toward the lens: they become big blurred blocks.
- `look_at` can turn faces away. Prefer small `look` plus mark rotation.
- Hide lanterns, booths and scroll rods per shot when they block dressing.
- Leave clean space (usually top right) for the HUD panel.

## 4. HUD + captions (always keep them)
- Game-HUD panels: chamfered translucent teal-black box with a glowing border; gold (COMBO), cyan (RANDOM ENCOUNTER,
  APPLICATION SUBMITTED, FINAL STAGE), orange (TIME REMAINING); optional progress bar.
- Subtitles: white Segoe UI Bold, dark outline, soft shadow, bottom centre.
- Both are drawn by `overlay.py` (`hud()`, `subtitle()`) and composited after render, never inside Blender.

## 5. Frame QA loop (every frame, every time)
Score each frame out of 10 with the reference sheet and an HQ frame side by side:

| Category | Points | What it checks |
|---|---|---|
| Likeness | 0-3 | Matches the reference sheets |
| Set and light | 0-2 | Matches section 2 |
| Framing and DOF | 0-2 | Matches section 3 |
| Polish | 0-2 | No floating parts, intersections, missing textures, noise or stretched decals |
| Story beat | 0-1 | The frame plays the intended beat |

- Under 8: redo that frame and re-grade (up to 5 tries). A visible off-model detail caps the frame at 7.
- Keep a LESSONS list and apply it to later shots.
- After the author finishes, an independent reviewer blind-grades every frame before reading the author's scores.
- Show the user graded sample boards (original | new, with HUD) and get approval before full motion renders.

## Motion lessons (full-HD pass)
- A middle-frame still can hide motion bugs. Grade 6+ frames spread across each clip, and check the background for flicker and jumps.
- Walk-ins: if `cam.on` includes a walker, the camera chases them and its angle snaps when the walk ends. Set `"frame_end": true` in `cam`, so the shot is framed on where everyone ends up and the walker enters a steady frame.
