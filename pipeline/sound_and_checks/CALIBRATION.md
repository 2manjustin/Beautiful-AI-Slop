# How the quality floor got its numbers

Measured on 23 December 2026 with `quality_floor.py`. Approved pictures were only read, never changed.

"Approved" means here: the benchmark pictures, the 12 stills of Episode 1, and the finished shots of Episode 3 (sent) and Episode 4 (released).
All 1,195 pictures of these groups pass. The shot `h3a` is included, although its video step had failed; its pictures are complete.

## What was measured

| Group | Pictures | Brightness | Colour strength | Warmth | Sharpness | Highlights | Largest burnt square |
|---|---|---|---|---|---|---|---|
| Benchmark | 6 | 0.357 to 0.389 | 0.577 to 0.629 | 0.203 to 0.282 | 0.140 to 0.318 | 0.872 to 0.944 | up to 0.021 |
| Episode 1 stills | 12 | 0.287 to 0.481 | 0.554 to 0.737 | 0.204 to 0.330 | 0.188 to 0.426 | 0.782 to 0.964 | up to 0.067 |
| Episode 3, evening | 796 | 0.275 to 0.410 | 0.468 to 0.747 | 0.068 to 0.297 | 0.235 to 0.478 | 0.783 to 1.000 | up to 0.067 |
| Episode 4, evening | 194 | 0.283 to 0.465 | 0.543 to 0.755 | 0.213 to 0.341 | 0.049 to 0.468 | 0.785 to 0.839 | 0 |
| Episode 3, night (`s3`) | 99 | 0.158 to 0.217 | 0.684 to 0.740 | -0.037 to -0.007 | 0.223 to 0.284 | 0.822 to 0.852 | up to 0.059 |
| Episode 3, screen (`s8a`, `s8c`) | 88 | 0.408 to 0.521 | 0.261 to 0.476 | 0.085 to 0.192 | 0.584 to 0.679 | 0.988 to 0.996 | 0.126 to 0.141 |
| Put aside: burnt `s5b` | 82 | 0.375 to 0.393 | 0.616 to 0.634 | 0.225 to 0.241 | 0.246 to 0.279 | 1.000 | 0.082 to 0.126 |

Brightness, colour, sharpness and highlights go from 0 to 1. Warmth is red minus blue. The burnt square is a share of the picture width.

## The limits

| Mood | Brightness | Colour strength | Warmth | Largest burnt square |
|---|---|---|---|---|
| evening | 0.250 to 0.513 | 0.427 to 0.818 | 0.055 to 0.381 | 0.074 |
| night | 0.132 to 0.299 | 0.427 to 0.818 | -0.081 to 0.381 | 0.074 |
| screen | 0.250 to 0.563 | 0.231 to 0.818 | 0.051 to 0.381 | 0.155 |

For every mood: sharpness at least 0.039, highlights at least 0.715, noise at most 0.0036 (approved: up to 0.0018),
difference between light and dark at least 0.10 (approved: from 0.156; plain grey: 0).
The limits are the benchmark range times the factors in `templates/floor.json`. New benchmark pictures move the limits.

## What we learned

- The older limits refused many good shots. One middle picture of each of 18 finished shots was tested with the old
  mood "evening": 11 were refused. (The night shot is one of them; the old program also had a night mood, which was not tried.)
- Counting all burnt points does not work: letters on the Yale flag and a bright window count as much as a burnt face.
  The largest solid burnt square separates them.
- The gap there is small: 0.067 is approved, 0.082 was put aside. A slightly burnt face can still pass. Look at faces yourself.
- An earlier version of `s6` that was also put aside passes. Its numbers are good, so the reason was something no number shows.
- `h1` of Episode 4 is a soft, moving close-up. Because it counts as good, the sharpness limit is low. Slightly soft pictures pass.

## Measure again

When you approve a new kind of shot: `PY -X utf8 sound_and_checks/quality_floor.py --measure FOLDER`.
Change the factors in `templates/floor.json` only for approved pictures, never to get a single bad shot through.
