"""Build config/part1..4.json + keyframes.json for Corner Booth to Yale (story v2)."""
import json, math, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
CFG = ROOT / "config"
S = "Stylized low-poly 3D animation, "
HE = "the young adult character in a blue jacket and white shirt with black hair"
WPS = 2.8


def sfx(*pairs):
    return [{"file": f + ".wav", "at": at} for f, at in pairs]


def clip(cid, dur, vo, shots, hud, sfx_list, fx=0.5):
    """shots: list of (prompt, init)."""
    c = {"id": cid, "dur": dur, "voiceover": vo, "sfx": sfx_list, "hud": hud,
         "vertical_focus_x": fx, "video_prompt": shots[0][0]}
    if len(shots) > 1:
        c["alt_prompts"] = [p for p, _ in shots[1:]]
        c["alt_inits"] = [i for _, i in shots[1:]]
    c["init"] = shots[0][1]
    return c


# ------------------------------------------------------------------ PART 1
P1 = [
    {"id": "p1_c1", "dur": 6.5,
     "source": {"path": "assets/reference/clip1_reference.mp4", "trim": [0.0, 6.9]},
     "video_prompt": "Stylized low-poly 3D animation, close-up of a young adult character taping a crisp navy blue triangular wall banner above a red vinyl corner booth inside a glowing Chinese restaurant with red lanterns",
     "voiceover": "Everyone's got a dream school. Mine is Yale. And this corner booth is where I'm building my ticket in.",
     "sfx": sfx(("inspiring_chime", 0.2)),
     "hud": {"quest_text": "MAIN QUEST: GET INTO YALE", "quest_percent": 5, "stamina_percent": 100},
     "vertical_focus_x": 0.4},
    {"id": "p1_c2a", "dur": 4.5,
     "video_prompt": "Stylized low-poly 3D animation, medium shot of a young adult character setting a backpack down and sitting in a red vinyl corner booth of a cozy Chinese restaurant with glowing red lanterns, opening a laptop with blue stickers next to tea cups",
     "voiceover": "Three-thirty PM. Backpack drops. Laptop opens.",
     "sfx": sfx(("backpack_thud", 0.9), ("laptop_startup", 2.4)),
     "hud": {"stamina_percent": 100, "objective": "SIDE QUEST: CALC PROBLEM SET"},
     "vertical_focus_x": 0.33, "init": "ref_face"},
    {"id": "p1_c2b", "dur": 4.0,
     "video_prompt": "Stylized low-poly 3D animation, close-up of a young adult character in a red vinyl corner booth stacking thick hardcover notebooks next to soy sauce packets and a glowing laptop, focused expression under warm lantern light",
     "voiceover": "Calc first. Locked in.",
     "sfx": sfx(("page_flip", 0.3)),
     "hud": {"stamina_percent": 95, "popup": "+30 INT", "popup_at": 1.2},
     "vertical_focus_x": 0.33, "init": "p1_c2a"},
    clip("p1_c3", 8.5,
         "Then the door chimes. Table four wants menus. Table six wants more tea. My equations want me back.",
         [(S + f"view toward the glass front door as two customers walk in, the bell above swings, {HE} slides out of the booth in the foreground and hurries over holding menus, warm red lantern light", "kf_front_door"),
          (S + f"medium shot, {HE} pours hot tea from a white teapot into cups for two seated customers at a wooden table, steam rising, he nods politely and glances back over his shoulder, red lanterns glowing", "kf_table_serving"),
          (S + "close-up insert of an abandoned open notebook on the booth table, a pencil rolls slowly across a half-finished page beside soy sauce packets and a laptop, steam from a teacup drifting, slow push-in, warm lantern light", "kf_booth_notebook_closeup")],
         {"objective": "SIDE QUEST: SERVE TABLE 4", "orders": 2, "stamina_percent": 92},
         sfx(("door_chime", 0.3), ("whoosh", 3.0), ("page_flip", 6.2)), 0.45),
    clip("p1_c4", 7.0,
         "Sit down. Solve one line. Stand up. Sit down. Solve one line. Stand up.",
         [(S + f"{HE} drops into the red vinyl booth, scribbles one fast line in a notebook beside the laptop, then looks up to the right and springs back out of the seat, quick comedic timing, warm red lanterns", "p1_c2a"),
          (S + f"{HE} stands behind the front counter, presses keys on the cash register, the drawer slides open, he hands a white paper takeout bag to a smiling customer and waves, warm lantern light", "kf_register_counter")],
         {"objective": "SIDE QUEST: RING UP TAKEOUT", "orders": 3, "quest_percent": 7, "stamina_percent": 85,
          "popup": "+5 XP", "popup_at": 5.6},
         sfx(("whoosh", 0.4), ("whoosh", 2.4), ("cash_register_ding", 5.4)), 0.4),
    clip("p1_c5", 8.0,
         "Every interruption eats ten minutes. Homework's at forty percent. And the clock keeps ticking toward Friday at six.",
         [(S + "close-up insert of a round wall clock between glowing red lanterns, the minute hand sweeps steadily forward, lanterns sway gently, slow push-in, warm light, ominous mood", "kf_wall_clock"),
          (S + "close-up of hands at the booth table erasing a line in a notebook, then the pencil taps nervously against the page, soy sauce packets and a laptop nearby, shallow depth of field, warm lantern light", "kf_booth_notebook_closeup")],
         {"objective": "CALC SET: 40%", "orders": 3, "stamina_percent": 78},
         sfx(("heartbeat", 0.5), ("page_flip", 4.6)), 0.5),
    clip("p1_c6", 7.5,
         "Dad's already prepping in the kitchen. He doesn't say it, but I know what six o'clock means.",
         [(S + "an older man in a white apron tosses vegetables in a wok, bright flames burst up, he wipes his brow and glances at the clock on the wall, steam and orange glow fill the kitchen, slow push-in", "kf_kitchen_wok"),
          (S + f"at the kitchen pass window, {HE} stacks clean plates beside the heat lamps, an older man cooking at a wok behind him nods without speaking, steam drifting, warm light", "kf_kitchen_pass")],
         {"stamina_percent": 75},
         sfx(("whoosh", 0.6)), 0.5),
    clip("p1_c7", 4.5,
         "So I race to finish one more problem.",
         [(S + f"{HE} hunches over the laptop in the red vinyl booth and types furiously, eyes darting between the screen and a notebook, quick push-in on his determined face, warm red lanterns", "p1_c2b")],
         {"stamina_percent": 72, "popup": "+20 INT", "popup_at": 2.8},
         sfx(("keyboard_typing", 0.3)), 0.35),
    clip("p1_c8", 7.5,
         "Six o'clock. Door chime. Then another. And another. Boss wave incoming.",
         [(S + "view toward the glass front door as a steady stream of customers pours into the restaurant, the bell above swings hard, coats and chatter, red lanterns swaying, camera slowly pulls back", "kf_front_door"),
          (S + f"{HE} in the red vinyl booth looks up from the laptop with wide eyes, slowly closes the laptop lid and swallows hard, background crowd moving past, warm lantern light dims slightly, slow push-in", "p1_c2b")],
         {"orders": 12, "stamina_percent": 70, "alert_banner": "BOSS WAVE INCOMING: FRIDAY RUSH", "alert_at": 4.6},
         sfx(("door_chime", 0.3), ("door_chime", 1.6), ("door_chime", 2.6), ("boss_wave_music", 4.4)), 0.4),
]

