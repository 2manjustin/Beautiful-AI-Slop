# Plan: update scripts/make_extras.py for the rewritten "Corner Booth to Yale" story

Only file edited: `scripts/make_extras.py`. Not touched: render_episode.py, config/, assets/.

## Facts gathered (read-only)
- Config titles: P1 "The Daily Juggle", P2 "Boss Wave: Friday Rush", P3 "After Close", P4 "Decision Day".
- Final quest_percent per part (last `hud.quest_percent`): P1 7, P2 12, P3 80, P4 100.
- config/keyframes.json: 16 keyframes with `used_by` clip ids; assets/keyframes/ is currently EMPTY.
- Clips: only p1_c2a/p1_c2b (generated 23:44-23:48, before STORY_READY) + fallback p1_c3/p1_c4; p1_c1 uses the reference video via `source`. P2-P4 have no footage.
- STORY_READY = 01:17:51. All 20 VO jsons are 00:02-00:02:51 (older) -> all stale by mtime; many new clip ids have no VO json at all (p1_c5..c8, p2_c6..c8, p3_c6..c8, p4_c6..c9) -> renderer synthesizes fake timings. SRTs produced now must be re-run after VO regeneration.
- render_episode: VO_LEAD 0.15, VO_TAIL 0.35, build_timeline frame-rounds with FPS; episode_final_state, take_list, GRADES, parse_range used by extras.

## Changes to make_extras.py
1. **Defensive import**: `try: import render_episode as RE except Exception: RE = None` (log reason). Local fallbacks:
   - `parse_range` from common; local `final_quest(part)` from config (no RE needed);
   - local `load_vo` (json words -> evenly spread over mp3 -> fake 2.6 wps) and `build_timeline_local` (dur = max(range len, vo_dur + 0.35), VO starts 0.15 s into segment, seconds-based, no frame rounding) returning simple objects with `.words/.end/.clip`;
   - local `take_list` via `common.clip_sources` + `probe_duration` (+ `source` trim handling, ref clamp 6.70 s);
   - local GRADES copy for grading.
   `make_srt` uses `RE.build_timeline` if available and it doesn't raise, else the local one.
2. **VO staleness check**: per part, for each clip: VO json missing, mtime < config/STORY_READY mtime, or json `text` != config voiceover -> collect; log "part N: SRT uses stale/missing VO for [...]; re-run --no-thumbs after VO regen". Summary printed at end.
3. **Hooks/quest from config**: `hook = ep["title"].split(":")[0].strip().upper()` -> THE DAILY JUGGLE / BOSS WAVE / AFTER CLOSE / DECISION DAY (explicit HOOKS override dict kept with those values as a safety net). Quest chip = last quest_percent in that part's config.
4. **Frame picker** rewritten over a candidate list per part:
   - generated takes for the part's clips (clip_sources; fresh = mtime >= STORY_READY gets priority bonus; old/fallback takes lower bonus),
   - `source` footage (reference) with low weight,
   - stills: `assets/keyframes/{name}.png` whose `used_by` includes a clip of this part (also `init`/`alt_inits` names when they are keyframes) — loaded with PIL, scored once.
   Scores = existing sharp/mid/face/flash heuristic + source-priority bonus. Missing/unreadable files are skipped with a warning; part skipped only if zero candidates. Thumbnail generation no longer requires a rendered mp4. `read_frames` gets a still-image path (no -ss) so grading works for PNGs.
5. **Posting kit**: new KIT text (titles <70 chars asserted, "Part N/4" where N/4 comes from episodes.json count, 1-2 line descriptions, 5-8 hashtags asserted, pinned comment). Intro line: 4-part series. Each part also lists hook, final quest %, SRT path + a "VO stale - re-run SRT" note when applicable. Add a per-part `facts` list of VO substrings (e.g. "table nine", "Eleven PM", "congratulations") checked against the config VO; warn if a fact is no longer in the VO.
   Draft copy:
   - P1 "The Daily Juggle: homework vs. our family restaurant | Part 1/4" - Calc in the corner booth until the door chimes; table four, table six, Friday at six. Pin: quest 7%, calc set 40%, six o'clock = boss wave -> Part 2/4.
   - P2 "Boss Wave: Friday rush at my family's restaurant | Part 2/4" - 6:05, 12 open orders, problem #7 solved on the kitchen counter in 10 sec, then a party of twelve. Pin: table nine still waiting on dumplings; essay due in 9 days -> Part 3/4 After Close.
   - P3 "After Close: writing my Yale essay at 11 PM | Part 3/4" - stamina zero, blank 650 words, Mom's dumplings, Dad: "write about this", submitted Jan 1 11:58 PM. Pin: quest 80%, now we wait -> Part 4/4.
   - P4 "Decision Day: opening my Yale decision mid-rush | Part 4/4" - 7 PM Friday, Mom takes the tray, Dad leaves the wok on, accepted, table nine finally gets dumplings. Pin: quest complete, corner booth to New Haven, next quest loading.
6. Docstring updated (24 fps note: SRT time-based).

## Run
`.venv\Scripts\python.exe scripts\make_extras.py --parts 1 2 3 4 --no-thumbs` -> output/part{1..4}.srt + output/posting_kit.md; report stale-VO parts (currently all four).

## Re-run after final VO + render
- `.venv\Scripts\python.exe scripts\make_extras.py --parts 1 2 3 4` (SRT + thumbs + kit), or `--no-thumbs` / `--no-srt` subsets.
