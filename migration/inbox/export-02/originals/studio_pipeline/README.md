# Studio: one settings file -> finished episode

`config/epXX.json` is the only place to change an episode. Move a beat there and the sound, HUD, captions and silences move with it.

    PY = C:/Users/<user>/.cache/brick-sitcom/venv/Scripts/python.exe -X utf8      (run from studio/scripts)
    PY render_episode.py ep02 --preview      draft, 540x960
    PY render_episode.py ep02 --final        1080x1920 + phone version + subtitles, checked before and after
    PY build_audio.py ep02 --reroll 5_leo    new takes of one line; then  --use 5_leo FILE
    PY qa_check.py ep02                      automatic check only
    PY bank.py                               fill the reference pictures and reaction clips

New episode: copy `config/ep02.json`, put in the new shots, lines and sounds, run `--preview`. Shots without pictures appear as grey cards.
- Times: `s3.slam+0.1`, `4_mom:thing.end`, `s7c.end`, or seconds (see `scripts/lib/manifest.py`).
- Sounds: `templates/sfx.json`. Your own file in `assets/sfx_own/NAME.wav` replaces ours.
- Spoken spelling: `pronunciations.json`. Captions keep the written spelling.
- Look of captions and HUD: `templates/captions.json`. App buttons: `templates/safe_zones.json`.
- Voices: our approved ones, local and free (Qwen3-TTS). No paid service anywhere.
- Pictures come from Blender through `render_work/.../finals` at full quality (48 samples). This pipeline never lowers that.
- `scripts/_import_ep02.py` was used once; do not run it again, it would overwrite `config/ep02.json`.

Special cases
- Missing voices stop the sound build. They are only made with `build_audio.py EP --make-voices` (needs an approved voice in `VoiceStudio/voices/NAME`).
- Bleep: write the word as `f—[BLEEP]—ing` in `text`, the spoken word in `say` (same number of words), and place `bleep_1khz` in `sfx`; the voice is silent under the tone.
- Echo on a line: `"echo": true`.
- Own pictures on top: `"graphics": [{"file": "x.png", "from": "s9b.tick1", "to": "s9b.end", "xy": [0.5, 0.72], "w": 0.6}]` (xy = centre).
- Word times of new takes: within 0.12 s of our hand-checked ones on 3 test lines. Look at the captions of a new take once.