# ------------------------------------------------------------------ PART 2
P2 = [
    clip("p2_c1", 7.0,
         "Part two. Friday, six-oh-five. Every table full. Twelve open orders. My books? Still at the booth.",
         [(S + f"wide shot of a packed Chinese restaurant dining room, every table full of chatting customers, {HE} weaves between tables carrying a round tray of steaming bowls, red lanterns glowing, camera tracks alongside", "kf_dining_rush"),
          (S + "an empty red vinyl corner booth with a closed laptop, a stack of notebooks and a backpack, customers rushing past in the blurred foreground, the navy blue triangular wall banner on the wooden pillar above, slow push-in", "kf_booth_abandoned")],
         {"quest_text": "MAIN QUEST: GET INTO YALE", "quest_percent": 10, "stamina_percent": 70,
          "objective": "BOSS WAVE: FRIDAY RUSH", "orders": 12, "alert_banner": "WAVE 1", "alert_at": 0.4},
         sfx(("boss_wave_music", 0.0), ("door_chime", 2.0)), 0.45),
    clip("p2_c2", 7.5,
         "Table two: dumplings. Table five: two noodle soups. Table nine just wants to know where their dumplings are.",
         [(S + f"{HE} sets two steaming bowls of noodle soup on a wooden table in front of seated customers, smiles quickly, then spins away with the empty tray, red lanterns, busy background", "kf_table_serving"),
          (S + "at the steel kitchen pass window, hands slap a new paper order ticket onto the crowded ticket rail, plates of dumplings slide under the heat lamps, an older man cooking at a wok behind in a burst of flame", "kf_kitchen_pass")],
         {"objective": "SIDE QUEST: FIND TABLE 9'S DUMPLINGS", "orders": 14, "stamina_percent": 62,
          "popup": "+10 XP", "popup_at": 2.4},
         sfx(("whoosh", 2.8), ("cash_register_ding", 5.6)), 0.45),
    clip("p2_c3", 7.5,
         "In the kitchen, Dad's wok never stops. Mom runs the register and three phone orders at once.",
         [(S + "close-up of an older man cooking at a wok, he flips noodles high into the air as tall flames roar, sweat on his brow, steam and orange glow, fast energetic motion", "kf_kitchen_wok"),
          (S + "a middle-aged woman in an apron at the front counter cradles a phone on her shoulder while bagging takeout boxes and tapping the cash register, a line of customers waiting, warm lantern light", "kf_mom_register")],
         {"orders": 17, "stamina_percent": 55},
         sfx(("whoosh", 0.5), ("cash_register_ding", 5.2)), 0.5),
    clip("p2_c4", 7.0,
         "Stamina's draining. My feet hurt. And somewhere in my backpack, a problem set is due Monday.",
         [(S + f"{HE} carries a tall stack of dirty plates through the crowded dining room, stumbles slightly, catches his balance and blows hair off his forehead, customers chatting around him, red lanterns", "kf_dining_rush"),
          (S + f"{HE} leans both hands on the steel kitchen pass counter, head dropping, exhales slowly for a moment of exhaustion, heat lamps glowing, kitchen steam behind him", "kf_kitchen_pass")],
         {"orders": 19, "stamina_percent": 35, "stamina_warning": True},
         sfx(("low_stamina_beep", 1.6), ("low_stamina_beep", 4.2)), 0.45),
    clip("p2_c5", 8.0,
         "Then, a gap. Ten seconds. Worksheet out of my pocket. Problem seven, right on the kitchen counter.",
         [(S + f"at the kitchen pass, {HE} glances left and right, quickly pulls a folded sheet of paper from his jacket pocket, flattens it on the steel counter and starts writing with a pen, heat lamps glowing", "kf_pass_scribble"),
          (S + "close-up of hands scribbling fast on a folded sheet of paper on a steel kitchen counter, the pen racing, steam drifting past, plates under heat lamps in the background, shallow depth of field", "p2_c5")],
         {"objective": "BONUS: SOLVE #7 IN 10 SEC", "orders": 19, "stamina_percent": 33, "stamina_warning": True},
         sfx(("heartbeat", 0.3), ("page_flip", 2.4)), 0.5),
    clip("p2_c6", 6.0,
         "Solved. Best ten seconds of my whole night.",
         [(S + f"{HE} at the kitchen pass finishes writing, pumps a fist with a huge grin, then a plate of steaming dumplings slides onto the counter and he grabs it and spins toward the dining room", "kf_pass_scribble"),
          (S + f"{HE} carries a plate of steaming dumplings through the dining room with a proud grin, slipping between tables, warm red lanterns, camera tracking", "kf_dining_rush")],
         {"objective": "BONUS COMPLETE", "popup": "+50 INT", "popup_at": 0.9, "quest_percent": 12},
         sfx(("level_up_cut_short", 0.8)), 0.5),
    clip("p2_c7", 6.5,
         "Then the door chimes again. A party of twelve. Mom just looks at me.",
         [(S + "view toward the glass front door as a large group of customers crowds in, the bell above swings, people laughing and pointing at tables, red lanterns, camera slowly pushes in", "kf_front_door"),
          (S + "a middle-aged woman in an apron at the front counter looks up from the register toward the camera with a calm knowing look, then gives a small firm nod, warm lantern light, slow push-in", "kf_mom_register")],
         {"orders": 26, "stamina_percent": 28, "stamina_warning": True},
         sfx(("door_chime", 0.3)), 0.5),
    clip("p2_c8", 8.0,
         "Worksheet folded. Books stay closed. Wave two. And my application essay? Due in nine days.",
         [(S + f"close-up as {HE} folds a sheet of paper and tucks it into his jacket pocket, takes a deep breath, then grabs two loaded trays from the steel kitchen pass, heat lamps glowing", "kf_pass_scribble"),
          (S + f"wide shot of the packed dining room, {HE} pushes into the crowd balancing two trays of steaming food, customers waving him over from every table, red lanterns swaying, camera pulls back", "kf_dining_rush")],
         {"orders": 26, "stamina_percent": 22, "stamina_warning": True,
          "alert_banner": "WAVE 2: PARTY OF 12  |  ESSAY DUE: 9 DAYS", "alert_at": 3.8},
         sfx(("whoosh", 2.6), ("boss_wave_music", 3.6)), 0.5),
]

