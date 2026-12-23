<pasted_content id="279b">
# CORNER BOOTH TO YALE — V2 PRODUCTION & SCRIPTING BRIEF

## 1. PROJECT OVERVIEW & GOAL
We are producing a scalable 100-episode vertical (9:16) animated short-form comedy series ("Corner Booth to Yale") for YouTube Shorts, TikTok, and Instagram Reels.
- **Premise:** Leo (17) is trying to get into Yale while studying in Booth Four of his family's Chinese takeout restaurant, constantly interrupted by restaurant chaos and his chaotic family.
- **Current Baseline (Episode 1 Analytics):** ~500 views across platforms, 27.96% Stayed to Watch, 29.38% Average % Viewed (20s avg on a 70s video).
- **Primary Objective for Episode 2+:** Push **Stayed to Watch past 55–65%** and **Average % Viewed past 45–55%** by cutting runtime to **35–45 seconds**, starting *in medias res* on Frame 1, and switching to prop-driven visual storytelling.

---

## 2. VISUAL STYLE BIBLE & LOCKED CAST (TRADEMARK-SAFE)
Append this Master Style Suffix to every visual prompt (never use trademarked toy/game names):
> "Stylized 3D blocky plastic toy-figure animation, glossy-matte ABS vinyl texture, blocky torsos and arms, C-shaped hands, expressive dot eyes, warm cinematic tungsten lighting, shallow depth of field, cozy family Chinese restaurant interior with wood-paneled walls, red vinyl booths, glowing red paper lanterns, and a navy blue 'YALE' pennant hanging on the wall."

**Locked Cast & Signature Comedy Loops:**
- **Leo (17, Lead):** Short spiky black hair, royal blue zip-up jacket with gold sleeve/collar trim. Voice: fast, punchy, slightly sleep-deprived, sarcastic; drops into flat deadpan when broken. Occasional 1kHz-bleeped curses for comedic peak.
- **Mom:** Black hair in low ponytail, red apron over white short-sleeve shirt. Loop: rapid-fire guilt-trip interruptions ("When are you doing the dishes?" -> "Am I annoying? Be honest."). Sharp, zero pauses, instant tone flip.
- **Grandpa:** Swept-back white hair, white mustache, brown tweed jacket, red bowtie. Loop: **100% silent.** Comedy via dead-eyed stares, slow nods, loud wet tea slurps, and absurdly high expectations.
- **Grandma:** Curly gray hair, round wire-frame glasses, buttoned olive-green cardigan. Loop: aggressively sweet food-bombing (sliding steaming bao/soup onto his laptop mid-test).
- **Mei (8, Little Sister):** Double pigtails with red ties, mustard-yellow sweater. Loop: smug gremlin energy flexing 2nd-grade 100% spelling tests over Leo's Ivy League grind.

---

## 3. MANDATORY SCRIPTWRITING & RETENTION RULES
Every script from Episode 2 onward MUST follow these rules synthesized from Short-Form Storytelling + Viral Content Intelligence research:

