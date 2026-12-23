Let's keep running it episode 2 is our biggest emphasis and even beyond that we should make a way to make production faster but not losing quality

<pasted_content id="279b">
document:
# CORNER BOOTH TO YALE — EXECUTION & PIPELINE SPEED-UP DIRECTIVE

We are full speed ahead on the series. We have two parallel objectives right now:
1. **PRIMARY PRIORITY:** Lock and ship **Episode 2 ("The Ten-Minute Timer")** at peak retention quality (45s max, fast cuts, airtight open loop, clean audio).
2. **SYSTEM PRIORITY:** Upgrade our production pipeline so Episodes 2–100 ship **3–5x faster with zero drop in visual or audio quality**.

Do not give me high-level advice—start building the files, manifests, and scripts immediately.

---

## PRIORITY 1: SHIP EPISODE 2 ("THE TEN-MINUTE TIMER" — 45 SECONDS)

Episode 1 stalled at ~500 views across platforms (27.96% Stayed to Watch, 29.38% Avg % Viewed / 20s on a 70s video) because of a 14-second static opening, slow pacing, and TTS stutters. Episode 2 fixes every single one of those bottlenecks.

### Non-Negotiable Quality & Retention Rules for Ep. 2
- **Runtime:** Hard cap at **45.0 seconds**.
- **Muted 3-Second Test:** Frame 1 (`00:00.0`) starts *in medias res* with an immediate visual threat (wet yellow sponge slapping onto a glowing laptop reading `YALE ESSAY: 642/650 WORDS`). Zero world-building narration.
- **Fast Opening Cuts:** Cut camera angles every **1.5–2.5 seconds** in the first 10 seconds.
- **Open Loop + Prop Payoff:** Plant the **red plastic kitchen timer** + **yellow sponge** by `00:05.5`, use the timer for Leo's active boundary decision at `00:19.0`, and return the **exact same timer** for Mom's trash punchline at `00:39.0`.
- **1:1 Audio-Visual Match:** Every spoken line and SFX must match the exact visual on screen.
- **Hard Silence Before Punchlines:** Cut background music to 0% volume `0.2s` before every Mom interruption and the final twist.

### Locked Visual Style Suffix (Trademark-Safe — Append to Every Image/Video Prompt)
> `Stylized 3D blocky plastic toy-figure animation, glossy-matte ABS vinyl texture, blocky torsos and arms, C-shaped hands, expressive dot eyes, warm cinematic tungsten lighting, shallow depth of field, cozy family Chinese restaurant interior with wood-paneled walls, red vinyl booths, glowing red paper lanterns, and a navy blue "YALE" pennant hanging on the wall.`

