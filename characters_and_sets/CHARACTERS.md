# The characters

**The likeness rule: likeness comes first.** Each person must look as close as possible to the approved reference pictures.
Hair, hands and faces are judged first. When something new looks nice but less like the person, it is wrong.
The reference pictures are `blender-kit/E4/shots/kit/skill/assets/sheet_A.png` (Leo, Mom, Grandma, Grandpa) and `sheet_B.png` (Mei, the robot, two others).
Compare side by side, crop by crop, not from memory.

## The family

Build with `L.make("leo")`. Heights and arm lengths were measured on the finished figures. Colours are from the code.

| Story name | Code name | Call | Height | Arm | Skin tint |
|---|---|---|---|---|---|
| Leo | TEEN | `leo` | 4.89 | 1.44 | base |
| Mom | MOM | `mom` | 4.80 | 1.44 | lighter |
| Grandpa | GRANDPA | `grandpa` | 4.89 | 1.44 | base, a little cooler |
| Grandma (Nai Nai) | GRANDMA | `nainai` | 4.47 | 1.24 | base, a little pinker |
| Mei | GIRL | `mei` | 3.43 | .92 | lighter |

### Leo (TEEN)
- **Must stay:** short spiky black hair, royal blue jacket with gold trim.
- Clothes: jacket `#3265C8`, two chest pockets, white zip edge, open over a white T-shirt. Gold bands `#B07C2E` with a white stripe `#ECE6DA` at cuffs and hem. Trousers `#2F5F92`, shoes `#E8E6E2`.
- Hair `#2A2E34`, close at the sides, rising on top. Face: straight dark brows, a crooked smile.

### Mom (MOM)
- **Must stay:** black hair tied low at the back, red apron over a white shirt.
- Clothes: apron `#9E2430`, white short sleeves `#DDD8CE`, dark trousers `#1C1D29`, bare ankles, black shoes `#161616`.
- Hair `#23272C`. Face: arched brows, two lashes on each eye, soft red lips.

### Grandpa (GRANDPA)
- **Must stay:** swept-back white hair, white moustache, brown tweed jacket, red bow tie. **He never speaks.**
- Clothes: tweed picture `tweed.png`, white shirt with buttons, bow `#8E1C22`, belt, trousers `#5A3524`, shoes `#1C1412`.
- Hair `#DCEBEC`. Brows and moustache are modelled (`#CBD6DC`), not printed: `show_face` tilts the brows.
- **Do not film him from behind.** The approved rules say his hair shape is broken there. (Not checked again here.)

### Grandma, Nai Nai (GRANDMA)
- **Must stay:** curly grey hair, round glasses, green cardigan.
- Clothes: knitted cardigan with a V-neck and three buttons, cream collar, trousers `#1D1A19`, shoes `#2A1F1B`.
- Hair `#BEC6CC`, thin wire glasses `#A39D97`. Small body with soft shoulders and short arms.

### Mei (GIRL)
- **Must stay:** two high pigtails with ties, mustard yellow sweater. The smallest of the family.
- Clothes: knitted sweater, shorts `#27406E`, bare lower legs, shoes `#EDEBE6`.
- Hair `#23272C`. Face: big eyes set wide, lashes, pink cheeks.
- Her arms are short. Give her near things, or the hand will not arrive.

### Where words and code disagree
The approved text and the code differ in three small points. The code is what the finished episodes use. The owner should decide before anybody "corrects" it.

| Point | Approved text | Code |
|---|---|---|
| Mei's hair ties | red | amber / gold (`_tie` in `hair_black/hair.py`) |
| Mom's hair at the back | low ponytail | a bun (`BUN` in `hair_black/hair.py`) |
| Grandma's cardigan | olive | a clear green (`knit_green.png`, `torso_GRANDMA.png`) |

### Sign on the wall
The pennant always reads **YALE**, with the crest. It is the default of the restaurant.

## Faces

All five have the same 15 printed faces, each with closed and talking mouth (30 pictures, `face_<CODE>_<name>[_talk].png`):

smile, grin, open, frown, flat, smirk, worried, sad, shock, angry, half, blink, lips, grin_closed, squint

Moods, for everybody, through `f.show("name")`:

focused, frantic, manic, manic_closed, exhausted, proud, deadpan, shouting, huge_grin, sipping, sipping_closed,
serene, disbelief, satisfied, uhoh, for_yale (the last five come with `cast_ep4.py`)

Episode 4 people also have: scroll, stunned, and the baby's baby_scream, baby_scream_far, baby_calm.
Leo's extra faces (`C4.LEO`): twitch, twitch_hard, snap. Use `C4.show(leo, "twitch")` for those.

Mouth shapes: rest MBP FV ST EE EH AH OH OO L.

People with a moustache: "shock" looks like a laugh. The code itself uses "worried" for them instead.

## Other people

Build with `L.make("name")`. All were built without an error.

| Group | Names |
|---|---|
| Restaurant | chef, cook, robot |
| Customers, approved and locked in `cast_lock.json` | see that file, for example customer1 to customer5 |
| Episode 4 | dad4, mum4, angry1 (small, whiny), angry2 (health inspector), angry3 (loud, review), clapper (slow clap); `C4.baby()` for the toy baby |
| Proposals for other stories | nia_a, nia_b, cal_a, cal_b, mina, hoops_leo, mara, professor, doctor, coach, nina, sam, riya, banker, zara, mechanic, gardener, student |

- customer3 is tiny: she reaches only about .9 from the shoulder.
- The robot rolls and cannot sit or walk.
- The baby is one hard plastic toy. Only whole limbs turn, nothing bends, and it never looks hurt.
- `hoops_leo` is not Leo. It is another idea with the same name.
- The tired man in the tan suit on `sheet_B.png` has no ready figure in this list.
