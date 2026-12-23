# Script template

Copy this file, name it `EP06_My_Title.md`, and replace everything in <angle brackets>.
Write spoken lines as `LEO: "words"` so the word counter finds them.

## 1. Plan it in six answers

| Question | Answer |
|---|---|
| Who wants what, and what is in the way? | <one sentence> |
| What is on the first frame? (one object, sign or threat, clear without sound) | <...> |
| What question does the viewer have after 3 seconds? | <...> |
| What must stay hidden until the last third? (also not in the cover, title or game panels) | <...> |
| Which object comes back, and what does it do at the end? | <object: first seen at ... , returns at ...> |
| What does Leo decide or do? | <an action, not a complaint> |

## 2. The script

The times come from your V2 brief for a 45-second episode. For a shorter one, shrink the two blocks, not the opening.

| Time | Job of this part | Picture | Words and sounds | Game panel |
|---|---|---|---|---|
| 0:00-0:04 | **Hook.** The first frame already shows the problem. The question opens. The object appears. | <...> | <NAME: "words"> | <...> |
| 0:04-0:10 | **Lock-in.** The rule or the danger is clear. A new camera angle every 1.5 to 2.5 s. | <...> | <NAME: "words"> | <...> |
| 0:10-0:20 | **Block 1.** First time it gets worse. A new cost, deadline or change between people. | <...> | <NAME: "words"> | <...> |
| 0:20-0:23 | **Rehook.** A second question, or the situation flips. | <...> | <NAME: "words"> | <...> |
| 0:23-0:37 | **Block 2.** Leo acts. Someone reacts. The first question is answered, not before about 0:30. | <...> | <NAME: "words"> | <...> |
| 0:37-0:45 | **Payoff.** The same object returns and turns the ending. A small open question for next time is fine. | <...> | <NAME: "words"> | <...> |

## 3. How many words fit

Measured from the caption files of the finished episodes:

| Episode | Length | Spoken words | Time with talking | Words per second while talking |
|---|---|---|---|---|
| 1 Booth Four | 70.1 s | 171 | 60.1 s | 2.85 |
| 2 The Ten-Minute Timer | 43.0 s | 46 | 16.3 s | 2.82 |
| 3 The Crab Rangoon Manifesto | 41.0 s | 112 | 38.4 s | 2.91 |

So one second holds a little under 3 words. "Time with talking" is how long captions are on screen, so it includes tiny pauses.

| Length | Told with pictures, like Episode 2 | Told by a voice, like Episode 3 | Upper limit |
|---|---|---|---|
| 35 s | about 40 words | about 85 | 95 |
| 40 s | about 45 words | about 100 | 110 |
| 45 s | about 50 words | about 110 | 122 |

These three columns are a **suggestion** worked out from the numbers above. The limit leaves only about 2 seconds without words.
Jokes, sounds and Grandpa need room, so stay under it.

Check one line at a time too. A 15-word line needs about 5 seconds; it does not fit into a 2-second picture.
Episode 4 had that problem with its first line and was planned at 45 s instead of 43 s because of it.

    python tools/word_budget.py EP06_My_Title.md --length 42

## 4. Before you call it final

- [ ] The word count fits, line by line.
- [ ] Cover the first line: is the first picture still clear?
- [ ] Nothing gives the answer away early.
- [ ] The object is on screen in the first 4 seconds and again at the end.
- [ ] Every part adds something new. Cut the ones that repeat.
- [ ] Every new person, place and object is listed, because each one has to be built.
- [ ] Every sign, clock or screen that matters is short enough to read on a phone.
- [ ] You read it out loud once.
