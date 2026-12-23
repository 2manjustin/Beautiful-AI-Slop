---
name: voice-lines
description: Make, check, approve or fix spoken character lines for an episode, or create, accent and lock a new character voice, with the free local voice tools. Use when a script needs voices, a line sounds wrong, a take must be redone, a character has no voice yet, or someone asks about shouting, accent, Mandarin or pronunciation. Not for music, effects or the final mix.
---

# Voice lines

## First
1. Read the project's `STATE.json`. If production is paused, make no takes; `--dry-run` and reading are fine.
2. Read `projects/<slug>/voices/README.md`: who has a voice, delivery, spelling, open questions.
3. Read `knowledge/audio/README.md` (rules). For shouting, accents or a new voice also `knowledge/audio/voices.md`.

Commands and settings: `studio/voice/README.md`. Do not write new scripts with line lists; the tools read the episode's `config.json`.

## Lines for an episode
1. The words must be the user's approved script, exactly. `text` = English caption, `say` = what is spoken if different (Mandarin, a swear word under a bleep).
2. `make_lines.py --dry-run`. Look for missing voices, wrong language, odd spelling.
3. A character has no voice? Make one first (below).
4. Make the takes: in the background, with a log, no short time limit.
5. `check_words.py` and `check_pitch.py`. Throw out broken takes only.
6. Choose one or two takes per line by delivery note and pitch movement. Say that they are chosen by measurement.
7. `listening_file.py`, then send it. Name the A/B choices. Warn if swear words are not bleeped yet.
8. **Stop and wait for the user's answer.** Only then `make_lines.py --approve` with their own words.
9. Put the take into the episode with the printed `build_audio.py --use` command. Real lengths now decide the cuts.
10. Update the voices stage in `STATE.json`.

## A new voice
Design about 10 candidates, send them numbered, the user picks, `lock_voice.py`. Never use a voice before the pick. If all fail, ask what is wrong and change the descriptions.

## Never
- Change script words, speed, pitch or pauses. If a line is too long, move cuts or ask.
- Change or overwrite a locked voice.
- Put the user's own recordings in the repository or send them anywhere.
- Offer a rejected engine (`knowledge/audio/rejected.md`) or a paid service.
- Say a voice sounds good. You cannot hear it.
- Say Mandarin is correct. Suggest asking a speaker.
- Treat silence as approval.
