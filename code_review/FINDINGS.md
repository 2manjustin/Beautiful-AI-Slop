# Findings, most important first

Paths start at `blender-kit/`. "Farm" = the program that shares finals between the computers. Tests ran on private copies; no real render was made. Effort: small = under an hour of careful work, medium = a few hours, large = a day or more (rough estimates).

## A. Can let a bad picture or a bad film through

### 1. Your quality floor is not checked on new episodes, and it passes when its pictures are missing
- **Where:** `scripts/studio/scripts/lib/finish_kit.py` lines 24, 359, 392, 411. The only caller is `E4/shots/kit/studio_post.py` line 46, the old one-command studio.
- **What goes wrong:** the farm and `qa_check.py` never call this check. Also, its picture folder is a fixed address on drive C. If that folder is missing, the check says "equal or above" without comparing anything.
- **Proof (measured):** a plain grey picture was checked twice. With the benchmark pictures: "PROBLEMS, floor: below, too dark, colours too weak". With a missing folder: "OK, floor: equal or above".
- **Fix:** use `quality_benchmark` inside the project, stop with an error if it is missing, and call the check in `final3.py finish` for every shot. First run it on the approved Episodes 2 and 3 to see that good shots pass.
- **Effort:** medium.

### 2. A shot without a passed check counts as finished
- **Where:** `scripts/studio/scripts/render_episode.py` lines 12-18.
- **What goes wrong:** the note says a final needs a passed check. In fact, a missing `check.json` is accepted. The build code inside `check.json` is not compared either, so old pictures can count after a rebuild (read, not tested).
- **Proof (measured on real files):** Episode 4 shot `h3a` has all 58 frames and no `check.json`. The program answers "final".
- **Fix:** accept only when `check.json` exists, says OK, and has the same code as `release.json`. **Effort:** small.

### 3. When the last step of a shot fails, the farm still calls it ended
- **Where:** `scripts/render_farm3/final3.py` lines 192-203 (`give`, `one_finish`) and 143 (`cpu`).
- **What goes wrong:** the result of the finishing step is ignored. The shot is marked as ended and is not tried again in that run. It is only named in the last log line.
- **Proof (real log):** in Episode 4, making the video of `h3a` failed (ffmpeg, code 3221225794). The farm went on, and the shot still has no video and no check. The cause of the ffmpeg failure is not known.
- **Fix:** mark as ended only when `check.json` was written. Try again up to 3 times, then print a clear warning. **Effort:** small.

## B. Can stop the work without anyone noticing

### 4. One small error can stop a computer, or the whole farm, for the rest of the night
- **Where:** `final3.py` lines 219-243 (`loop`) and 244-253 (main loop).
- **What goes wrong:** only choosing and rendering are protected. An error in saving `speed.json`, comparing the Mac or reading `workers.json` ends that worker, and it is never started again. In the main loop the same error ends everything.
- **Proof (measured, with the real program and stand-in pictures):**

| Case | Result |
|---|---|
| Nothing wrong | 4 of 4 shots finished |
| `workers.json` half saved while running | Farm stopped, 1 of 4 shots rendered, none checked |
| `workers.json` saved with an invisible mark (BOM), as some Windows editors do | The same |
| Another program holds `speed.json` open for 4 seconds | Worker died, 8 of 40 frames made, farm waited forever |

- **It has happened:** the Episode 3 log shows a worker dying in `take`. That one place was then protected; the others were not.
- **Fix:** put the whole body of `loop` in a guard that gives the frames back and goes on. Start dead workers again. Keep the last good `workers.json` when a new one cannot be read. Never let `speed.json` stop work. **Effort:** small to medium.

### 5. The program needs files and locks in a temporary folder on drive C
- **Where:** `scripts/render_farm3/final3.py` lines 7-8, `farm3.py` lines 3-4, `scripts/studio/scripts/build_audio.py` line 42, several files in `scripts/beauty` and `scripts/shot_examples`.
- **What goes wrong:** if Windows or a clean-up empties that folder, finals, tests and new voices stop. It also breaks your rule not to use drive C. The needed `studio_farm` files are not in `blender-kit`.
- **Proof (measured):** 26 mentions of that one folder; 33 program files contain a fixed drive C user address.
- **Fix:** move `studio_farm`, `gpu.sh`, `cpu.sh` and the locks to one folder on D. Read all addresses from one settings file. Do this only while nothing is rendering, because every program must use the same locks. **Effort:** medium.

### 6. The farm can end while a shot is still missing
- **Where:** `final3.py` line 213 (`done`).
- **What goes wrong:** it counts ended folders. Repair parts from `parts.json` count too, so one part can take the place of one missing shot.
- **Proof (measured):** 4 shots, one not released, one repair part. The farm ended after 9 seconds with shot `d` still open. It did name `d` in the last line.
- **Fix:** check that every shot in the list has ended, and ignore the parts in that count. **Effort:** small.

### 7. A frozen render has no time limit
- **Where:** `farm3.py` line 23 and `pc()` in `studio_farm/farm.py`.
- **What goes wrong:** if Blender hangs, the program waits forever and keeps its lock fresh, so nobody else gets the graphics card.
- **Proof:** read in the code: `cmd` is called there without a time, and the refresh thread stops only when the command ends. Not seen in the logs.
- **Fix:** stop a batch that made no new frame for about 10 minutes and give the frames back. **Effort:** small.

