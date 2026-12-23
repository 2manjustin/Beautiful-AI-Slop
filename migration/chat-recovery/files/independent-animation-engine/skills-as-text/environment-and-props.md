---
name: environment-and-props
description: Build and reuse modular sets (restaurant) and props with named marks and surfaces so every episode uses the identical location.
---

# environment-and-props

## Purpose
Episode 10's restaurant is byte-identical to Episode 1's: sets are built once and appended.

## When to use
Adding a location or prop, or changing set dressing canon (e.g. pennant text).

## Inputs
engine/environment.py builders; layout parameters.

## Outputs
assets/environments/<name>/<name>.blend + layout.json (marks with heading/seat_height, surfaces, camera_bounds, lighting_target); assets/props/props.blend + props.json.

## Dependencies
Blender 4.x.

## Workflow
1. Build the set; marks are the only way scenes place characters by name.
2. Props are appended under an anchor empty prop_<name>; place with `at` (surface/mark) + offset/rot_deg.
3. After changes, re-render an existing scene still to confirm nothing moved.

## Commands
```bash
blender -b -P scripts/build_environment.py
```

## Examples
Restaurant marks: boothA_back_center (seat 0.45 m), boothA_back/front_left/right, boothA_aisle_left/right, boothB/C_back_center, kitchen_window, counter_register, entrance, floor_center, floor_aisle. Props: laptop (unbranded), tray_bao, plate_bao, teapot, tea_cup, pitcher, menu, envelope, backpack, book_stack.

## Verification
layout.json lists every mark used by episodes (validator checks); a still from SC01 is unchanged.

## Common mistakes
Branded props (no logos); moving a mark after scenes depend on it (add a new one instead).

## Troubleshooting
Backrest on the wrong side → booth `facing` sign; character floating when seated → seat_height + leg_d/2 placement in scene.build.