# ------------------------------------------------------------------ PART 3
P3 = [
    clip("p3_c1", 6.5,
         "Part three. Eleven PM. Doors locked. Floors sticky. Stamina: basically zero.",
         [(S + f"wide shot of a closed Chinese restaurant at night, chairs upside down on the tables, {HE} slowly mops the floor alone, dim red lanterns, quiet and empty, slow push-in", "kf_night_cleanup"),
          (S + f"{HE} lifts a chair onto a table in the dark empty dining room, then stretches his aching back and yawns, dim red lanterns glowing softly", "kf_night_cleanup")],
         {"quest_text": "MAIN QUEST: GET INTO YALE", "quest_percent": 15, "stamina_percent": 8,
          "stamina_warning": True, "objective": "SIDE QUEST: CLOSE UP SHOP", "orders": 0},
         sfx(("low_stamina_beep", 2.2)), 0.5),
    clip("p3_c2", 7.5,
         "This is usually where I'd quit. But the booth's still there. And so are my books.",
         [(S + f"{HE} leans the mop against a table in the dark empty restaurant and looks across the room toward the corner booth, tired but thoughtful, dim lantern light, slow push-in on his face", "kf_night_cleanup"),
          (S + f"night, {HE} slides into the red vinyl corner booth, opens the laptop, its cool blue glow lighting his tired face, notebooks stacked beside him, dim red lanterns above", "kf_night_booth")],
         {"objective": "", "stamina_percent": 10, "stamina_warning": True},
         sfx(("laptop_startup", 4.6)), 0.5),
    clip("p3_c3", 6.5,
         "Problem set first. My eyes keep closing. My pencil keeps going.",
         [(S + f"night, {HE} in the booth nods off over his notebook, jerks awake, shakes his head and keeps writing, cool laptop glow on his face, dim red lanterns, gentle comedic timing", "kf_night_booth"),
          (S + "night, close-up of a hand writing steadily in a notebook on the booth table, soft cool laptop glow and dim warm lantern light, pencil moving line after line, shallow depth of field", "kf_booth_notebook_closeup")],
         {"objective": "CALC SET: 100%", "quest_percent": 25, "stamina_percent": 10, "stamina_warning": True, "popup": "+40 INT", "popup_at": 5.0},
         sfx(("page_flip", 0.6), ("page_flip", 4.4)), 0.5),
    clip("p3_c4", 7.0,
         "Then the real boss. My essay. Six hundred fifty words. Blank page. Blinking cursor.",
         [(S + f"night, very slow push-in on {HE} staring at the laptop, the blank white screen glow on his face, he leans back and rubs his eyes, dim red lanterns behind, tense quiet mood", "kf_night_booth"),
          (S + f"night, over-the-shoulder shot of {HE} at the laptop showing a bright blank white page, his fingers hover over the keys without typing, dim red lanterns, slow push-in", "kf_night_booth")],
         {"alert_banner": "BOSS: THE PERSONAL ESSAY", "alert_at": 1.0, "stamina_percent": 10, "stamina_warning": True},
         sfx(("heartbeat", 0.9)), 0.5),
    clip("p3_c5", 8.0,
         "Mom slides over a plate of dumplings. Dad sits down across from me. Nobody says anything for a while.",
         [(S + "night, a middle-aged woman in an apron quietly sets a plate of steaming dumplings beside the laptop in the booth, an older man sits down across the table, warm lantern light swells, gentle mood", "kf_night_family_booth"),
          (S + "night, close-up of a plate of steaming dumplings on the booth table, chopsticks lifting one, soft warm lantern light and cool laptop glow, steam curling, slow push-in", "kf_night_family_booth")],
         {"stamina_percent": 100, "stamina_warning": False, "popup": "+100 HP", "popup_at": 2.6},
         sfx(("level_up_cut_short", 2.5)), 0.5),
    clip("p3_c6", 6.5,
         "Then Dad says, write about this. The rushes. The booth. Us.",
         [(S + "night, an older man in a white apron sitting in the red booth gestures slowly around the empty restaurant and smiles softly, dim red lanterns, warm emotional mood, slow push-in on his face", "kf_night_family_booth"),
          (S + f"night, {HE} in the booth looks around the quiet empty restaurant, then down at the laptop, a slow realization spreading across his face into a small smile, warm lantern light", "kf_night_booth")],
         {"objective": "NEW IDEA UNLOCKED", "popup": "+1 IDEA", "popup_at": 5.0},
         sfx(("inspiring_chime", 4.6)), 0.5),
    clip("p3_c7", 7.5,
         "So I did. Every order I ran. Every problem I solved between tables. It finally sounded like me.",
         [(S + f"night, {HE} types fast and steadily on the laptop in the booth, a confident small smile, empty plate of dumplings beside him, dim red lanterns, camera slowly orbits", "kf_night_booth"),
          (S + "night, close-up of a round wall clock between dim red lanterns, the hands sweep quickly forward through the late hours, soft glow, time-lapse feel", "kf_wall_clock")],
         {"quest_percent": 60, "popup": "+500 XP", "popup_at": 6.2},
         sfx(("keyboard_typing", 0.2)), 0.5),
    clip("p3_c8", 7.5,
         "January first. Eleven fifty-eight PM. Finger on the button. Submitted. Now... we wait.",
         [(S + f"night, close-up of {HE}'s hand hovering over the laptop trackpad, then pressing it firmly, cool screen glow on his fingers, dim red lanterns blurred behind", "kf_night_booth"),
          (S + f"night, {HE} leans back in the red vinyl booth and exhales, staring at the glowing laptop, the lanterns dim one by one around him, slow pull-back to a wide shot of the empty restaurant", "p3_c8")],
         {"quest_percent": 80, "alert_banner": "APPLICATION SUBMITTED: AWAITING RESULTS", "alert_at": 4.2},
         sfx(("mouse_click", 3.3), ("quest_complete_fanfare", 3.5), ("heartbeat", 5.8)), 0.5),
]