## C. Sound and captions

### 8. Captions vanish when two people talk at once
- **Where:** `scripts/studio/scripts/lib/manifest.py` line 87.
- **What goes wrong:** each caption is cut off at the start of the next one in the list, even if that one starts earlier. Lines not written in time order break too.
- **Proof (measured):** two overlapping lines: "And a third." gets the time 2.96 to 1.96, so it is never shown. Lines in the wrong order: 4.96 to 0.96, also never shown. `qa_check.py` has no test for two voices at once.
- **Fix:** sort by time first; for real overlaps show both speakers in two rows; let the check FAIL on any caption shorter than 0.3 s. **Effort:** small to medium.

### 9. A new voice take is not compared with the script
- **Where:** `scripts/studio/scripts/build_audio.py`, `store` and `ensure`.
- **What goes wrong:** the program writes down what the speech checker heard, then uses take 1 without comparing. Warnings of the sound mixer go into `report.json`, but the final check does not read them. The voice file is not part of the cache name, so a changed voice may keep old lines.
- **Proof:** read in the code. The Episode 2 and 3 reports have no warnings and no missing sounds.
- **Fix:** compare heard text and script, mark lines under about 85 % the same, and let the final check show all warnings. Your ear still decides. **Effort:** small.

## D. Makes a new episode slow

### 10. Finals accept only Episodes 3 and 4
- **Where:** `final3.py` line 7; `burn.py` and `probe.py` use only the last digit of the episode number, so Episode 10 would be read as 1.
- **Proof:** read: any other episode stops with "set EP=ep03 or EP=ep04".
- **Fix:** find the folder from the settings file of the episode. Remove the old "wait for Episode 2" rule. **Effort:** small.

### 11. The one-command studio does not start
- **Where:** `E4/shots/kit/studio_stub.py` line 5, called by `studio_build.py` line 121.
- **Proof (measured):** `studio.py check` with a two-line story ends with `No module named 'shots'`. The folder `studio_farm`, which it also needs, is missing too.
- **What it means:** there are two programs that do not work together: the old one goes from story to video but does not start here, and the new one has good sound and finals but does not build scenes.
- **Fix:** do not repair the old one completely. Take its scene builder and connect it to the settings file of the new one. **Effort:** large.

### 12. A fresh copy of the sound studio stops at once
- **Where:** `scripts/studio/scripts/build_audio.py` line 76 and `qa_check.py` line 15.
- **Proof (measured):** `qa_check.py ep04` ends with "cannot find the path ... assets/sfx_own". `build_audio.py ep04` then asks for missing voices. The `assets` folder is not in the kit.
- **Fix:** create empty folders by itself and say in plain words which files to copy. **Effort:** small.

### 13. Missing gestures and props only give a warning
- **Where:** `E4/shots/kit/studio_build.py` line 221 and its uses.
- **What goes wrong:** if a pose, a prop or a look fails, the shot is still marked as built.
- **Proof:** read in the code. **Fix:** allow it for previews, refuse it for finals. **Effort:** small.

## E. Smaller points

| No. | Where | Problem | Proof | Fix | Effort |
|---|---|---|---|---|---|
| 14 | `final3.py` 205-212 | The proof that Mac and PC pictures match is one frame, kept forever. A new Blender or grade does not renew it. | Read; the only proof is from Episode 2, shot `s7c` | Add Blender version and grade code to its name | Small |
| 15 | `gpu.sh`, `cpu.sh`, `farm.py` `locked` | Two waiting jobs can both remove an old lock and both start. | Traced step by step; not seen in logs | Use a real file lock, as `run.lock` does | Medium |
| 16 | `farm3.py` 17-23 | The Mac's job list is copied before the Mac is locked, so a test can replace it. | Traced | Give each job list its own name | Small |
| 17 | `final3.py` 286 | A normal cut where the computer changes marks the shot as not OK. | Read | List it as "look at this", not as an error | Small |
| 18 | `E4/shots/kit/props_day.py`, `props_desk.py` | Cannot be loaded alone, only through `props_kit`. | Measured | Move shared parts to a small own file | Small |
| 19 | `scripts/shot_examples/E2_v3/b7c/stage3.py` | A pasted piece, not a working program. All other 194 files compile. | Measured | Done: renamed to `stage3_paste_in.txt` | Small |
| 20 | `scripts/render_farm3/test_offline.py` | Did not run in a copy of only the farm's Python files. Its Mac address is masked, and the address rule would refuse the masked text. | Run: stopped at missing `workers.json`; masked text: read | Use an invented address | Small |
| 21 | `sound_kit.py` (two different versions), `*_before_*.py`, `*_approved.py`, `film8.py`/`stills8.py` | Copies drift apart; it is unclear which one is right. | Compared | One version, the rest in a folder `old` | Medium |
| 22 | `finish_kit.py` (82), `sound_kit.py`, `studio_build.py`, others | Errors are swallowed without a word. | Read | Print one line for each | Small |
| 23 | `scripts/studio/scripts/_import_ep02.py`, `E4/shots/kit/sync_kit.py` | Running them by mistake overwrites current files. | Read, not run | Ask for a clear word such as `--overwrite` | Small |
| 24 | Whole kit | Almost no automatic tests. | Read | Start with the tests named here | Medium |