### Locked Episode 2 Shot & Timing Sheet (`config/ep02.json`)
| Beat & Time | Visual Action (Blocky 3D) | Dialogue (Isolated Line Clips) & SFX | HUD Overlay |
| :--- | :--- | :--- | :--- |
| **01. Hook**<br>`00:00.0–00:01.5` | Extreme close-up, Laptop Screen: `YALE ESSAY: 642/650 WORDS`, blinking cursor. **BAM**—dripping yellow sponge slaps next to trackpad. | **SFX:** Loud wet `sponge_slap.wav`. (Zero music). | `ESSAY: 642/650` |
| **02. Threat**<br>`00:01.5–00:03.0` | Whip-pan up to Mom (red apron, low ponytail) towering over Booth Four, dead-eyed. | **MOM** *(flat, sharp)*: "Dishes. Now."<br>**SFX:** `vine_boom.wav`. | `MOM AGGRO: 25%` |
| **03. Rule Set**<br>`00:03.0–00:05.5` | Tight close-up, Leo's hands (blue/gold sleeves). Grabs red plastic kitchen timer, twists aggressively to `10:00`, slams it between sponge and laptop. | **LEO** *(calm, firm)*: "Ten minutes. Eight words left."<br>**SFX:** `timer_twist.wav` + steady `timer_tick.wav`. | `TIMER: 10:00` |
| **04. Loop 1**<br>`00:05.5–00:10.5` | Wide shot: Mom walks behind counter. **Jump-cut:** Timer reads `09:15`. Leo types two words. Mom's head pops straight up from behind booth divider next to his ear. | **MOM** *(sharp, zero pause)*: "So… you're not doing the dishes?"<br>**SFX:** `cartoon_pop.wav` + `vine_boom.wav` (music dead). | `ESSAY: 644/650`<br>`MOM AGGRO: 60%` |
| **05. Guilt Trap**<br>`00:10.5–00:19.0` | Two-shot: Leo silently points to `09:10`. Mom puts hands on hips, eyes narrowing. **Cut to Grandpa** (brown tweed, red bowtie) slowly raising teacup to hide his face. | **MOM** *(rapid-fire, rising pitch)*: "Am I annoying? Be honest. I work twelve hours, I ask one tiny thing—and you set a timer on your own mother?"<br>**SFX:** Soap-opera violin swell + crisp 1s `tea_slurp_clean.wav`. | `⚠️ GUILT TRIP ACTIVE` |
| **06. Rehook / Decision**<br>`00:19.0–00:26.0` | Close-up on Leo. Calmly turns the red timer *around* to face Mom, taps `08:55`, and starts typing fast. | **LEO** *(deadpan, unbothered)*: "Eight minutes fifty-five. Then I'm all yours."<br>**SFX:** Music hard-cuts; rapid keyboard clacks. | `BOUNDARY SET` |
| **07. Speedrun**<br>`00:26.0–00:34.0` | Screen flashes `650/650 WORDS — SAVED`. Leo shuts laptop, grabs sponge, speedruns massive tower of plates at kitchen sink (2x speed, bubbles flying). | **SFX:** Laptop click, high-tempo arcade beat, rapid scrubbing + splashing. | `DISHES: 40/40` |
| **08. Payoff**<br>`00:34.0–00:39.0` | Medium shot, Booth Four. Leo drops clean sponge next to timer right as it hits `00:00` and rings. Sits down under Yale pennant smiling. | **SFX:** `timer_ring.wav` + victory chime. | `ESSAY: DONE`<br>`DISHES: DONE` |
| **09. Mirrored Twist**<br>`00:39.0–00:45.0` | Mom pokes out of kitchen door holding a black trash bag. Silently twists the **exact same red timer** back to `10:00` and sets it on his closed laptop. Slow zoom on Leo's dead-eyed stare. | **MOM** *(calm, victorious)*: "Trash. Ten minutes."<br>**SFX:** Record scratch (music dead), `timer_tick.wav`, `xp_shutdown.wav`. | `NEW QUEST: TRASH`<br>`YALE ODDS: 0.4%` |

---

## PRIORITY 2: MAKE PRODUCTION 3–5x FASTER WITHOUT LOSING QUALITY

Refactor our repo/pipeline around these 6 speed multipliers so future episodes take minutes to assemble instead of hours:

1. **Single-Source Episode Manifest (`config/epXX.json`):**
   - Drive the entire episode from one JSON schema containing `clips[]`, `vo_lines[]` (character, text, start_time, stability/style settings), `sfx[]` (file, timestamp, gain), `music_mute_windows[]` (exact `[start, end]` hard-cuts before punchlines), `hud_states[]`, and `captions[]`.
   - Changing a single timing beat updates audio, ducking, HUD, and captions automatically—zero manual re-syncing.
2. **Isolated Line-by-Line TTS + Phonetic Cache (`pronunciations.json`):**
   - Generate every dialogue line as its own cached `.wav` hashed by `(character + text + voice_settings)` using ElevenLabs Stability `0.45–0.55`, Style `0.35`, with word-level timestamps.
   - If one line stutters or needs a punchier delivery, we re-roll **only that 2-second line** instead of regenerating the whole track.
   - Auto-apply a shared `pronunciations.json` map (e.g., `"General Tso's" -> "General So's"`, `"bao" -> "bow"`, `"Crab Rangoon" -> "Crab Ran-goon"`).
