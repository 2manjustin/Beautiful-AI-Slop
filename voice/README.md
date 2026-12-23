# Voices: make new lines for Leo, Mom and Grandpa

Everything runs on your own computer with free models. This folder holds the three locked voices, the tools and the original scripts. The models are too big for it: see [MODELS.md](MODELS.md).

| Folder or file | What it is |
|---|---|
| `voices/` | the locked voices: a clip (`voice.wav`) and its exact words (`voice.json`). They belong together. Do not change them. |
| `tools/` | the tools to use. They find this folder by themselves. |
| `SETTINGS.md` | how each voice was made, exact settings, pronunciations, Mandarin phrases |
| `AUDIO_SOURCES.md` | where every sound here comes from, and what was left out |
| `originals/` | the scripts that made Episodes 1 to 4, for looking things up. They only run on the PC they were made on. |

## The rules the user approved
1. **The voices are locked.** Leo = 04, Mom = strong_4, Grandpa = strong_2. New lines always start from the clips in `voices/`.
2. **Natural speed.** Whole sentences. No speeding up, no stretching, no pitch change, no cutting out pauses. If a line is too long, give the shot more time.
3. **Never robotic, never forced.**
4. **Leo gets mad for real.** Loud, from the chest, at his own pitch, "like he's talking in all caps". Never squeaky or cartoonish.
5. **Not all the time.** Talk normally, scream one key phrase, talk normally again, in about every other line. The level to match is "PURE FUCKING SHAKESPEARE" in Episode 3.
6. **A little real Mandarin** is fine for Mom and Grandpa. Captions stay in English.
7. **Free models only.** No paid services.
8. **The user's ear decides.** Send samples before using a new voice or a new way of speaking.
9. Swear words are spoken normally. The mix puts the bleep on top.
10. In the current series Grandpa is silent. His voice is approved, but ask before writing lines for him.

## Before the first line
1. Do the setup in [MODELS.md](MODELS.md). You need a Windows PC with an NVIDIA card (8 GB is enough) and `ffmpeg`.
2. Use Git Bash. Go into `voice/tools` and set the places. On the PC this was made on (on another computer change only the first line and `VOICE` to your own folders):
```bash
VS="D:/AI slop for claude/VoiceStudio"
export VOICE_MODELS="$VS/models" WHISPER_DIR="$VS/cache/whisper" PYTHONUTF8=1
export TMP="$VS/tmp" TEMP="$VS/tmp"          # keeps temporary files off drive C
VOICE="$VS/venv/Scripts/python.exe"           # Python that makes voices
CHECK="py -3.13"                              # Python that has openai-whisper, for checking
```

## Make a normal line
**1. Look first, without making anything:**
```bash
"$VOICE" make_line.py --voice leo --name 1_leo --text "Ten minutes. Eight words left." --out ../out/ep05 --dry-run
```
**2. Make 8 takes:** the same command without `--dry-run`. Loading takes 1 to 2 minutes or more. Do not stop it early.

**3. Find broken takes:**
```bash
$CHECK check_takes.py ../out/ep05 1_leo
```
**4. Put the good ones in one listening file:**
```bash
$CHECK listening_file.py ../out/ep05/choose_1.mp3 ../out/ep05/1_leo_t1.wav ../out/ep05/1_leo_t4.wav
```
**5. Listen, pick one, and use the raw take** (`1_leo_t4.wav`), not the listening file. In the mix, change only its volume.

For Mom, use `--voice mom`. She is read in Chinese mode by default, also for English words. That is what keeps her accent. Mandarin goes straight into the text: `"Leo! 快点！Front counter, now!"`.

**Writing tips** (seen in single runs, not proven): write numbers as words; full stops give clear stops ("Dishes. Now."); "..." gives hesitation.

## Make a screamed line
**This needs a recording.** The scream the user approved began with the user's own angry recording. That recording is private and not in this folder. Record the line yourself, really angry, and keep the file on your computer. No scream made only from a text description was approved: those sounded "forced" and "up pitched".

