# Episodes 21 to 27 and Big Game, Small Ring (sp04)
Shots built on 2026-12-27 from the user's Google Sheet. 22, 23 and 27 are timed to the recorded voices (`scripts/fit11.py` turns the ElevenLabs takes into lines and words). The lengths of 21, 25 and the special are still drafts.

| Folder | Film | Shots | Still open |
|---|---|---|---|
| ep21 | Locked In, Party Of Forty | 28 | shorter first line (user) |
| ep22 | The Wrong Sink | 24 | film finished, user watches it |
| ep23 | Where's The Other Two? | 29 | film finished, user watches it |
| ep24 | (sheet title, 35 s cut) | 27 | all shots built, on the way to the MacBook |
| ep25 | No Phones Allowed (35 s cut) | 29 | all shots built, on the way to the MacBook |
| ep27 | Mysterious Era | 26 | film finished, user watches it |
| epsp04 | Big Game, Small Ring | 24 of 27 | second line and the pictures b1 to b3 (user) |
| 26 | not started | | on hold (user) |

## When the voices arrive
1. Install the finish kit in a work folder (`studio/finish/README.md`), copy `scripts/*.py` there, make the sounds with `python3 scripts/sounds21.py`.
2. Put the takes in, then `python3 scripts/mk_epNN.py` and `python3 ../ep14-16/scripts/mkplan.py NN ep21-27/epNN`: this writes the real lengths into `plan.json`. `plan.json` in this folder still holds draft lengths.
3. Put the measured words into `epNN/wordsNN.json` (voice line to words), so that mouths follow the speech.
4. Run `studio/scenes/look.py` in `epNN` again, then export with `studio/film` (its README).

Pictures on phones, papers and screens: `node uiNN.js` in the episode folder. Shared props and short hands: `studio/scenes/library/stage.py`.

**Lamps stand still on film.** `export_shot.py` takes every lamp as it is in the middle of the shot. The party lights of ep21 keep one mix of colours, the spotlight of ep23 d1 and the flashlight of ep21 c2 are on from the start, the light from the door in epsp04 h1 stays off. A flash needs a white card in front of the camera (ep27 a1).