# ------------------------------------------------------------------ PART 4
P4 = [
    clip("p4_c1", 6.5,
         "Part four. March. Decisions drop at seven PM. On a Friday. During the rush.",
         [(S + "close-up of a round wall clock between glowing red lanterns, the minute hand ticks toward the top of the hour, lanterns sway, tense slow push-in", "kf_wall_clock"),
          (S + f"wide shot of a packed Chinese restaurant dining room, every table full, {HE} hurries between tables with a tray, red lanterns glowing, camera tracks alongside", "kf_dining_rush")],
         {"quest_text": "MAIN QUEST: GET INTO YALE", "quest_percent": 90, "stamina_percent": 80,
          "orders": 15, "alert_banner": "DECISION RELEASE: 7:00 PM", "alert_at": 2.0},
         sfx(("heartbeat", 0.4), ("door_chime", 3.8)), 0.5),
    clip("p4_c2", 7.0,
         "So I do what I always do. Serve. Refill. Ring up. Check the clock. Serve again.",
         [(S + f"{HE} sets steaming bowls on a wooden table for seated customers, refills their tea, smiles, then glances anxiously over his shoulder, red lanterns, quick motion", "kf_table_serving"),
          (S + f"{HE} behind the front counter rings up a customer on the cash register, hands over a takeout bag, then glances up at the wall nervously, warm lantern light", "kf_register_counter")],
         {"objective": "SIDE QUEST: SURVIVE UNTIL 7:00", "orders": 11, "stamina_percent": 70},
         sfx(("whoosh", 1.6), ("cash_register_ding", 4.6)), 0.45),
    clip("p4_c3", 6.5,
         "Six fifty-nine. Mom takes the tray right out of my hands. Go.",
         [(S + f"in the busy dining room, a middle-aged woman in an apron steps in front of {HE}, takes the loaded tray out of his hands and points firmly toward the corner booth, warm lantern light", "kf_dining_rush"),
          (S + f"{HE} rushes through the crowded dining room toward the red vinyl corner booth, customers turning to watch, red lanterns swaying, camera tracking behind him", "kf_dining_rush")],
         {"objective": "", "orders": 11},
         sfx(("whoosh", 4.4)), 0.5),
    clip("p4_c4", 7.5,
         "By the time I sit down, the whole restaurant is around this booth. Dad didn't even turn off the wok.",
         [(S + f"{HE} sits at the laptop in the red vinyl booth as family and customers crowd in behind him, leaning over his shoulders, the navy blue triangular wall banner on the wooden pillar, slow push-in", "kf_family_crowd_booth"),
          (S + "an older man cooking at a wok sets down his spatula mid-flame, wipes his hands on his apron and hurries out of the kitchen toward the dining room, flames still flickering behind him", "kf_kitchen_wok")],
         {"orders": 11, "stamina_percent": 70},
         sfx(("whoosh", 4.0)), 0.45),
    clip("p4_c5", 6.0,
         "Portal open. Mouse on the button. Heartbeat: maximum.",
         [(S + f"close-up of {HE}'s hand on the laptop trackpad, trembling slightly, family and customers blurred behind leaning in, cool screen glow, very slow push-in", "kf_family_crowd_booth"),
          (S + f"extreme close-up of {HE}'s face lit by the laptop, swallowing hard, eyes wide, crowd silhouettes leaning in behind, warm lanterns blurred, slow push-in", "kf_family_crowd_booth")],
         {"stamina_percent": 70, "stamina_warning": False},
         sfx(("heartbeat", 0.2), ("mouse_click", 4.4)), 0.4),
    clip("p4_c6", 6.0,
         "It says congratulations. I got into Yale.",
         [(S + f"{HE} stares at the laptop and freezes, eyes widening, mouth slowly opening in disbelief, the people behind him leaning closer, warm lantern light, slow push-in", "kf_family_crowd_booth"),
          (S + f"{HE} slowly turns from the laptop to face the crowd behind him with a trembling, growing smile, family and customers gasping, warm red lanterns", "p4_c6")],
         {"quest_percent": 100, "alert_banner": "QUEST COMPLETE: ACCEPTED", "alert_at": 3.0},
         sfx(("quest_complete_fanfare", 2.8)), 0.4),
    clip("p4_c7", 6.5,
         "And the restaurant goes absolutely insane. Customers I've served for years are cheering.",
         [(S + f"wide shot, the whole restaurant erupts, {HE} stands up in the booth with both arms raised, family and customers cheering and throwing napkins in the air, red lanterns swinging", "kf_celebration"),
          (S + f"a middle-aged woman in an apron pulls {HE} into a tight hug as customers clap and cheer around them, napkins falling through the air, warm lantern light", "kf_celebration")],
         {"popup": "+10000 XP", "popup_at": 1.0},
         sfx(("crowd_cheer", 0.2), ("level_up_cut_short", 0.9)), 0.5),
    clip("p4_c8", 6.5,
         "Mom's crying. Dad's pretending he isn't. And table nine finally got their dumplings.",
         [(S + "an older man in a white apron stands at the edge of the cheering crowd, turns away and wipes his eyes with a kitchen towel, smiling proudly, warm red lanterns", "kf_celebration"),
          (S + f"{HE} sets a plate of steaming dumplings on a wooden table, the seated customers laugh and applaud, he takes a playful bow, red lanterns glowing", "kf_table_serving")],
         {"objective": "SIDE QUEST: TABLE 9'S DUMPLINGS - DONE", "orders": 0, "popup": "+1 HAPPY TABLE", "popup_at": 5.2},
         sfx(("crowd_cheer", 4.6)), 0.5),
    clip("p4_c9", 6.5,
         "From a corner booth to New Haven. Next quest: loading.",
         [(S + f"{HE} presses the navy blue triangular wall banner flat against the dark wood pillar above the red booth, then turns toward the camera with a quiet proud smile, warm red lanterns glowing", "ref_frame"),
          (S + "slow pull-back to a wide shot of the whole restaurant celebrating, red lanterns glowing, customers and family raising teacups around the corner booth, warm golden light", "kf_celebration")],
         {"alert_banner": "NEXT QUEST: LOADING...", "alert_at": 3.4, "objective": ""},
         sfx(("inspiring_chime", 0.3), ("level_up_cut_short", 3.4)), 0.4),
]

