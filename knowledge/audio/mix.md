# Sound mix

Built by `studio/pipeline/build_audio.py` from the episode's `config.json`. How to use it: `studio/pipeline/`. Here: the reasons.

## Targets (tested in released films; EXP-02-K-055)
| What | Value |
|---|---|
| Whole film | about −14 LUFS |
| Peak | −1 dB or lower |
| Voice | always understandable; the voice is the reference, everything else moves around it |
| While somebody talks | music at least 18 dB, effects 14 dB and room sounds 24 dB below the voice (settings in `studio/pipeline/lib/sound_kit.py`) |
| Accents | one sound accent at a time |
| Before a punchline or interruption | music fully off for about 0.2 s; 0.7 s was planned once for dead silence |
| Bleep | 1 kHz, covers the **whole** swear word, voice silent under it |

## Voice levels
- Bring each line to the same speech level with **one fixed gain**. Raw clips differ a lot: one approved voice peaks near −12 dB, another near −5 dB. (EXP-01-K-020)
- **Loudness trap:** never run dynamic levelling (`loudnorm` and the like) after shouts are placed. It flattened them. Use one gain per line, `file_gain` in the settings. (EXP-02-K-054)
- A shout must stay louder than the talking beside it.

## Phone speakers (EXP-05-K-010)
Thuds and heartbeats need energy between 180 and 1600 Hz. Avoid harsh dings at 2 to 5 kHz and delayed left/right copies, which cancel out in mono.
Trimming silence at -42 dB cut soft word endings; -60 dBFS with 0.05 s before and 0.12 s after kept them (EXP-05-K-011).

## Silence and restraint
- Music low under dialogue. Cut it hard, do not fade, just before the joke.
- Jokes get silence around them. Few sounds at once. The user: "not too much", no hiss.
- An effect lands exactly on the contact frame.
- What is said must match what is on screen.

## Bleep
- Voice the swear word normally. `say` holds the real word, `text` the caption with `[BLEEP]`. (EXP-01-K-034)
- Same number of words in `say` and `text`, or the word times are wrong.
- A person must hear that nothing of the word is left.

## Music and effects
- **Style A is the one to use** for every mood (lofi, boss, piano, violin, organ). B was rejected as white noise. One reader of the archive notes that A was chosen mainly because B was noise, so a better idea may still be offered as a sample. (EXP-02-K-056)
- Hip-hop, arcade and funk backgrounds: rejected.
- All sounds are made by our own code, so no licence is needed. Of 39 effects the user approved 16 plus the organ by ear ("the sample sounds sound great!"); the others were only used in films.
- **The finished effect files (39) are not in this repository.** They are on branch kit/blender-video-kit, folder sound_and_captions/assets/sfx, until that kit is finished. They can be made again with `python studio/pipeline/build_audio.py --sfx-bank`; whether the result equals the PC files was not compared.
- Level reference the user approved: `samples/ep1_music_and_effects_lighter.mp3` in the PC's project folder.
