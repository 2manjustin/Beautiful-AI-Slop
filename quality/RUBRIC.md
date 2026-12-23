# Scoring table

Open the reference and the new picture side by side at full size. Then score each line from 1 to 10.

- **10** = as good as the user's own originals: `original_F1.png`, `original_F2.png`, `original_F3.png`
- **8** = as good as our approved floor: `floor_F1.png`, `floor_F2.png`, `floor_F3.png`. This is the pass mark
- **5** = the idea is there, but anyone sees a fault at normal size

All pictures are in `../blender-kit/quality_benchmark`. `user_benchmark.jpg` shows both rows together: originals on top, ours below. There is no picture of a 5 in that folder; the words in the table come from pictures that were refused. 9 means between the floor and the original. 6 and 7 mean one clear fault.

## First: the must-pass list

One "no" and it is not finished, whatever the scores are.

1. Beside the floor pictures it looks equal or better.
2. Every frame is whole: nothing broken, missing, black or twisted.
3. Movement is smooth, hands really touch what they hold, eyes look at the right thing.
4. YALE can be read. Panels and captions are right and inside the safe area.
5. The words are exactly those of the script. The mouth is shut while a voice-over speaks.
6. The voices sound human. A covered swear word is fully covered.
7. The sound does not drown the voices.

## The scores

| Category (name in the form) | 5 | 8 | 10 |
|---|---|---|---|
| **Likeness** (`likeness`) | You must guess who it is. Hair with holes or lumps, orange skin, a wrong outfit or a head of another shape | At once the same person as in `floor_F1` to `F3`: hair shape, face, clothes. Hair may be a little chunkier than the original, like Grandpa's in `floor_F1` | Hair in soft combed waves, fine wrinkles, gentle skin, as with Grandpa in `original_F1` |
| **Light and set** (`light_set`) | Burnt forehead, or a face too dark to read. Flat empty wall. Grey or cold room | Warm room, faces clear and not burnt, lanterns glow. Wood, cloth and red seats look like their material, as in `floor_F1` | Soft light that wraps round the faces, cloth you could touch, calm bright spots, as in `original_F1` |
| **Pose** (`pose`, stills) | The arm looks like a board. Hands float beside the thing. You cannot tell what the person does | The action is clear at once. Hands hold or touch the thing, as Leo with the pot in `floor_F1` | The whole body tells it: weight, tilt of the head, relaxed fingers, as in `original_F1` |
| **Movement** (`movement`) | An arm flips, a prop goes through something, a jerk, or someone stands frozen for seconds | Smooth on every frame. Contacts hold. Blinks and small movements keep people alive | You forget it is made. Every move has a wind-up and a soft end |
| **Acting** (`acting`) | The face says something else than the words: a smile while begging, eyes past the other person | The feeling reads in a small phone picture. Eyes and mouth fit the moment | You laugh or feel it with the sound off |
| **Camera** (`camera`) | Heads cut off, people stacked on each other, the main thing small or hidden | One clear thing to look at. Heads, hands and important props are inside the picture, as in `floor_F3` | The view itself tells the story. The depth and overlap feel natural, as in `original_F3` |
| **Story** (`story`) | Without sound you do not know what happens, or an important beat of the script is missing | The beat of the script is clear without sound | It is clear and also funny or touching, with a detail you find the second time |
| **Clean** (`clean`) | Holes, torn sleeves, a hand through the cuff, flicker or speckles visible at normal size | Nothing broken is visible at normal size without zooming | Clean at full size with zooming too |
| **Captions** (`captions`, film) | Wrong words, a face covered, gone too fast, behind the app buttons | Exact words, easy to read, faces free, inside the safe area | Also placed and timed so that the joke lands |
| **Sound of the film** (`sound`, film) | Lines hard to understand, effects late or too loud | Every word clear, effects on the beat, music stays behind | The sound makes the jokes better |
| **Voices** (`voices`, sound) | Robotic, forced or pitched up | A person you believe, the approved voice of that figure | Real feeling, with small natural breaks |
| **Words** (`words`, sound) | Words missing or wrong | Exactly the script | Exactly the script, and every punchline is clear the first time |
| **Mix** (`mix`, sound) | Clipping, uneven loudness, hiss | Even, no clicks, about -14 LUFS, quiet moments before the hits | Loud and soft moments play with each other |

What the originals still do better than our floor, seen by comparing them: softer hair waves, finer curls, quieter skin, real cloth, softer light, less stiff hands.

## Rules that keep scores honest

- The builder does not grade. Builders gave themselves 1 to 2.5 points too much.
- A figure that differs from its reference in shape, hair, face or clothes gets at most **7** for likeness, however pretty the picture is. Write `"off_model": true`.
- Judge a shot against its own approved still too. But check that still first: a still can hide a fault.
- Judge pictures on a phone size and at full size. The first shows whether it reads, the second whether it is broken.
- A category that does not apply gets `"n/a"` and a reason. For example, a small test without final light has no score for light.
- Nobody scores sound without listening. "Measured, not heard" is not a score.
- A face may be at most .02 brighter than in the approved still, and so may the burnt share of the skin.
- Not sure between 7 and 8? Give 7 and say what is missing.

## Where these rules come from

`rubric_sources/WOULD_JUSTIN_WANT_IT.md` is approved by the user and wins if anything differs. The older `rubric_sources/QA_first_rubric_SUPERSEDED.md` added points together (likeness 0-3, light 0-2, framing 0-2, polish 0-2, story 0-1). We do not add points any more, because a sum hides one bad part. Only its limit of 7 for an off-model figure is kept. Its note that the user loves dark wood is out of date. The words for 5, 8 and 10 were written for this table from the review logs and from looking at the benchmark pictures; the user has not approved them yet.
