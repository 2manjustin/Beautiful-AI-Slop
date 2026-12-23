# Chatterbox

**Status: allowed only for voice conversion. Rejected for speaking whole lines** (by the user's ear). Free, local, MIT licence. Adds an inaudible AI watermark. (EXP-01-K-015, EXP-01-K-017)

- Good for: passing an accent or a performance on to a character; an acting guide for shouting.
- Weak: long or fast lines slur ("study desk" became "study nest"); 3 of 5 lines hit maximum volume.
- Runs on the processor, no graphics card needed.
- Not tried: "act it out" with a clean, designed voice as the target. Experimental.
- Its own Python, separate from the Voice Studio one. Needs `setuptools` below 81. Version not recorded.
- On the user's PC: `C:/Users/<user>/.cache/brick-sitcom/chatterbox`, model in `model/`. Give that folder as `CHATTERBOX_MODEL`.

Tools: `studio/voice/convert_voice.py`, `studio/voice/check_closeness.py`.
