# Filming in Roblox Studio

Takes shots that were built in Blender, films them in Roblox Studio on the user's PC and hands back finished frames. Free and local, nothing is published. Lamps, colours, blur and picture size are those of Episode 10, unchanged.

**Tested:** packing (same bytes as the older tool), resuming, noticing out-of-date files, joining; all with stand-ins (`python studio/film/tests/run_tests.py`). **Not tested yet:** several shots in one real Studio session. Until that has finished one full episode, the tools of Episodes 8 to 13 stay in `projects/corner-booth-to-yale/tools_backup/`.

## Steps for one episode
WORK = one folder per episode, for example `film_root/ep11` (settings: `studio/pipeline/machine.local.json`). ID = shot.

| Step | Where | Command |
|---|---|---|
| 1. Export a shot | Blender Python, processor only | `FILM_SCENES=folder_with_shots.py python export_shot.py ID:FRAMES:LINESTART WORK/shots/ID [sub4:0.5]` |
| 2. Look at the export | same | `python check_shot.py WORK ID 10 40` makes `WORK/check/ID_010.png` |
| 3. Pack | same | `python pack.py add WORK ID ID ..`; for copying: `python pack.py split WORK/bundles/001.zip` |
| 4. Find mistakes | anywhere | `python studio/preflight.py SERIES/EP --film WORK --not end` must say OK |
| 5. Test pictures | PC, when it is free | `python run_film.py WORK test`; look at `shots/ID/test`, outside grade 8 or more, correct with `fix.json` |
| 6. Film | PC, when it is free | `python run_film.py WORK full`; result `WORK/joined/ID.zip` |

Start step 5 or 6 again after any interruption: it goes on at the first missing picture. A file `WORK/HOLD` stops it between two turns.

## What saves time
- **One Studio start for several shots.** `run_film.py` puts as many shots into one place file as fit into a turn. A mesh or picture that several shots share is copied and loaded once.
- **Nothing twice.** Checksums decide what is done. Only a changed shot, light picture, look or correction is filmed again, and `raw_old` keeps the version before.
- **Mistakes first.** Preflight finds a light reference picture that is out of date and sleeves coloured from a stretched arm. Both cost a filming round in Episode 10.
- `film_log.jsonl` holds the time of every start, light fit and shot. The next plan uses these numbers.

## Files
`run_film.py` plans the turns · `film.py` one turn · `sess.py`, `rbx.py`, `win.py` our own Studio window · `build.lua` builds a shot inside Studio · `state.py` what is finished · `pack.py`, `join.py`, `export_shot.py`, `check_shot.py`, `unwrap.py` · `compare.py` old and new filming of a shot side by side · `hold_bad_ram.py` keeps faulty memory pages out of use (stop it with a file `stop_hold`).
To take over a shot packed by an older tool: `python pack.py place WORK OLD.rbxlx ID KEY.png SCENE.json`.