```bash
CB="$HOME/.cache/brick-sitcom/chatterbox"; export CHATTERBOX_MODEL="$CB/model"
W="PURE GENIUS! I told them to build my STATUE!"          # exactly the words you recorded

# 1. your recording -> Leo's sound, same acting. Only a guide, not the final voice.
"$CB/venv/Scripts/python.exe" convert_acting.py my_line.wav leo ../out/ep05/guide.wav
# 2. Leo speaks it himself, with that acting. Capitals on the angry words.
"$VOICE" make_line.py --voice leo --name 4_leo_mad --text "$W" --act ../out/ep05/guide_s1.wav --act-text "$W" --out ../out/ep05
# 3. check and listen as above, pick a take, then give it the loud and quiet moments of your recording
$CHECK loud_curve.py my_line.wav ../out/ep05/4_leo_mad_t3.wav ../out/ep05/4_mad_loud.wav "$W"
# 4. put only the key phrase into a normal take (times in seconds)
$CHECK join_scream.py ../out/ep05/4_final.wav talk=../out/ep05/4_leo_t5.wav@0-3.80 scream=../out/ep05/4_mad_loud.wav@3.42-4.78 talk=../out/ep05/4_leo_t5.wav@5.56-end
```
Known weak spot: you can sometimes hear the join. The user called the Episode 3 result "good enough" and wants later episodes better: one natural take that goes from talking into the scream. The first try at that is in `originals/shouting_ep4_UNREVIEWED/`. The user has not heard it.

## Choose a take
1. **Throw out broken ones:** missing or wrong words, a cut start, a clearly wrong pitch.
2. **Then only listen.** Good numbers do not mean it sounds good. The user rejected voices with very good scores.
3. Compare at equal loudness (`listening_file.py`), or the louder one always seems better.
4. For flat, tired or sad lines take the lowest take that falls at the end. The locked Leo clip is cheerful, so these lines need 8 to 12 takes.
5. For screams: is he really mad, still Leo, and is every word clear?
6. Send the user two to four choices with letters and ask one clear question.

What the check cannot tell you:
- **Closeness** can be .99 for a take that is far too deep. That is why pitch is checked too (Leo about 182 Hz, Mom about 222 Hz). The limits are a guess. `LOOK: PITCH` means listen, not throw away. Screams read higher.
- **Numbers and Mandarin** are not checked. Listen to them. No Mandarin speaker has checked any phrase, and the speech checker never wrote 快点 correctly.

`listen_mad.py` scores how angry a whole line sounds. It gave its best scores to takes the user rejected as forced. Use it for energy, never to decide.

## Traps
| Trap | What to do |
|---|---|
| Automatic loudness (`loudnorm`) after mixing makes screams as quiet as the talking | one fixed volume per line, then leave it |
| Mom's takes are much quieter than Leo's | raise her in the mix |
| "Out of memory" | close other graphics work, or add `--batch 1` |
| It looks stuck | usually a busy disk. Check before you restart. |
| "SoX could not be found" and "flash-attn is not installed" | harmless |
| Chatterbox does not start | it needs `setuptools` below version 81 |
| `librosa.pyin` and `faster-whisper` crashed here | the tools use `pitch.py` and `openai-whisper` instead |
| Git Bash breaks Windows paths joined by commas (old `vc.py`) | first `export MSYS2_ARG_CONV_EXCL='*' MSYS_NO_PATHCONV=1` |
| A name is used twice | the tools stop instead of overwriting. Choose a new name. |

## A voice for a new character
`design_voice.py` makes voices from a description. The user picks one by ear. Save that clip unchanged as `voices/<name>/voice.wav`, and its exact words in `voices/<name>/voice.json` as `{"name": "...", "text": "..."}`. For a new English speaker add `--language English` to `make_line.py`. Copy only your own voice, invented voices, or people who said yes.

## What was tested (2026-12-23)
- Tested on existing AI takes: `check_takes.py`, `listening_file.py`, `loud_curve.py`, `join_scream.py`, `pitch.py`. Every Python file here compiles.
- **Not run:** `make_line.py`, `design_voice.py`, `convert_acting.py` and `listen_mad.py` have not made or scored any sound yet, because production was paused. `make_line.py` and `design_voice.py` were only tried with `--dry-run`. They use the same model calls as the originals. Make one short test line first.