1. **Runtime Target:** **35–45 seconds max** (25–35s for tight fairness/suspense gags; 35–45s for character comedy). Zero filler.
2. **Muted 3-Second Test (Anti-X005 / Anti-X008):** Frame 1 (`00:00`) must show ONE clear disturbed object, readable screen/sign, or visible threat before any explanation. No slow world-building narration ("Every kid has a dream school...").
3. **Fast Opening Cuts:** Cut camera angles every **1.5–2.5 seconds** during the first 10 seconds. Never hold a static shot.
4. **Return the Same Prop at the Payoff (Anti-X001):** Plant one physical object in `00:00–00:04` and bring that EXACT object back to deliver the ending twist. Do not introduce an unrelated joke/prop at the end.
5. **Give Leo an Active Decision (Anti-X002):** Leo cannot just complain in voiceover. He must enforce a boundary, make a clever counter-move, or take an unhinged action that causes a visible reaction.
6. **Escalation With Cost (Anti-X003):** Every repeated beat (like Mom's loop) must add a new cost, deadline, or relationship shift—never repeat the exact same beat flatly.
7. **Standalone First-Time Clarity (Anti-X004):** A stranger must understand who wants what by `00:04` without having seen Episode 1.
8. **Four S's + Rehook Structure:**
   - `0:00–0:04` **Hook:** Visual threat + Subject & Stakes (simple, superclear).
   - `0:04–0:10` **Lock-In:** Establish the rule/object and make the viewer need to see who wins.
   - `0:10–0:20` **Block 1:** First escalation / interruption.
   - `0:20–0:23` **Rehook:** Attention reset raising stakes or flipping the dynamic.
   - `0:23–0:37` **Block 2:** Leo's active decision + high-speed payoff sequence.
   - `0:37–0:45` **Mirrored Twist + Optional Quick CTA:** Return the opening prop for the punchline.

**Rotate 3 Proven Story Engines Across the Series:**
- **Mirrored Fairness Comedy** (*The Last Dryer* model): An unfair rule or interruption turns back on the character via the same prop.
- **Care With a Proof Object** (*The Punch Card* model): Accumulated family effort becomes one visible physical object at the end.
- **Visible-Threat Chaos / Suspense** (*Last Stop, Lost Time* model): High-stakes boss waves driven by tight timers and SFX.

---

## 4. AUDIO, SFX & PIPELINE RULES (FIXING EPISODE 1 ISSUES)
- **Audio-First Assembly:** Generate and time-lock ALL voice lines and SFX before generating or cutting video clips.
- **1:1 Audio-Visual Match:** Every spoken action MUST match the exact visual on screen (no yelling takeout orders over a tea-pouring shot).
- **Separate TTS Clips (Prevent Stutters):** Generate one audio file per line (ElevenLabs Stability `0.45–0.55`, Style `0.35`). Spell tricky words phonetically (`General So's`, `bow` for bao).
- **Music Ducking & Hard Silence:** Run background beat low under dialogue (sidechain ducked), and **hard-cut music to 0% volume 0.2 seconds before every punchline or Mom interruption**.
- **Signature SFX Palette:** Wet sponge slap, crisp mechanical kitchen timer tick/ring, Vine Boom (Grandpa stares / Mom guilt-trip), sharp 1kHz censor bleep (over peak swear words), real crisp 1s wet tea slurp (replace robotic SFX), Windows XP shutdown sound (when Leo's brain breaks).
- **HUD & Captions:** Pin compact RPG HUD to top corners (`ESSAY: 642/650`, `MOM AGGRO`, `YALE ODDS`). Color-code lower-middle captions (White = Leo, Yellow = Mom, Red = Yelling/Bleep).

---

## 5. APPROVED EPISODE 2 SCRIPT: "THE TEN-MINUTE TIMER" (45 SECONDS)
- **Engine:** Mirrored Fairness Comedy + Mom Guilt Loop.
- **Core Prop:** Red plastic kitchen timer + wet yellow sponge.
- **Leo's Active Decision:** Enforces the exact timer boundary instead of arguing.

| Time | Visual Action (Blocky 3D — Must Read on Mute) | Dialogue & SFX |
| :--- | :--- | :--- |
| **0:00–0:01.5** | **Extreme close-up, Laptop Screen** in Booth Four: `YALE ESSAY: 642/650 WORDS` with blinking cursor. **BAM**—a dripping yellow sponge slaps down right next to the trackpad, splashing droplets. | **SFX:** Loud wet *SLAP!* (No music yet). |
| **0:01.5–0:03.0** | **Whip-pan up to Mom** (red apron) towering over Booth Four, dead-eyed. | **MOM** *(flat, sharp)*: "Dishes. Now." **SFX:** Vine Boom. |
| **0:03.0–0:05.5** | **Tight close-up, Leo's hands.** Leo doesn't flinch. He grabs a red plastic kitchen timer, twists it aggressively to `10:00`, and slams it between the sponge and laptop. | **LEO** *(calm, firm)*: "Ten minutes. Eight words left." **SFX:** Crisp mechanical timer twist, steady *tick-tick-tick*. |
| **0:05.5–0:10.5** | **Wide shot:** Mom nods and walks behind the counter. **Hard jump-cut:** Timer reads `09:15` (45s passed). Leo types two words. Mom's head pops straight up from behind the booth divider next to his ear. | **MOM** *(sharp, instant)*: "So… you're not doing the dishes?" **SFX:** Cartoon *POP!* + Vine Boom (Audio cuts dead). **HUD:** `ESSAY: 644/650` / `MOM AGGRO: 60%`. |
| **0:10.5–0:19.0** | **Two-shot:** Leo silently points down at `09:10`. Mom puts hands on hips, eyes narrowing. **Cut to Grandpa** at the next booth slowly raising his teacup to hide his face. | **MOM** *(rapid-fire, rising pitch)*: "Am I annoying? Be honest. I work twelve hours, I ask one tiny thing—and you set a timer on your own mother?" **SFX:** Soap-opera violin swell + loud, crisp wet tea slurp from Grandpa. **HUD:** `⚠️ GUILT TRIP ACTIVE`. |
| **0:19.0–0:26.0** | **REHOOK + LEO'S DECISION:** Close-up on Leo. Instead of folding or arguing, he calmly turns the red timer *around* so it faces Mom, taps `08:55`, and starts typing furiously. | **LEO** *(deadpan, unbothered)*: "Eight minutes fifty-five. Then I'm all yours." **SFX:** Music cuts; rapid confident keyboard clacks. **HUD:** `BOUNDARY SET`. |
| **0:26.0–0:34.0** | **Fast Montage:** Screen flashes `650/650 WORDS — SAVED`. Leo shuts laptop, grabs the yellow sponge, and speedruns a giant tower of white plates at the kitchen sink at 2x speed, soap bubbles flying. | **SFX:** Laptop *CLICK*, high-tempo arcade beat, rapid scrubbing & water splashes. **HUD:** `DISHES: 40/40`. |
| **0:34.0–0:39.0** | **Medium shot, Booth Four.** Leo walks back, drops the clean sponge next to the red timer right as it hits `00:00` and rings. He sits down under the Yale pennant smiling. | **SFX:** *BRRRRING!* (Timer rings) + video-game victory chime. **HUD:** `ESSAY: DONE` / `DISHES: DONE`. |
| **0:39.0–0:45.0** | **MIRRORED PAYOFF:** Mom pokes out of the kitchen door holding a black trash bag. Without arguing, she leans over, twists the **exact same red timer** back to `10:00`, and sets it squarely on his closed laptop. Slow zoom on Leo's dead-eyed face. | **MOM** *(calm, victorious)*: "Trash. Ten minutes." **SFX:** Hard record scratch (music dead), timer *tick-tick-tick*, Windows XP Shutdown sound. **HUD:** `NEW QUEST: TRASH` / `YALE ODDS: 0.4%`. |

---

## 6. TESTING & ITERATION PROTOCOL
1. **A/B Test Openings Only (Hold `0:04–0:45` Constant):** If testing hooks across platforms or reposts, vary ONLY the first 3 seconds:
   - *Option A (Primary):* Dripping sponge slaps onto `642/650 WORDS` laptop screen.
   - *Option B:* Extreme close-up of Leo twisting the timer to `10:00` while Mom's shadow looms (`"I have ten minutes to beat my mom to Yale."`).
   - *Option C:* Grandpa silently sliding his teacup away and shaking his head no right before Mom enters with the sponge.
2. **Track Metrics Cleanly:** Log 24-hour, 7-day, and 30-day snapshots separately (`Stayed to Watch %`, `3s retention`, `Avg % Viewed`, and `Views`). Never infer retention from raw view counts.
3. **Future Episode Pipeline (Refactor to Same 35–45s Prop Rules):**
   - **Ep. 3 ("The Crab Rangoon Manifesto"):** Writer's block -> steps out back -> gets geeked -> writes Yale essay claiming he *is* a Crab Rangoon -> wakes up sober to Mom reading it. *(Core Prop: The leftover Crab Rangoon & glowing Google Doc title).*
   - **Ep. 4 ("Projectile Motion"):** AP Physics studying -> screaming baby in Booth Two -> angry customers -> Leo calmly tests projectile motion by punting the blocky baby to the sun -> 5-star Yelp applause + police sirens outside. *(Core Prop: AP Physics Projectile Motion textbook diagram).*
```[cite: 2, 4, 5, 6, 7, 8, 10]

Want me to also generate a quick **JSON/manifest skeleton** for Episode 2's 9 fast-cut clips (`00:00` to `00:45`) so Claude can plug the exact clip durations, prompt strings, and SFX timestamps straight into your compositing script?
</pasted_content id="279b">
