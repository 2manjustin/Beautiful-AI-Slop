# When the user says "go"
Everything is made on this PC for free. Nothing starts by itself; only on the user's word. No Higgsfield unless they ask (that route is AUTORUN.md).
Run from the `studio` folder, each long step in the background:
1. `N=8 py C:/Users/justi/ComfyUI-Local/fastget.py` : finishes the model download where it stopped, checks fingerprints. Skips at once if complete.
2. `py local_studio.py setup`, then `py preflight.py` : must print PREFLIGHT OK with no "not in" lines except a.png.
3. First real test: `py local_studio.py make dinner_rush --only 1`. Look at a few frames, time it, tell the user the real speed. Never tested before this point: the full video model on the 8 GB card. If memory runs out: lower W,HH in local_studio.py to 768x448, then raise `--reserve-vram`.
4. `py local_studio.py go` : side-character pictures (two tries each; look at them, swap in `refs/keyframes/alt/` if better), then 12 scenes / 87 shots, panels, music, 6 episodes, vertical versions, full season. Safe to stop and rerun; finished shots are kept.
5. Report scenes done, problems, and the files in `episodes/`.
Scenes that already have a website version in `ai_drafts/` (Episode 1, both scenes) are kept, never remade. Start pictures for Gary, Bao, Servo and Mia were cut from those clips; only the gym and dorm pictures are still made from text. Reference write-up: `kit/yale-quest-kit/HOW_HIGGSFIELD_DOES_IT.md`.
HyperFrames (connector, HTML motion graphics) is for titles, captions and quest panels, not for making the characters. Check cost before any cloud render.
Never touch `clips/ep01/shot01.mp4`.
