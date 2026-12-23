# Movement and staging

Tested in production unless marked. Sound first: movement follows the finished voice and its word times.

## Timing
- 24 frames a second. The user found 12 choppy; 24 is Claude's answer and has been accepted in use (EXP-02-K-033, EXP-04-K-007).
- Measured on one 5 s original clip (EXP-04-K-029): blink = 5 frames; a hand goes from table to raised in 4 to 5 frames, then holds; mouth shapes change every 2 to 4 frames, about 1 frame before the sound.
- Lips close on b, p and m. The mouth stays closed for voice-over.
- Expressions are written in the shot's timing file. What is not there stays neutral (EXP-04-K-031, old engine).
- Nobody freezes: small breathing and eye movement in every hold.

## Faults that came back again and again
| Fault | Remedy | Source |
|---|---|---|
| Arm flips over within 2 or 3 frames | Spread the turn over 8 to 10 frames | EXP-02-K-036 |
| Hand cuts through its own cuff | Small previews hide it. Render bent-arm frames at full size first | EXP-02-K-035 |
| Steam or smoke passes through cup, hand or jaw | Check those frames singly | review log |
| Held object floats or slides | Use grip points and measure the gap | `studio/render/kits/act_kit.py` |
| Moustache hides a smile | Show the mood with brows, eyes and head | EXP-04-K-030 |
| Good still, bad clip | Look at 6 or more frames per clip and at the movement | EXP-04-K-027 |

Proposed, not proven: one shared resting-hand pose for all shots, to end the cuff fault (CHAT-VIDEO-12).

## Staging (EXP-04-K-026, from the first engine; the ideas are general)
- Close and medium shots. Nobody between lens and hero. No arm or prop reaching at the lens: it becomes a big blur.
- Seated figures 2.5 to 2.7 units apart, cheering rows 3.4.
- Limit automatic head turning. It hides faces; turn the body.
- In a crowd, aim at the hero and pull the others in.
- Text in close-up needs more focus depth (about f/2) and a dim screen (about 0.16).
- Hide lanterns or furniture that cross something important.
- For someone walking in, judge the end of the shot, not the first frame.

## Arms (EXP-04-K-028, old engine)
Cheer = arms forward and up in a V, attached at the shoulder (pitch about -165, splay about 22). Never sideways past 90 degrees. Carrying plates: about -48.

## Sensitive content
Keep harm toy-like: hard plastic, no injury or pain. Under 3 flashes a second. Substance jokes: no object in hand or mouth, only a stylised puff and the reaction (EXP-02-K-039).

Older motion modules for study: `migration/inbox/export-04/originals/look-designs/M/`. Experimental, one 5 s scene, never judged by the user.
