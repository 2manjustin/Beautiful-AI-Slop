"""first estimate of Episode 3's times (from the script) -> cues.json. Run ONCE; afterwards edit cues.json. Seconds from each clip's start."""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "E2", "motion")); from mk_cues import L
T = "TEEN"
C = {
 "1a": dict(length=2.3, hold=1.5, start=0.0, beats=dict(type=1.35, typed=2.0), lines=[L(T, "Three hours. Two words. 'Since birth.'", .2, 2.2, True)]),
 "1b": dict(length=3.7, hold=1.5, start=2.3, beats=dict(slam=.35, thud=.7), lines=[L(T, "I have the worst writer's block in human history, and my brain is completely fried.", .05, 3.6, True)]),
 "2": dict(length=6.5, hold=1.5, start=6.0, beats=dict(pour=.3, puff=1.0, sip=1.7, cough=2.5), lines=[L(T, "So I snuck into the kitchen to, uh... 'clear my head.' Just one tiny sip of Grandpa's tea. Strictly for academic purposes.", .2, 6.3, True)]),
 "3": dict(length=6.5, hold=1.5, start=12.5, beats=dict(planets=.2, look_down=3.6), lines=[L(T, "I walked back into Booth Four... and suddenly, I could hear colors. Then I looked down at a leftover Crab Rangoon—and it hit me.", .3, 6.3, True)]),
 "4": dict(length=7.5, hold=0, start=19.0, beats=dict(boom=1.0, point=1.6, thunder=5.5), lines=[L(T, "Wait a minute... I am the Crab Rangoon. Crispy and guarded on the outside. Soft and cheesy on the inside. Waiting to be dipped in the sweet-and-sour sauce of Yale.", .2, 7.3)]),
 "5": dict(length=8.0, hold=1.5, start=26.5, beats=dict(fire=.2, words=.8, gp_look=3.5, bleep=7.0), lines=[L(T, "Bro, I was literally Shakespeare. Plato. Socrates. Six hundred and fifty words in twelve minutes. No backspace. Pure, unfiltered f-ing genius.", .3, 7.8, True)]),
 "6": dict(length=6.0, hold=0, start=34.5, beats=dict(shut=.15, lean=.6, guns=1.6), lines=[L(T, "Pack it up, New Haven. They're gonna build a statue of me. Time for bed.", .3, 5.4)]),
 "7": dict(length=6.5, hold=1.5, start=40.5, beats=dict(rooster=0., wake=.3, rub=1.3, open=3.4), lines=[L(T, "Next morning. Decaf. Ready to read the greatest college essay ever written.", .5, 5.6, True)]),
 "8": dict(length=7.0, hold=1.5, start=47.0, beats=dict(scratch=0., zoom=.4, boom=4.0), lines=[L(T, "What the hell... why did I write three paragraphs about being deep-fried at 375 degrees?!", .5, 6.5, True, whisper=True, off_screen=True)]),
 "9": dict(length=6.0, hold=0, start=54.0, beats=dict(freeze=.3, shutdown=4.5), lines=[L("MOM", "Why are you telling Yale you're a Crab Rangoon? And who drank Grandpa's tea? Go do the dishes.", .2, 4.4)])}
p = os.path.join(H, "cues.json"); assert not os.path.exists(p), "cues.json exists: edit it instead"
json.dump(dict(_="Episode 3 timing, ESTIMATED from the script (nothing recorded yet). length = script length; hold = extra living seconds to render after it (voice-over shots); start = place in the episode. Times are seconds from the clip's start.", fps=24, clips=C), open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
assert abs(sum(c["length"] for c in C.values()) - 60) < 1e-6; print("cues ok")