3. **Locked Asset Bank & Reusable Reaction Clips (`assets/bank/`):**
   - Maintain canonical `ref_frame` images for our permanent locations (`booth4_ref.png`, `counter_ref.png`, `sink_ref.png`, `alley_ref.png`) and cast (`leo_ref.png`, `mom_ref.png`, `grandpa_ref.png`, `grandma_ref.png`, `mei_ref.png`) to eliminate visual drift and prompt re-rolling.
   - Build a reusable **Reaction Clip Library** (e.g., `grandpa_tea_slurp_2s.mp4`, `leo_deadpan_zoom_2s.mp4`, `mom_booth_pop_1.5s.mp4`) that can be dropped directly into any future episode manifest.
4. **Normalized SFX & Template Presets (`assets/sfx/` & `templates/`):**
   - Pre-normalize all recurring SFX (`sponge_slap.wav`, `vine_boom.wav`, `bleep_1khz.wav`, `tea_slurp_clean.wav`, `timer_tick.wav`, `timer_ring.wav`, `xp_shutdown.wav`, `record_scratch.wav`) to consistent loudness so mixes sound punchy on the first render.
   - Lock global caption presets (White = Leo, Yellow = Mom, Red = Yelling/Bleep) and HUD corner layout inside TikTok/Reels/Shorts UI safe zones.
5. **Fast Proxy Preview Mode (`--preview` vs `--final`):**
   - Add a `--preview` flag to the render script that compiles at `540x960` using FFmpeg `-preset ultrafast` in seconds so we can check pacing, comedic silence, and 3-second hook energy immediately—then run `--final` (`1080x1920`, high bitrate, full sidechain music ducking) once timing is locked.
6. **Automated Pre-Flight QA Script (`scripts/qa_check.py`):**
   - Before final export, automatically flag: runtime > 45s, first 3 seconds with < 2 visual cuts, missing SFX files, audio clipping (> -1 dBTP), or caption overlaps with platform UI margins.

---

## PRIORITY 3: QUEUE OPEN-LOOP FIXES FOR EP. 3 & EP. 4 (ZERO NEW IMAGES)

Once Episode 2 and the upgraded pipeline are running, queue these two open-loop manifest updates reusing our existing images:
- **Episode 3 ("The Crab Rangoon Manifesto" — 40s):** Hide the Crab Rangoon until `00:27.0` so the open loop holds. Open on cropped horrified Leo (`00:00–00:02`: *"Getting geeked to write my Yale essay just ruined my entire future"*), run blank doc -> dumpster smoke -> cropped red-eyes epiphany -> god-mode typing -> 8 AM sober rehook (`00:22–00:27`), then reveal **`MY TRUTH AS A FRIED WONTON`** + a 1.5s flashback flash of the lightning Crab Rangoon (`00:27–00:34`), ending with Mom (`00:34–00:40`).
- **Episode 4 ("Projectile Motion" — 43s):** Start on tight-cropped vibrating screaming baby (`00:00–00:01.8`), cut to Leo's AP Physics book at `00:01.8` with the felony open-loop hook (*"This screaming baby is the reason I just caught a felony while studying for Yale"*), escalate through angry customers -> Mom yelling -> *"Fine. Let's test projectile motion"* (`00:18`) -> punt to the sun (`00:27`) -> applause -> police sirens + AP Physics book payoff (`00:37.5–00:43.0`).

---

## YOUR IMMEDIATE NEXT STEPS
Start executing right now in this order:
1. Build **`config/ep02.json`** with every shot, visual prompt, isolated dialogue line, SFX timestamp, hard music-mute window, and HUD state for Episode 2.
2. Output the refactored **pipeline architecture & core scripts** (`build_audio.py` with line caching + phonetic map, `render_episode.py` with `--preview` / `--final` + automated sidechain ducking/mute windows, and `qa_check.py`).
3. List the exact image/clip files needed for Episode 2 (plus our reusable reaction clips) so I can drop them into `assets/` and run our first `--preview` render immediately.
</pasted_content id="279b">
