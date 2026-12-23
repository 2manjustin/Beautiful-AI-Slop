# Where every sound comes from

**All 39 sounds in `assets/sfx` are made by our own code. None was downloaded or recorded.**
Checked on 2026-12-23: each sound was made again from the code and compared with its file. All 39 match (largest difference 0.00000012, which is only rounding).
The code uses no sound files as input, only maths and random noise. `assets/sfx_own` held no sounds.

## Names that sound like known brands

| File | What it really is | What to know |
|---|---|---|
| `vine_boom` | Our own deep boom. A low tone falls from about 117 to 46 Hz, with two overtones, a short knock of filtered noise and a dark echo. | Not the meme recording. The name is only a label from the scripts. |
| `xp_shutdown` | Our own "computer goodbye". Seven bell tones (A4, D5, E5, B4, D4, G3, F sharp 4), a falling hum like a disk slowing down, and a click. | Not the Windows sound. The code calls the melody and rhythm our own. |
| `victory_chime` | Our own short fanfare: short, short, short, long, with bells. | A common game style. No game tune was used on purpose. |
| `record_scratch` | Our own lo-fi music, played back and forth fast. | No record was used. |

Not checked: nobody compared these with the famous originals by ear or by computer. In titles and posts, do not call them "Vine Boom" or "Windows XP".

## The full list

"Made in" is the function in `scripts/lib`. `kit` means `sound_kit.py`.

| File | Made in | | File | Made in |
|---|---|---|---|---|
| baby_wail | fx4.baby_wail | | rooster | fx4.rooster |
| baby_wail_muffled | fx4.baby_wail_muffled | | scrub | kit.scrub |
| bleep_1khz | kit.bleep | | siren_far | fx4.siren_far |
| cartoon_pop | kit.pop | | sponge_plop | fx3.plop |
| cheer | fx4.cheer | | sponge_slap | fx3.slap |
| cough | fx4.cough | | table_rattle | fx4.table_rattle |
| count_tick | kit.tick | | tea_slurp_clean | fx3.slurp |
| crowd_murmur | fx4.crowd_murmur | | thunderclap | fx4.thunderclap |
| door_chime | fx4.door_chime | | thwap | kit.thwap |
| dreamy_harp | fx4.dreamy_harp | | timer_ring | fx3.ring |
| footsteps | kit.footsteps | | timer_slam | fx3.thunk |
| glass_shatter | fx4.glass_shatter | | timer_tick | fx3.ticks |
| keys | fx3.keys | | timer_twist | fx3.twist |
| laptop_click | fx3.lid | | ting | fx4.ting |
| laptop_creak | fx4.laptop_creak | | victory_chime | kit.quest |
| plate_down | kit.plate | | vine_boom | kit.boom |
| plates | fx3.plates | | water | kit.water |
| punt | fx4.punt | | whistle_fade | fx4.whistle_fade |
| record_scratch | kit.scratch | | whoosh | fx3.whoosh |
| | | | xp_shutdown | kit.shutdown |

`sound_kit.py` can make more that have no name in `templates/sfx.json` yet: alarm, chime, clock, hum, levelup, pencil, phone, printer, register, room, sizzle, slurp.

## Music

The five styles (`lofi`, `piano`, `violin`, `organ`, `boss`) are also played by our own code, note by note. No recordings are used.

## Left out

- Downloaded sounds: none were found in the studio sound folders, so there is nothing to list.
- Voices, test mixes and finished episode sound: they are not part of this folder.