TITLES = {1: "The Daily Juggle", 2: "Boss Wave: Friday Rush", 3: "After Close", 4: "Decision Day"}

KEYFRAMES = [
    ("kf_front_door", "ref_wide", "Same character and same low-poly art style, same warm red lantern lighting. New camera angle inside the same Chinese restaurant looking toward the glass front entrance door with a small brass bell above it; two customers in coats are stepping in from the evening street. He stands in the left foreground in his blue jacket and white shirt, turning toward the door. Wide shot, red lanterns, dark wood, red vinyl booths along the wall."),
    ("kf_table_serving", "ref_frame", "Same character and same low-poly art style, same warm red lantern lighting. He now stands beside a square wooden dining table in the restaurant, holding a round tray with two steaming bowls, smiling at two seated customers. Medium-wide shot of the dining room, red lanterns overhead, dark wood paneling, red vinyl booths in the background."),
    ("kf_register_counter", "ref_frame", "Same character and same low-poly art style, same warm red lantern lighting. He now stands behind the restaurant's wooden front counter next to a cash register, handing a white paper takeout bag across the counter to a customer. Medium shot, red lanterns and a lucky cat figurine on the counter, warm light."),
    ("kf_booth_notebook_closeup", "ref_face", "Same art style and warm red lantern lighting. Close-up, slightly overhead view of the red vinyl booth table: an open spiral notebook with pencil scribbles of math (no readable text), a yellow pencil, a pile of soy sauce packets, a white teacup with steam, and the corner of an open laptop. His blue jacket sleeve and hand rest at the edge of the frame. Shallow depth of field."),
    ("kf_wall_clock", "ref_wide", "Same art style and warm lighting. Close-up insert of a simple round wall clock with plain tick marks and no numbers, hands near six o'clock, mounted on the dark wood wall of the same Chinese restaurant between two glowing red paper lanterns. No people. Shallow depth of field."),
    ("kf_kitchen_wok", "ref_wide", "Same low-poly art style and same restaurant. Now inside the restaurant's busy kitchen: an older man in a white apron cooking at a large wok on a gas burner, bright orange flames rising, steam, stainless steel counters, hanging ladles, warm orange light. Medium shot. The young man is not in this frame."),
    ("kf_kitchen_pass", "ref_frame", "Same character and same low-poly art style. He now stands at the kitchen pass window of the restaurant: a stainless steel counter with plates of steaming dumplings under glowing heat lamps and a rail of blank paper order tickets above. Through the window behind him, an older man in a white apron cooks at a wok with flames. Medium shot, warm light."),
    ("kf_dining_rush", "ref_wide", "Same character and same low-poly art style, same warm red lantern lighting. Wide shot of the restaurant dining room completely packed: every table full of chatting customers, steaming dishes everywhere. He is in the middle of the room in his blue jacket and white shirt, carrying a round tray of steaming bowls between the tables. Red lanterns overhead, busy and lively."),
    ("kf_booth_abandoned", "ref_wide", "Same art style and warm red lantern lighting. The red vinyl corner booth is now empty: a closed laptop, a neat stack of notebooks and a backpack sit on the table, a navy blue triangular wall banner taped on the dark wood pillar above. Busy customers pass in the softly blurred foreground. No main character in frame."),
    ("kf_mom_register", "ref_wide", "Same low-poly art style and same restaurant, warm red lantern lighting. A middle-aged woman in a red apron with her hair in a bun stands behind the wooden front counter at the cash register, a phone tucked between her ear and shoulder, packing takeout boxes into a paper bag. A short line of customers waits. Medium shot."),
    ("kf_pass_scribble", "kf_kitchen_pass", "Same character, same kitchen pass, same art style and lighting. He now leans over the stainless steel counter, writing quickly with a pen on a folded sheet of paper flattened on the counter, glancing sideways. Plates under the heat lamps beside him. Closer medium shot."),
    ("kf_night_cleanup", "ref_wide", "Same character and same low-poly art style, same restaurant but late at night after closing: chairs turned upside down on the tables, most lights off, only a few red lanterns glowing dimly. He stands alone in the middle of the dining room holding a mop, tired posture. Wide shot, quiet, moody blue and red light."),
    ("kf_night_booth", "ref_face", "Same character and same low-poly art style. Late at night, he now sits in the red vinyl corner booth facing the camera, an open laptop in front of him casting cool blue light on his tired face, notebooks stacked beside it. The restaurant behind is dark and empty with chairs on tables, a few dim red lanterns. The navy blue triangular wall banner on the wood pillar behind him. Medium shot."),
    ("kf_night_family_booth", "kf_night_booth", "Same scene, same character, same night lighting. A middle-aged woman in a red apron now stands beside the booth setting down a plate of steaming dumplings, and an older man in a white apron sits across the table from him, both smiling gently. Medium-wide shot, warm lantern glow mixing with cool laptop light."),
    ("kf_family_crowd_booth", "ref_face", "Same character and same low-poly art style, same warm red lantern lighting, evening. He sits in the red vinyl corner booth facing the camera with an open laptop, and a crowd gathers tightly behind and around the booth leaning in to look at the screen: a middle-aged woman in a red apron, an older man in a white apron, and several customers. The navy blue triangular wall banner on the wood pillar. Medium shot, tense."),
    ("kf_celebration", "kf_family_crowd_booth", "Same scene, same characters and lighting. Now everyone is celebrating: he stands in the booth with both arms raised, mouth open in a joyful shout, the middle-aged woman in the red apron and customers cheering with arms up, napkins flying through the air. Wide shot of the dining room, red lanterns swinging."),
]


