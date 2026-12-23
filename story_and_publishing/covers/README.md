# Covers

A cover has to work when it is as small as a stamp in the profile.

## Rules
Your choices so far: cover A for Episode 3 ("WHAT DID I WRITE?!"). The Episode 2 cover you were sent says "MOM vs. TIMER".
The rest are working rules from Claude:
- 1080x1920. One big face or two, one object, one feeling.
- Two to four words, on one or two lines. White first, yellow second, thick dark edge, tilted a little.
- Ask the question. Never show the answer. The first Episode 3 cover said "I AM THE CRAB RANGOON" and spoiled the joke, so it was replaced.
- Keep faces and words between about 240 and 1680 pixels from the top. The profile grid cuts off the rest.
- The pennant reads YALE.
- Use a picture in the current look, not an old test.
- Make two or three, look at them side by side and very small, then choose.

In the video itself, the apps cover roughly the top 7.5%, the bottom 20%, and a strip of 12% on the right between 52% and 80% of the height.
These are careful estimates, and the apps change them.

## Put words on a picture (works on its own)
Needs Python with Pillow, and the Windows font Impact.

    python code/text.py picture.png cover.png "WHAT DID|I WRITE?!"

- `|` starts the second line. With one line, the words are yellow.
- A number after the words moves them: it is the lower edge of the text, normally 1625.
- It makes the picture a bit brighter and stronger. Start from a plain picture, not from one that already went through it.
- `examples/episode3_cover_A_what_did_i_write_no_words.png` **has** already been through it. It is there to look at.

Tested on 23 December 2026: with the plain Episode 2 picture it made exactly the Episode 2 cover you were sent, pixel for pixel.

## Other code (to read, not to run as it is)
| File | What it is |
|---|---|
| `code/cover_scene2.py` | Sets up the Episode 2 cover in Blender: Leo, Mom, big timer. It needs the full working folder on drive D |
| `code/cover_first_style.py` | The first set of covers for Episodes 1 to 4. **Old.** Its pictures are not here and it saves to an old folder on drive C. Use `text.py` |

An easier way: render one good frame of the episode without captions and put the words on it.

## Examples
`episode2_cover.png`, `episode3_cover.png`, and `episode3_covers_A_B_C.jpg` with the three choices side by side.
