# Game panels and captions on the picture

The builder draws them from `hud_states` in the episode's `config.json`. Here: how to place them well.

- Captions first, then panels around them. In a close-up, captions go above the head or to one side (EXP-05-K-008).
- Panel text about 56 to 64 px high at 1080 wide; smaller looked weak (EXP-05-K-008).
- Choose the place per shot. Never over a face or the pennant, and no jumping between places. Look at real frames: a guess put one panel over the face (EXP-07-D-007).
- A warning at a cliffhanger stays until the end.
- Compose for vertical from the start. Cropping a wide shot loses signs and hands.
- Draw panels after rendering, never into a reference picture: they stay sharp and can change without a new render (EXP-06-K-003, EXP-06-K-016).
- Card style that worked in an old test: nearly opaque dark blue, short flicker at the start, soft glow, number counting up in 0.8 s (EXP-07-K-001, never judged by the user).