def spoken(vo):
    return len(re.findall(r"[A-Za-z0-9']+", vo)) / WPS


def build():
    parts = {1: P1, 2: P2, 3: P3, 4: P4}
    lengths = {}
    for n, clips in parts.items():
        t = 0.0
        out = []
        for c in clips:
            c = dict(c)
            dur = c.pop("dur")
            need = spoken(c["voiceover"]) + 0.4
            if dur < need and not c.get("source"):
                dur = math.ceil(need * 2) / 2
            a, b = t, t + dur
            c = {"id": c["id"], "time_range": f"{a:g}-{b:g}s", **{k: v for k, v in c.items() if k != "id"}}
            # tidy hud: drop empty objective strings unless used to clear
            out.append(c)
            t = b
        lengths[n] = t
        ep = {"episode": n, "title": TITLES[n], "style_prefix": "Stylized low-poly 3D animation,",
              "continuity_suffix": "warm glowing red lanterns, dark wood paneling, red vinyl booths, cozy family Chinese restaurant, soft cinematic depth of field",
              "music_bed": "bgm_lofi.wav", "clips": out}
        (CFG / f"part{n}.json").write_text(json.dumps(ep, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    # keyframes
    used = {}
    for n, clips in parts.items():
        for c in clips:
            for i in [c.get("init")] + c.get("alt_inits", []):
                if i and i.startswith("kf_"):
                    used.setdefault(i, [])
                    if c["id"] not in used[i]:
                        used[i].append(c["id"])
    kfs = [{"name": nm, "source": src, "instruction": ins, "used_by": used.get(nm, [])} for nm, src, ins in KEYFRAMES]
    (CFG / "keyframes.json").write_text(json.dumps({"keyframes": kfs}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("lengths", lengths)
    return lengths


if __name__ == "__main__":
    build()


