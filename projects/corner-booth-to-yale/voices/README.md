# Voices of this series

Who speaks, and with what. General lessons: `knowledge/audio/README.md`. Tools: `studio/voice/README.md`. **Production is paused; make no new takes until the user says "continue".**

## ElevenLabs voices since 2026-12-27: use these for every film that is not finished
Model `eleven_v4`, moods as tags in square brackets, no speed or pitch change afterwards.

| Character | ElevenLabs voice | Voice id | Chosen by |
|---|---|---|---|
| Leo | Leo (Corner Booth), made for this series | `cMNjgVZVFmU0nlxo1GwW` | user: "Leo 7 is the best audio for me" |
| Mom | Mom (Corner Booth), made for this series | `MDmMt3AbCPRibzXsaKY4` | user, tapped "Mom 2" |
| Devon | Sheldon | `ujcXHLWtGPYXnqBoMBgg` | user, tapped "Devon B: Sheldon" |
| Teacher | Eugene | `QI6dMUTCXXVqw27WrlQs` | Claude |
| Strict hallway teacher | Strict Teacher (Corner Booth), made for this series | `Dt4b3VdAKNjeTOq26jrX` | Claude |
| Landlord | Connery | `BIDecpCwOWfm9O9hqJ2Q` | Claude |
| Crush | Jessica | `cgSgspJ2msm6clMCkdW9` | Claude |
| Grandpa | Yung-Lung Chen | `PyMZFI2sitc2HbXqPlKW` | Claude |
| Mei | Candy | `Nggzl2QAXh3OijoXD116` | Claude |
| Customer | Callum | `N2lVS1w4EtoT3dr4eOWO` | Claude |
| Auntie | Nanshan | `Matg04jUTsP0BubgVXev` | Claude |
| Ms. Parker, English teacher | Dot | `VWH2c3eNaWZMOIq4VMUS` | Claude |
| Hyped young customer | Liam (Viral Short-Form Storyteller) | `VCgLBmBjldJmfphyB8sZ` | Claude |

- Takes, word times and listening videos are in the project files, not here. Notes: `voices-elevenlabs/casting_and_notes.md` there.
- Spoken spellings that worked: A-Pee Kalk, Why-Fye, two A-M, General So's, huz, low mane.
- A line faster than 3.0 words a second is slowed down with "…" between phrases and a calmer tag, then recorded again. "Slow" or "sighing" tags can make short lines drag; ask for "quick" there.
- The free Qwen voices Leo B, Mom A and Devon A, picked earlier the same day, are a reserve: `voices-free/new_samples/qwen/` in the project files.
- The tools in `studio/voice` and `cast.json` still name the old voices.

## Old voices: only for films already finished with them
| Character | The user picked | Folder | Language setting | Middle pitch |
|---|---|---|---|---|
| Leo | `leo_new_voice_04` ("Leos best voice is this please") | `leo/` | English | 182 Hz |
| Mom | `mom_strong_4` ("both soudn good") | `mom/` | Chinese, also for English words | 222 Hz |
| Grandpa | `grandpa_strong_2` ("both soudn good") | `grandpa/` | Chinese, untested | 94 Hz |

- Grandpa is **silent** in this series. His voice is a reserve; write no lines for him unless the user asks. (EXP-01-C-006)
- Cloning needs `voice.wav` **and** the exact words in `voice.json`. The files are byte-exact copies of the originals.
- Older notes that say Leo = 01, or Mom = "cloned_3, light accent", are replaced.
- Checksums: `SHA256SUMS`. Test: `python studio/voice/tests/run_tests.py`.

## No voice yet
| Character | Needed for |
|---|---|
| Customer 1 | Episode 4, "Excuse me, shut that kid up!" |
| Customer 2 | Episode 4, "One-star Yelp review!" |
| Cellmate, Cop | Episode 5, still a draft |
| Grandma, Mei | nothing at the moment |

The baby is a made sound effect, not a voice.

## Approved takes
| Episode | In `takes/` | Only on the user's PC |
|---|---|---|
| 1 | Mom's line | Leo's nine lines |
| 2 | all six lines. Two were chosen by the user one by one, four were used with no objection | |
| 3 | none | all seven lines |
| 4 | none | Leo's takes exist but **nobody approved or reviewed them**. Mom's and the customers' lines were never made. The user stopped the voice helpers |

File, checksum or take code, spoken words and approval words: `takes/ep01/approved.json`, `takes/ep02/approved.json`, `takes/ep03/approved.json`. Line lists for the replaced Episodes 2 to 4 in the archive scripts must not be run.

## Files
| File | What |
|---|---|
| `cast.json` | who has a voice, language, pitch; read by the tools |
| `pronunciations.json` | spoken spelling. Read by the voice tools and the episode builder |
| `DELIVERY.md` | how each character speaks, shouting, Mandarin |
| `recipes/` | how each voice was made |

## Can the voices be made again?
Not from this repository alone, and it is not needed: the locked clips are what counts.
- **Leo:** `recipes/leo.json`, description number 4, seed 3. Complete.
- **Mom:** her recipe starts from the version **without** accent, `VoiceStudio/voices/unused/mom_no_accent`, which exists only on the PC. `mom/` holds the accented voice, so running the recipe from it gives a different result.
- **Grandpa:** starts from `grandpa_clone_0.wav`, only on the PC.

## Open questions for the user
1. Are the old sample clips that Mom and Grandpa were first cloned from AI-made, or somebody's real voice? It was asked and not answered. It matters for the right to use them. (EXP-01-K-036)
2. Has a Mandarin speaker checked 快点 and 哎呀? The speech checker never wrote 快点 correctly. Episode 1 is already uploaded with it.
3. May the user's own acting recordings ever be stored in the repository? Until they say yes: no.
4. Is the voice app from the first request still wanted? It was never built.
5. Would the user like a second Leo clip for angry or flat moods?
