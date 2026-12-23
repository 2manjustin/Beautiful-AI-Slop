# Automatic run: make the next long scenes on Higgsfield

The user approved (2026-12-20): free Seedance 2.5 Draft clips, downloads, automatic runs after each refill, no frame-by-frame quality checks.
Credits: on 2026-12-20 the user said to run through Higgsfield and that they have credits now (60, Plus plan). Use Free drafts wherever offered. Credits already in the account may be used for scenes when the button's price fits the balance; say the price and what is left.
NOT approved: buying credits, paying, upgrading, 1080p upscales, changing account settings, entering passwords. If any of those is needed, stop and say so.

Run from the `studio` folder. `py autorun.py status`, `next`, `done ID URL`, `fail ID REASON`, `build N [--vertical]`, `season [--vertical]`.

1. `py autorun.py next`. If it prints ALL DONE: build the season both ways, delete the recurring cron job (CronList, CronDelete), report, stop.
2. Built-in browser, tab with `https://higgsfield.ai/ai/video?model=seedance_2_5` (open it if missing). Signed out → ask the user to sign in, stop. Never enter a password.
3. If the button says "Resets at …", the allowance is used up: end quietly with the reset time. Do not press "Use daily session" for anything that isn't marked Free.
4. FIRST RUN ONLY, if `refs/cast_funny.png` is missing: on `https://higgsfield.ai/ai/image?model=nano-banana-3` (must say Free, 16:9, attach the cast picture from Generations) make one lineup of the side characters using the descriptions in `scenes_full.py`, left to right Gary, Chef Bao, Servo, Mia, same blocky toy style, plain beige background, no text. Save it to `refs/cast_funny.png`.
5. References, in order: leo_clean (Uploads), cast picture, funny cast picture (both under Image Generations). The old HUD picture (MAIN QUEST panel) must NOT be attached.
6. Replace the whole prompt with the one from `next` (ctrl+a, type). Set the length shown by `next` (slider: click the handle, arrow keys, confirm the number). Seedance 2.5 Draft, 480p, 16:9, sound on, batch 1.
7. The button must read "Generate Free". Click once. Wait until "1 video running" is gone (about 2–3 minutes).
8. Top tile: the real video address is the `<video>` currentSrc of the top item with the right duration. `py autorun.py done ID URL`. It refuses wrong lengths and clips already used.
   Tile empty with a crossed-out eye = the site's filter flagged it. `fail ID flagged`, then one more try with plainer, milder wording of the same harmless scene; flagged again → `fail` again (it is skipped) and tell the user. Never try to get around the filter beyond that.
9. If the button still says Free, do the next scene. Otherwise stop.
10. For every episode that got a new scene: `build N` and `build N --vertical` at the same time, then `season` and `season --vertical`.
11. Report briefly: scenes made, scenes left, next refill time. Quest panels are placed automatically; captions are not added to long scenes.
