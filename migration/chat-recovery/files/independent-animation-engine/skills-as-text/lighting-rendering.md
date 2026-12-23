---
name: lighting-rendering
description: Pick lighting looks and render quality presets (draft → final, horizontal/vertical) and know their real cost on this hardware.
---

# lighting-rendering

## Purpose
Consistent looks per mood and predictable render times.

## When to use
Choosing a scene's look; making previews vs finals; vertical (9:16) deliveries.

## Inputs
lighting/presets.json (`lighting` looks, `render` qualities), scene `lighting`, `quality`, `orientation`.

## Outputs
EEVEE settings applied in the scene build.

## Dependencies
Blender 4.x, xvfb on headless machines.

## Workflow
1. Looks: studio_sheet, warm_restaurant, night_study, morning_daylight, afternoon_sun, golden_hour, night_street, rainy_day, emotional_indoor, nostalgic_flashback, dramatic_reveal, quiet_study.
2. Quality: draft 640×360/8, preview 854×480/16, standard 720p/48, final 1080p/96, sheet 1024²/32, vertical_final. Draft/preview drop practical-lamp shadows and SSR for speed.
3. Iterate in draft stills, review in preview, deliver in final on a GPU machine.

## Commands
```bash
python3 scripts/produce.py SCENE.json --quality draft --still 60
python3 scripts/produce.py SCENE.json --quality preview
```

## Examples
Measured on 4 CPU / no GPU: draft ≈ 2.4 s/frame, preview ≈ 8.5 s/frame (whole-scene averages; a single isolated preview still measured 16 s). --jobs 3 gave no speed-up (llvmpipe already uses all cores).

## Verification
Skin and outfit colours stay close to the palette in the look (no blown faces); render time per frame as expected.

## Common mistakes
Bright practical light near a face (night_study laptop was blowing out CHAR_01 - fixed to 4 W area light); judging colour on draft.

## Troubleshooting
Cycles 'Build without OpenImageDenoiser' → Ubuntu Blender; use EEVEE or install Blender from blender.org. Blotchy walls → many shadowed lamps at low samples: use standard+ or keep practical shadows off.
