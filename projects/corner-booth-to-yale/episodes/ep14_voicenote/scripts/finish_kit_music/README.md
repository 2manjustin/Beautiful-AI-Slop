# Finish kit: music of the past films, no chatting

Justin, 2026-12-27: no customers chatting in any video, and the music of the past videos in the background instead.

Install over your finish kit folder (the one with `scripts/` and `assets/`):

    cp -r /mnt/project-files/finish-kit-music/scripts /mnt/project-files/finish-kit-music/assets YOUR_KIT/

Then run your own `mk_epNN.py`, `--preview`, the check and `--final` again. The pictures do not change.

What is different
- No room sound at all (restaurant, school, kitchen, street). `ROOM_SOUND = True` would bring the places back; then booth4 and school play the versions without people.
- `crowd_murmur` is skipped by itself. `cheer` still plays: keep it only where people in the picture cheer.
- The bed under the film is the lofi music of Episodes 2 to 4 instead of the calculated beat.
- Another piece for one stretch, in `mk_epNN.py`: `MUSIC = [{"style": "boss", "from": "d1+0.0", "until": "e2.flinch", "gain": -5}]`. `boss` = arcade chaos music (Episodes 3, 4, 5, 8), `piano` = sad or warm, `violin` = guilt (Episodes 2, 9, 10). `piano` alone is too thin under talking.
- `sx("speedrun", "g1+0.0", -3, "music", until="g3.end")` = the arcade beat of Episode 10 (5.6 s long).
- Take out your own beats (`panic_beat`, `hype_beat` and similar) and use these pieces.
- Level: about 15 dB below a voice that speaks, as measured in Episodes 4 and 5. Music is still zero in the first 2 s and from 0.2 s before the last twist to the end.
- The check no longer asks for background in those silent stretches.

`old_with_chatter/` holds the files as they were. A script that you changed yourself: do not overwrite it, take over the lines.
