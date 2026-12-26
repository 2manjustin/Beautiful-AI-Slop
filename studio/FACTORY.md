# Film factory: several episodes at once

`studio/factory.py` runs the steps of several episodes side by side. Voices and filming share one graphics card, so they queue there, earliest date first. Scenes, checks, sound and edits run beside it on the processor.

**Tested:** with made-up episodes (`python studio/tests/test_factory.py`). **Not yet used for a real episode.** It adds order and side-by-side work; it does not make one filming turn faster (that is `studio/film`).

```
python studio/factory.py new corner-booth-to-yale/ep11 --work FOLDER --due 2026-12-30
python studio/factory.py status
python studio/factory.py run corner-booth-to-yale/ep11 corner-booth-to-yale/ep12
```

1. `new` writes `factory.json` into the episode folder: the list of steps. Check its `vars` (folder with `shots.py` and `plan.py`, shot list, Blender Python). Steps can be changed or removed per episode.
2. `run` works until nothing more can be done on this computer, then says for each episode what it waits for. Start it again at any time: finished steps are skipped, a changed file repeats only what depends on it.
3. Steps marked `cloud` or `pc` run only there. Copy the folder `bundles` (with `ready.txt`) to the PC, then `python studio/film/pack.py unpack WORK`, and bring `joined` back.

**Stops for people.** Voices and finished film wait for the user: `factory.py ok EP STEP --words "..."`, only with words the user really wrote. Test pictures and film wait for an outside grade of 8 or more: `factory.py grade EP STEP 8.5 --by "..."`. An answer counts only for the files that were shown. The factory never posts.

**When something breaks.** Only that episode stops. The end of its log is printed; whole logs are in `factory_root/logs`. A file `HOLD` in `factory_root` starts no new steps. Settings: `studio/pipeline/machine.example.json`.
