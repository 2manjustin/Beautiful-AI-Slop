# Episodes 11 to 13: scenes, sound and captions

**New numbers (user's overview of 2026-12-26):** these three are specials now. `ep11` = SP-01 Midnight Rush (target December 28 to 29), `ep12` = SP-02 Snow Day? Open. (first January blizzard), `ep13` = SP-03 Red Envelope Tax (February 3 to 4). Folder and file names stay. The numbers 11, 12 and 13 belong to other episodes. Never show them to viewers for these three.
| Folder | Content |
|---|---|
| `ep11`, `ep12`, `ep13` | `shots.py` every shot, `plan.json` lengths and beats (30 pictures a second), `scr/` screens and signs, `words11.json` spoken words with times (Episode 13: placeholders until its voices are recorded) |
| `cast`, `places`, `fonts` | what the three episodes share |
| `scripts`, `config`, `templates` | sound mix, captions, colour, final file (`mk_epNN.py` holds the user's words) |

**Finish program since 2026-12-27:** the shared finish kit (folder "finish" under studio, not on this branch yet; made on branch `claude/project-thread-02g625`, commit eddb286). `scripts/mk_ep11.py` to `mk_ep13.py` are written for it, so install the kit into the work folder first. The other programs in `scripts/` are the older set. `put_voices.py` puts chosen recordings into the cut (also two lines out of one recording, or a line cut off mid-sentence); `scene_words.py` then gives the word times to the scenes.

## Prepare one shot for filming
With the bpy module (Linux, cloud):
```
FILM_SCENES=ep12 python ../../../../studio/film/export_shot.py e2:FRAMES:START WORK/shots/e2 sub2:.5      # numbers: python ep12/plan.py e2
```
With the Blender program (MacBook):
```
caffeinate -i /Applications/Blender.app/Contents/MacOS/Blender -b --python export_blender.py -- 12 e2 WORK
```
Result: `WORK/shots/e2/` with `scene.json`, `blob.bin`, `key.png`. Pack finished shots with `studio/film/pack.py add WORK e2 ..` (needs numpy and zstandard); the PC films from the bundle, see `studio/film/README.md`.

A partial checkout also needs `characters_and_sets/`, `blender-kit/E4/` and all of `studio/`. Tested on a MacBook with Blender 5.3.1: shot e2 took 112 seconds and matched the cloud export (same parts and points, picture difference 0.08 of 255).
Several shots can run at the same time, one for every 2 to 3 processor cores and 3 GB of memory.
