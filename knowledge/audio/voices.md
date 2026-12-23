# Voices: what works

Status words: *approved* = the user said yes to the result. *Tested* = seen to work. *Proposed* = an idea.

## Design, then clone (approved results; EXP-01-W-001, EXP-01-K-012)
Design about 10 voices from written descriptions, let the user pick, then clone every line from the winner's clean clip and its exact words.
- Better than cloning a poor sample. A 3-second clip with music under it gave slurred speech. That the music was the cause is suspected, not proven.
- Description pattern: gender, age, background, vocal quality, energy, comic delivery, one behaviour detail.
- All candidates say the same words, one or two real script lines. Send them numbered.
- All rejected? Ask what is wrong (flat, fast, age) and change the descriptions.
- User changes their mind? Move the old voice to `voices/unused/`, never delete it.
- A locked voice is a clip **and** its exact transcript. Change neither.

## What the clone engine can and cannot do (tested; EXP-01-K-013)
- It takes text, language and the reference. **No acting directions.** Delivery notes guide only the choice of take.
- Takes copy the mood of the reference clip. A bright, smiling clip makes flat, tired or shouted lines the weak spot.
- For flat or sad lines: 8 to 12 takes, then prefer the lowest, most falling ones (`check_pitch.py`).
- Proposed: a second approved clip of the same character in the needed mood.
- Usual number: 8 takes per line. More with `--takes 16`.

## Accents (approved results; EXP-01-W-002, EXP-01-K-014)
- The `language` setting decides accent strength. English text read with `language="Chinese"` keeps and strengthens a Mandarin accent, and lets both languages mix in one line. Tested on one character.
- Route S: the voice first speaks a sentence of its own language; that clip becomes the reference for the English line.
- Route T: design a strongly accented performance, then convert it to the character with Chatterbox.
- "Light accent" was too weak for the user. Proposed: offer light and strong together.
- Useful words in the description: "Every word understandable. Real person, not a caricature."

## Shouting that sounds real (approved for one episode as "good enough", must improve; EXP-02-W-004, EXP-02-K-053)
**Rejected first:** descriptions such as "light bright tenor, comedic storyteller, pitch jumping up high". The user: forced, and why is the voice pitched up. So: really angry, chest voice, at the character's own pitch.

What was approved:
1. The user records the line angry. It never leaves their computer.
2. Chatterbox turns it into the character's voice. This is only an acting guide.
3. The locked voice speaks the line after that guide (`studio/voice/act_line.py`): text in CAPITALS, share of the recording's voice print 0.
4. The recording's loudness curve is put on the take. Volume only.
5. One shouted key phrase is joined into the calm take, about every second line, not all the time.
6. One fixed gain per line (see `knowledge/audio/mix.md`).
7. The user listens.

- Limit: the joins between calm and shouted parts can be heard. Next time try one natural take of the whole line first.
- **Gap:** the scripts for steps 4 and 5 are not complete in the archive. `migration/inbox/export-02/originals/voice_tools/mad_voice_ep3/cut_samples.py` shows the cutting: cut at the quietest 12 ms near the word, join over 12 ms, calm part at −23 dB and shout at −16.5 dB.
- Several variants with shares above 0, or with converted clips as reference, exist in that folder. The approved take used share 0, seed 5.

## Text tricks (seen in single runs only; EXP-01-P-007)
- Full stops between short phrases give clear stops. Ellipses give hesitation.
- Write numbers as words.
- Contractions can be swapped ("I am" becomes "I'm"). Check the words.
- Hard words get a spoken spelling in `projects/<slug>/voices/pronunciations.json`. Captions keep the written one.

## Length (tested; EXP-01-K-019)
Speech runs longer than script estimates: 5 of 9 lines missed their slot by 0.2 to 0.7 s; one speech took about 10 s instead of 7.3 s. Measure the takes, then plan the cuts.

## Handing lines to picture and mix (tested; EXP-01-W-006)
Pass on: line id, file, spoken text, English caption, speech seconds, on or off camera, bleep words, approval **with the user's own words**, takes to avoid and why. `config.json` and `approved.json` hold most of it.

Sometimes a joke is stronger as on-screen text with no voice (user, for one gag; EXP-01-K-005).

## Whose voice may be cloned (advice given to the user; EXP-01-K-036)
Only the user's own voice, invented characters, or people who gave permission. If the origin of a sample is unknown, say so and ask.

## Not built
**The voice app** the user first asked for (a local page: act it out, type it, make a voice, my voices) was never built and its design never approved. The user has not raised it again. Proposed only: ask before building. (EXP-01-D-001)
