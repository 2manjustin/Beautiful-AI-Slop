# What each audio check can and cannot catch

**Use numbers only to throw out broken takes, never to choose a winner.** Voices with near-perfect word scores were rejected as robotic by the user (EXP-02-K-004).

| Check | Tool | Catches | Misses |
|---|---|---|---|
| Words | `studio/voice/check_words.py` | missing or wrong words, broken takes | robotic sound; wrong on Mandarin inside English |
| Same speaker | `like` in `takes.json`, `studio/voice/check_closeness.py` | another speaker | **wrong pitch: a take about 70 Hz too deep still scored .99** |
| Middle pitch | `studio/voice/check_pitch.py` | too deep or too high | acting |
| Length | `check_words.py`, `make_lines.py --approve` | lines that do not fit | everything else |
| Anger | `studio/voice/check_anger.py` | shouted against calm, whole lines only | forced acting: it rated the user's rejected takes **highest** |
| Loudness | `studio/pipeline/build_audio.py` report | too loud, clipping, clicks | balance and taste |

## Rules for checking
- Always run pitch as well as closeness. A far too deep take (111 Hz against 182 Hz) once reached the user. (EXP-01-K-022)
- The allowed range in `cast.json` is a working guess. A take outside it is one to listen to, not automatically wrong.
- Mandarin: no check here can confirm it. Ask a speaker. Never tell the user it is right.
- Level the clips before comparing, or the louder one wins. `studio/voice/listening_file.py` does this. (EXP-01-K-020)
- Tell the user when a listening file has no bleeps yet. (EXP-01-K-034)
- A shared speaking error is easy to miss: read what was heard, not only the percentage.

## Finished film, before the user uploads (EXP-01-W-005)
Loudness and peak; no black or frozen spots; transcribe the full mix to confirm words over music; look closely at every bleep; lips against voice on camera lines; every caption against the script. Then tell the user what was measured and what only ears can judge. Tool: `studio/pipeline/qa_check.py`.

## Traps in the tools
- `librosa.pyin` crashed on the PC. Use `check_pitch.py`.
- `faster-whisper` crashed on longer clips. `openai-whisper`, model `base`, on the processor works.
- A busy hard disk looks like a hang: model loading then takes minutes. Do not restart, and set no short time limit. (EXP-01-K-011)
