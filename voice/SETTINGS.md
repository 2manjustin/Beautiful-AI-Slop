# Exact settings

## How the locked voices were made
| Voice | How |
|---|---|
| **Leo 04** | VoiceDesign, seed 3, English. Description: "Male, 17, bright and earnest, smiling while he talks, storyteller energy, small laughs under the words." The locked clip is the untouched take. |
| **Mom strong_4** | 1. Voice copied from a clip of Mom in an AI video. 2. That voice said 你什么时候洗碗？我一天工作十二个小时，就问你一件小事。 (seed 0). 3. That Chinese clip read her English text in Chinese mode (Base, seed 5). |
| **Grandpa strong_2** | 1. VoiceDesign acted the line, seed 21, with the description below. 2. Chatterbox turned it into Grandpa's voice, which was copied from an AI video. |

Grandpa's description: "Male, late 70s, Chinese immigrant grandfather speaking English as a second language with a strong, thick Mandarin Chinese accent: Mandarin vowels and rhythm, clipped syllables, softened final consonants, tonal pitch. Low, warm, slow and deadpan. Every word understandable. Real person, not a caricature."

Scripts: `originals/voicestudio/` `common.py` + `design.py` (Leo), `accent.py` then `accent2.py` (Mom, Grandpa), `vc.py` (Grandpa's last step). You do not need these to make new lines.

## Normal lines
| Setting | Value |
|---|---|
| Model | Qwen3-TTS 1.7B Base, `bfloat16`, on the graphics card |
| Start | the locked clip **and** its exact words (`x_vector_only_mode=False`) |
| Language | Leo `English`; Mom and Grandpa `Chinese`, also for English words |
| Takes | 8, four at a time; 8 to 12 for flat or sad lines |
| Seeds | Episode 2: 300 and 301, one per group of four. The new tool starts at 100. |
| Longest take | 300 steps, about 24 seconds |
| Everything else | the model's own settings (temperature 0.9, top_k 50, top_p 1.0, repetition 1.05) |

The same seed gives the same take only with the same group size, text and versions.

## The approved scream (Episode 3, line 4, "PURE FUCKING SHAKESPEARE")
1. The user's angry recording, turned into Leo with Chatterbox (`originals/shouting_ep3/vc.py`, target: the locked Leo clip, seed 5).
2. Base model, that clip as acting guide, **voice print 100 % the locked Leo**, seed 5, third take of four (`ownvc.py`). Text: `TWELVE MINUTES! SIX HUNDRED FIFTY WORDS! ZERO BACKSPACE! PURE FUCKING SHAKESPEARE! I LITERALLY told NEW HAVEN to BUILD MY STATUE!`
3. The recording's loudness curve on top: strength .8, plus 2 dB of clearness at 3200 Hz (`loud.py`).
4. Only the phrase was cut into the normal take. Talking -23 dB, scream -16.5 dB, joins of 12 ms (`cut_samples.py`).
5. One fixed volume per line in the mix (`shouting_ep3_mix/lock.py`).

Export 02 names `own2.py` for step 2. File times, the log and the text of the take point to `ownvc.py`; the log does not name the script, so this is a conclusion. For line 1 it was `ownvc2.py`, seed 6 (its run line is recorded).

**Rejected:** `originals/REJECTED_high_pitched_shouting/`. "It feels so forced, and why is his voice up pitched." Its `angry_refs.py` was a later try with lower voices; it was stopped before it finished.

## Pronunciations
`pronunciations.json` changes the spelling before a voice is made. Captions keep the normal spelling. `make_line.py` does this by itself. Add new words there.

| Written | Spoken as |
|---|---|
| General Tso's | General So's |
| Crab Rangoon | Crab Ran-goon |
| bao | bow |
| AP Calc / AP Physics | A P Calc / A P Physics |
| HUD | hud |

## Mandarin phrases
No Mandarin speaker has checked these.

| Voice says | English caption | Used |
|---|---|---|
| 快点！ | Hurry up! | Episode 1 |
| 哎呀！ | none, caption the English line | Episode 2 |
| 你什么时候洗碗？ | When are you doing the dishes? | first Episode 2, replaced |
| 快去洗碗！ | Hurry up! | first Episode 3, replaced |
| 好好好。 / 好， | Okay, okay / good | offered, not used |

## Mix targets
About -14 LUFS for the whole video, highest peak -1 dB, about 0.2 s of silence before a punchline, swear word fully covered by a 1 kHz tone.
