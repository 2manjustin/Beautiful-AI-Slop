"""mk_ep12.py -> config/ep12.json. Since 2026-12-28 without the biology cards (rewrite approved by the user; before: mk_ep12_cards.py). Words, captions and HUD are the user's, word for word (script of 2026-12-25, opening of his file of 2026-12-26, ending of his sheet of 2026-12-26 evening with the 1.5 s relief)."""
import mkkit as Z; from mkkit import sx, hud
TITLE = "Snow Day? Open."; HEADLINE = ""      # the window sign says it already; one title is enough
LINES = [("01_leo", "A blizzard cancels school—not your shift…", "voice over, fast, shivering"), ("02_leo", "Classmates are sleeping. You got handed a shovel.", "voice over, dry, urgent"),
         ("03_leo", "Shoveling takes hours. Genius shortcut: dump two pots of boiling soup stock to melt the ice fast.", "voice over, cocky"), ("04_leo", "Wrong move. Eleven degrees outside—the whole driveway flash-freezes into a hockey rink.", "voice over, horrified"),
         ("05_cus", "My brakes died! Coming in hot for my General Tso's!", "yelling cheerfully"), ("06_leo", "You sprint out tossing rock salt one-handed—stopping his bumper inches from the glass.", "voice over, frantic"),
         ("07_mom", "Good catch. Now chop the ice before dinner.", "flat, icy"), ("08_leo", "Lot spotless! Finally, hot—", "relieved, cut off"),
         ("09_mom", "Look—the city snowplow just buried the driveway under six feet of slush. Grab the shovel.", "deadpan, pointing")]
BEATS = [("01 Hook", "01_leo", .05, .04, [("a1", None, 0), ("a2", "not", -.05)]), ("02 Stakes", "02_leo", .10, .20, [("b2", None, 0), ("b3", "You", -.06)]), ("03 Shortcut", "03_leo", .08, .30, [("c1", None, 0), ("c2", "dump", -.05)]),
         ("04 Backfires", "04_leo", .12, .25, [("d1", None, 0), ("d2", "the", -.06)]), ("05 Crisis Doubles", "05_cus", .30, .30, [("e1", None, 0), ("e2", "Coming", -.06)]), ("06 Save", "06_leo", .08, .35, [("f1", None, 0), ("f3", "stopping", -.08)]),
         ("07 Mom", "07_mom", .20, .55, [("g1", None, 0)]), ("08 Relief", "08_leo", .22, .02, [("h1", None, 0)]), ("09 Fresh Disaster", "09_mom", .58, .04, [("i1", None, 0), ("i2", "the", -.02)])]
VIS = dict(a1="First picture: Leo stuck to his chest in snow in front of the glowing OPEN sign, a load of snow bursts on his head.", a2="Mom drives a red snow shovel into Leo's chest in the falling snow, OPEN glows between them.", b2="Phone: Devon asleep under blankets, Snow day naps.", b3="Mom hands Leo the red shovel.",
    c1="Leo smirks and hauls two steaming stockpots out of the front door.", c2="He throws a giant wave of soup across the snowy lot.", d1="A thermometer slams down to 11 degrees.", d2="A crystalline freeze races across the lot, Leo wobbles on a mirror-smooth rink.", e1="The green hatchback turns in and spins 360 degrees on the ice.", e2="The driver waves through the sunroof.",
    f1="Leo sprints out flinging rock salt.", f3="The bumper stops two inches from the glass.", g1="Mom hands the bag through the car window; Grandpa sips tea in the doorway.", h1="Warm Booth Four under the YALE pennant: Leo lifts the steaming teacup to his lips.",
    i1="A yellow city snowplow blasts past and buries the lot under a wall of slush.", i2="Mom shoves the same red shovel into Leo's face. Hard cut to black.", end="Black.")
