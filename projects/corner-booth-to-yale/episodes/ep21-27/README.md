# Episodes 21 to 27 and Big Game, Small Ring (sp04)
Shots built on 2026-12-27 from the user's Google Sheet. 22, 23 and 27 are timed to the recorded voices (`scripts/fit11.py` turns the ElevenLabs takes into lines and words). The lengths of 21, 25 and the special are still drafts.

| Folder | Film | Shots | Still open |
|---|---|---|---|
| ep21 | Locked In, Party Of Forty | 28 | shorter first line (user) |
| ep22 | The Wrong Sink | 24 | film finished with the rewritten opening and bigger counters (v5), user watches it |
| ep23 | Where's The Other Two? | 29 | film finished with the rewritten opening and bigger counters (v5), user watches it |
| ep24 | (sheet title, 35 s cut) | 27 | PAUSED by the user. All shots, voices and sound are done; only filming and the last assembly are missing |
| ep25 | No Phones Allowed (35 s cut) | 29 | PAUSED by the user. All shots, voices and sound are done; only filming and the last assembly are missing |
| ep27 | Mysterious Era | 26 | v3 finished; the rewritten opening is a draft that scored 6.5 twice, on hold |
| epsp04 | Big Game, Small Ring | 24 of 27 | second line and the pictures b1 to b3 (user) |
| 26 | not started | | on hold (user) |

## When the voices arrive
1. Install the finish kit in a work folder (`studio/finish/README.md`), copy `scripts/*.py` there, make the sounds with `python3 scripts/sounds21.py`.
2. Put the takes in, then `python3 scripts/mk_epNN.py` and `python3 ../ep14-16/scripts/mkplan.py NN ep21-27/epNN`: this writes the real lengths into `plan.json`. `plan.json` in this folder still holds draft lengths.
3. Put the measured words into `epNN/wordsNN.json` (voice line to words), so that mouths follow the speech.
4. Run `studio/scenes/look.py` in `epNN` again, then export with `studio/film` (its README).

Pictures on phones, papers and screens: `node uiNN.js` in the episode folder. Shared props and short hands: `studio/scenes/library/stage.py`.

**Lamps stand still on film.** `export_shot.py` takes every lamp as it is in the middle of the shot. The party lights of ep21 keep one mix of colours, the spotlight of ep23 d1 and the flashlight of ep21 c2 are on from the start, the light from the door in epsp04 h1 stays off. A flash needs a white card in front of the camera (ep27 a1).

## Paused on 2026-12-28 (Episodes 24 and 25)
Continue only when the user asks. What is left: film the bundles in the shared folder `film-to-mac/leo25` (29 shots, use a1 from bundle 002) and `film-to-mac/leo24` (27 shots, light corrections in `fix/`), sharp pictures only; the test sheet of 25 was looked at and nothing has to change. Then `take.py NN`, `render_episode.py epNN --preview`, `qa_check.py`, `--final`. The work folder (settings, fitted voices, scripts) is saved as `leo-21-27/paused/work_ep24_ep25.tgz` in the shared folder, not in this repository.

Episode 25 when it stopped: 12 of 29 shots are in the shared folder (b1 b2 b3 c1 c2 c3 d1 d2 d3 d4 e1 e2); e3 e4 f1 f2 f3 f4 g1 g2 are filmed but only on the MacBook; g3 h1 i1 i2 i3 i4 i5 a1 a2 are still to film. Episode 24 is not started, its bundles are on the MacBook.

**A new line on old pictures.** `scripts/face.py` paints over the flat face parts of a filmed figure and draws new eyes and a mouth that follows the voice. `face22_a1.py`, `face22_a2a3.py`, `split22.py` (chase above, people below) and `face23.py` are how the v5 openings of 22 and 23 were made, in this order; their paths point at the working folder of that day.
