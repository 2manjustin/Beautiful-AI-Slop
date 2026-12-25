# How the cast looks

**The picture decides.** When a written rule and an approved picture disagree, follow the picture and see "Open points" below.
Order of authority: approved Episode 1 stills, then the quality benchmark, then the user's own sheets in `<ID>/refs/`, then the words in `<ID>/dna.json`.

All pictures named here were opened and compared on 2026-12-23. General method for making figures: skill `design-character`.

## Current look, per character
| Who (folder) | Must be right | Picture that decides |
|---|---|---|
| **Leo** (`TEEN`) | Black hair in fused rounded lobes, short fringe, squared sideburns. Royal blue open jacket, gold-white-gold bands at cuffs and hem, white tee, blue jeans, white shoes. | `../look/ep1_approved_stills/clip_1.png`, `clip_9.png`; worried `clip_4a.png`, panic `clip_5.png` |
| **Mom** (`MOM`) | Black side-swept hair, two lash flicks, soft rose lips. Red stitched bib apron over a white blouse, short square sleeves. No glasses, no jewellery. | `../look/reference_bank/mom.png` (calm), `../look/ep1_approved_stills/clip_3b.png` (cross); from the side `../look/quality_benchmark/original_F3.png` |
| **Grandpa** (`GRANDPA`) | White swept-back hair, white moustache and brows, brown herringbone tweed, white shirt, red bow tie. No glasses. | `../look/ep1_approved_stills/clip_8.png`, `../look/reference_bank/grandpa.png` |
| **Grandma** (`GRANDMA`) | Silver-grey curls, round thin wire glasses, **green** cable cardigan over a beige collar, black trousers. Shorter than Mom. | `../look/ep1_approved_stills/clip_6.png`, `../look/quality_benchmark/original_F2.png` |
| **Mei** (`GIRL`) | Child body, adult-size head. Two high pigtails with **yellow** ties, mustard knit sweater, navy shorts, white shoes. | `../look/ep1_approved_stills/clip_6.png`, `../look/quality_benchmark/original_F3.png` |
| **Chef** (`CHEF`) | Tall white toque, bald top with black sides, black handlebar moustache, all white. | `CHEF/refs/hero.png` |
| **Bao-Bot** (`ROBOT`) | White robot on wheels, black screen face, two cyan eyes, red bow tie, silver tray. No mouth, no lights on the chest. | `ROBOT/refs/hero.png` |
| **Devon** (`DEVON`) | Big brown curls, open orange puffer jacket over a grey hoodie. | Pictures only on the PC (`samples/ep07_2026-12-24`), facts in `DEVON/dna.json` |
| **Mr. Wu** (`MR_WU`) | Bald top with brown side tufts, tired droopy eyes, beige closed suit jacket with real sleeves, no tie. | `MR_WU/refs/hero.png` |

Chef, Bao-Bot and Mr. Wu have only been built in the old, replaced look. No figure in the current look is recorded for them.
Heights side by side: `lineup/sheet_A.png` and `lineup/sheet_B.png`.

## Guests
- Episode 1, approved: 42 jersey, sunglasses and purple, hard hat with beard, red beret, flat cap. Picture: `../look/ep1_approved_stills/clip_3a.png`.
- Episode 4, first look approved: baby with one curl and two teeth, Dad (round glasses, brown hair), blonde mother with bun. Picture: `../look/ep4_look/ep4_first_look.jpg`.
- Episode 4, no answer yet: customer with flat-top hair and yellow polo. Picture: `../look/ep4_look/ep4_second_look.jpg`.

## Hard rules
- Never film Grandpa from behind: his hair model is broken at the back (EXP-04-K-024).
- The user asked for likeness above all (EXP-04-K-001). Claude's working rule: a visible off-model detail caps the grade at 7.
- Never use trademarked toy or game names in prompts or posts (V2 brief).

## Open points: sources disagree
| Point | One source | Other source | What the pictures show |
|---|---|---|---|
| Mei's hair ties | red: EXP-02-A-050 | yellow: `GIRL/dna.json`, hair module | **Yellow** in every picture, also the approved still |
| Grandma's cardigan | olive: EXP-02-A-050 | green: `GRANDMA/dna.json` ("always green") | **Green** in every picture, also the approved still |
| Mom's hair at the back | low ponytail: EXP-02-A-050 | low round bun, "never a ponytail": `MOM/dna.json` | A bun in the benchmark. The approved stills show her from the front, where neither is visible. Ask before a side or back view |
| Leo's hair finish | "glossy jet black": `TEEN/dna.json` | matte charcoal: measurements and briefs (EXP-04-C-006) | Near-black with soft, broad highlights. Copy the approved still |
| Leo's age | 17: V2 brief, `TEEN/dna.json` | 18: the user, "leo is 18" | Not visible. Matters for text on screen |
| Interviewer | Mr. Wu: first brief | "Mr. Whitfield" with Grandpa's figure: old clip | Origin found: Mr. Whitfield was written as an elderly regular customer and Yale alumnus, class of '78, **not family** (EXP-06-K-007). Later the same figure became Grandpa. Ask before writing him as either (EXP-04-C-007, EXP-06-C-002) |

Until the user answers, build what the approved stills show.

## Missing pictures (EXP-04-K-062)
Happy or full-body Chef; Bao-Bot with other eye shapes; a sharp back view of Leo (his is motion-blurred). Grandma's close-ups are soft.
Voices belong to `../voices/`. The old prompt packs stay at `migration/inbox/export-03/originals/brick-sitcom-studio/characters/`.