beats = lambda T, L: dict(a2=dict(hit=.18), b3=dict(throw=0.429), c2=dict(splash=T("c2", "two", -.02)), d1=dict(drop=T("d1", "Eleven", -.10)), d2=dict(freeze=.10), f3=dict(stop=T("f3", "inches", -.05)), g1=dict(give=.55), h1=dict(lift=T("h1", "Finally", -.15)), i1={"pass": -.30}, i2=dict(shove=T("i2", "Grab", -.05)))
MUSIC = [dict(style="boss", gain=-5, **{"from": "f1+0.0", "until": "f3.stop"})]      # Justin, 27 Dec: the music of the past videos, no chatting customers
TWIST = "i1"
ROOMS = dict(a="street", c="street", d="street", e="street", f="street", g="street", i1="street"); STILL = "a1 a2 b3 c2 d1 e2 f1 f3 g1 h1 i1 i2".split()      # these are filmed with their own zooms and shakes
WHO = dict(a="leo", a2="leo mom", b2="listener", b3="leo", c="leo", d1="listener", d2="leo", e="cus", f="leo", f3="leo cus", g1="mom leo cus gpa", h1="leo", i1="listener", i2="mom leo")
LOOP = dict(question="Will Leo get the lot clear before he freezes?", opens="a1", second_loop="d2", answered="h1+0.0"); PROPS = [dict(name="red shovel", planted="a2.hit", returns="i2.shove")]
SFX = [sx("slush_splash", "a1+0.0", -5, "front", until="a1.end"), sx("shovel_clang", "a2.hit-0.01", -1, "front"), sx("vine_boom", "a2.hit+0.02", -5, "front"), sx("blizzard", "a1+0.0", -17, until="a2.end"), sx("blizzard", "b2+0.0", -13, until="b2.end"), sx("whoosh", "b3.throw+0.0", -9), sx("shovel_clang", "b3.throw+0.24", -5, "front"),
       sx("splash", "c2.splash-0.02", -3, "front"), sx("steam_hiss", "c2.splash+0.35", -9), sx("ice_crackle", "d2+0.0", -5, "front"), sx("whoosh", "d1.drop-0.05", -10), sx("vine_boom", "d2+0.05", -6, "front"),
       sx("tire_spin", "e1+0.0", -9, until="e2.end"), sx("beep_beep", "e1+0.05", -6, "front"), sx("salt_crunch", "f1+0.10", -7), sx("salt_crunch", "f1+1.60", -9), sx("tire_screech", "f3+0.0", -5, "front"),
       sx("slurp_own", "g1.end-1.02", -5, "front"), sx("pickaxe", "g1.end-0.22", -8), sx("victory_chime", "h1+0.05", -8, until="h1.end"), sx("truck_horn", "i1+0.0", -1, "front"), sx("slush_splash", "i1+0.40", -3, "front"), sx("whoosh", "i2.shove-0.12", -8), sx("shovel_clang", "i2.shove+0.0", -7, "front"), sx("xp_shutdown", "i2.end-0.45", -9)]
HUD = [hud("LOT: 0%", "cyan", "b3+0.0", "b3.end"), hud("TEMP: 11°F // OPEN", "red", "c1+0.0", "c1.end"), hud("LOT CLEARED: 40%...", "cyan", "c2.splash+0.3", "c2.end"), hud("TRACTION: 0% ⚠️", "red", "d2+0.0", "d2.end"), hud("IMPACT: 3 SEC", "red", "e1+0.0", "e2.end"),
       hud("LOT: 75%", "cyan", "g1+0.0", "g1.end"), hud("LOT: 100% ✓", "green", "h1+0.0", "h1.end"), hud("LOT CLEARED: 0%", "red", "i1+1.0", "i2.end")]
CAPS = [("01_leo", "SNOW DAY.", "STILL OPEN.", "not", "a2.end", None, None, None), ("02_leo", "CLASSMATES: SLEEPING.", "YOU: SHOVEL.", "You", "b3.end", None, None, None), ("03_leo", "GENIUS SHORTCUT:", "BOILING SOUP STOCK.", "dump", "c2.end", None, "Genius", None),
        ("04_leo", "FLASH-FROZE INTO", "A HOCKEY RINK.", "into", "d2.end", None, "the", None), ("05_cus", "BRAKES DIED!", "COMING IN HOT!", "Coming", "e2.end", None, None, None), ("06_leo", "YOU SPRINT OUT", "TOSSING ROCK SALT ONE-HANDED", "tossing", "06_leo:stopping-0.04", None, None, None),
        ("07_mom", "GOOD CATCH.", "CHOP THE ICE.", "Now", "g1.end", "mom", None, None), ("08_leo", "LOT SPOTLESS!", "FINALLY, HOT—", "Finally", "h1.end", None, None, None), ("09_mom", "SIX FEET OF SLUSH.", "GRAB THE SHOVEL.", "Grab", "i2.end", "mom", "under", None)]
MORE = [("06_leo", "STOPPING HIS BUMPER", "stopping", "06_leo:inches-0.04", None), ("06_leo", "INCHES FROM THE GLASS.", "inches", "f3.end", None), ("09_mom", "THE CITY SNOWPLOW", "city", "09_mom:buried-0.04", "mom"), ("09_mom", "BURIED THE DRIVEWAY.", "buried", "09_mom:under-0.04", "mom")]
if __name__ == "__main__": 
    import sys, json; Z.build(12, sys.modules["__main__"]); p = f"{Z.R}/config/ep12.json"; d = json.load(open(p)); F = d["captions"]["fixed"]
    for q in F:
        if q["text"] == "SNOW DAY.": q.update(text="A BLIZZARD CANCELS SCHOOL—", **{"from": "01_leo.start-0.03", "to": "a1.end"})      # his spoken words under the sign
        elif q["text"] == "STILL OPEN.": q.update(text="SNOW DAY. STILL OPEN.", **{"from": "a2+0.0", "to": "a2.end"})
        elif q["text"] == "SIX FEET OF SLUSH.": q["to"] = "09_mom:Grab-0.30"
        elif q["text"] == "GRAB THE SHOVEL.": q["from"] = "09_mom:Grab-0.30"      # long enough to read
    [q.update(box=[85, 1332, 880, 1418]) for q in F if q["text"] == "CLASSMATES: SLEEPING."]      # under the sleeping face on the phone
    Z.M.dump(p, d)
