# "In this ___" series: sheets for approval

Status, 23 December 2026: **waiting for Justin's approval.** No video has been made yet.

## The idea

Benny gets stuck in a new place in every video, and each place has one insane rule. He breaks it, and that sends him
to the next place. Gerald the goose works at all of them.

| # | Place | Opening line (draft) | Sends Benny to |
|---|---|---|---|
| 1 | Restaurant | In this restaurant, you can't leave until you finish your plate. | Jail, for hiding a meatball |
| 2 | Jail | In this jail, you can leave whenever you want. Nobody ever has. | A free house in the wrong neighborhood |
| 3 | Neighborhood | In this neighborhood, if your grass is over 2 inches, they take your house. | Back to the restaurant |

Why a chain of places: "In this town" is crowded with near-identical videos
([growthcurve.co](https://growthcurve.co/huss-huss-huss-in-this-town-meme) says the copied version wore out in about
three weeks). A new place each time keeps the opening people know, and the chain gives a reason to watch the next one.
This is a judgement, not a proven result.

## Sheets

`sheets/01` is the cast, `02` to `07` one character each, `08` Benny's outfits, `09` to `11` the places, and `12` the
three opening shots with captions.

## Voices (not made yet)

- Benny narrates, fast and stressed, with almost no gaps. The three reference videos run at about 150 to 180 words a
  minute over their full recordings. One guide to this trend suggests about 250.
- Each boss has one clear voice, described on their sheet. Gerald only says "HONK."
- Leo, Mom and Grandpa's locked voices belong to the Corner Booth series and are not reused here.

## How the sheets were made

Built and rendered in Blender by `build/`: `kit.py` (shapes, faces, camera), `cast.py` (characters), `places.py` (sets),
`frames.py` (opening shots), `final.py` (renders) and `sheets_characters.py` / `sheets_places.py` (layouts). The scripts
use `/tmp/work` and the Lilita One font. Every character is made from plain blocks, so it can be rebuilt in Roblox
Studio. That rebuild has not been done or tested yet.
