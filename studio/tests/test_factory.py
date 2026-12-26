"""Tests of factory.py with made-up episodes and small programs instead of voices, Blender and Roblox Studio.   python studio/tests/test_factory.py"""
import json, os, shutil, subprocess, sys, tempfile, time, unittest
from contextlib import redirect_stdout
from io import StringIO
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, H + "/pipeline/lib"]
import factory as F, machine
JOB = """import sys, time, os
name, sec, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
log = open(os.environ["TRACE"], "a"); log.write(f"{name} + {time.time()}\\n"); log.flush(); time.sleep(sec)
if name in os.environ.get("BREAK", "").split(): print("the lamp fell over"); sys.exit(5)
open(out, "w").write(name); log.write(f"{name} - {time.time()}\\n")
"""


class Factory(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(prefix="factory_test_"); self.addCleanup(shutil.rmtree, self.t, True); self.env = dict(os.environ); self.addCleanup(lambda: (os.environ.clear(), os.environ.update(self.env), machine._seen.clear()))
        os.environ.update(STUDIO_PROJECTS_ROOT=self.t + "/projects", STUDIO_FACTORY_ROOT=self.t + "/factory", STUDIO_BUILD_ROOT=self.t + "/build", TRACE=self.t + "/trace", BREAK=""); machine._seen.clear(); os.makedirs(self.t + "/factory"); open(self.t + "/job.py", "w").write(JOB); F.FREE_GB = 0
    def make(self, ep, due, steps=None):
        d = f"{self.t}/projects/demo/episodes/{ep}"; os.makedirs(d, exist_ok=True); open(d + "/config.json", "w").write("{}"); open(d + "/list.txt", "w").write("a1:10:0 sub4:0.5\nb1:20:0\n")
        j = lambda n, s, *more: ["{py}", "{t}/job.py", f"{ep}_{n}", str(s), "{episode}/" + n, *more]
        S = steps or [dict(id="settings", run=j("settings", .05), **{"in": ["{config}"]}, out=["{episode}/settings"]), dict(id="voice", lane="card", after=["settings"], run=j("voice", .3), out=["{episode}/voice"]),
                      dict(id="shot", after=["settings"], each="{episode}/list.txt", run=["{py}", "{t}/job.py", ep + "_shot_{id}", "0.3", "{episode}/shot_{id}", "{first}", "{rest..}"], out=["{episode}/shot_{id}"]),
                      dict(id="film", lane="card", after=["voice", "shot"], run=j("film", .3), **{"in": ["{episode}/voice", "{episode}/shot_*"]}, out=["{episode}/film"]), dict(id="grade", gate="grade", after=["film"], **{"in": ["{episode}/film"]}), dict(id="yes", gate="user", after=["grade"], **{"in": ["{episode}/film"]}, ask="Good?")]
        json.dump(dict(due=due, vars=dict(t=self.t), steps=S), open(d + "/factory.json", "w")); return "demo/" + ep
    def run_(self, *refs, place="cloud"):
        self.out = StringIO()
        with redirect_stdout(self.out): return F.run([F.Episode(r, place) for r in refs], tick=.02)
    def quiet(self, *a):
        with redirect_stdout(StringIO()): F.main(list(a))
    def trace(self):
        T = {}
        if os.path.exists(self.t + "/trace"):
            for n, w, t in (x.split() for x in open(self.t + "/trace")): T.setdefault(n, []).append((w, float(t)))
        return T
    def test_two_episodes_side_by_side_one_card(self):
        a, b = self.make("ep11", "2026-12-30"), self.make("ep12", "2027-01-05"); self.assertEqual(self.run_(b, a), 2, self.out.getvalue()); T = {k: (v[0][1], v[-1][1]) for k, v in self.trace().items()}; self.assertEqual(len(T), 10); hit = lambda x, y: x[0] < y[1] and y[0] < x[1]
        card = sorted(T[f"{e}_{s}"] for e in ("ep11", "ep12") for s in ("voice", "film")); self.assertTrue(all(p[1] <= q[0] for p, q in zip(card, card[1:])), "two jobs at the card")
        self.assertTrue(hit(T["ep11_voice"], T["ep11_shot_a1"]) or hit(T["ep11_voice"], T["ep12_shot_a1"]), "card and processor side by side"); self.assertLess(T["ep11_voice"][0], T["ep12_voice"][0])      # earliest date first although named second
        n = len(open(self.t + "/trace").readlines()); self.assertEqual(self.run_(a, b), 2); self.assertEqual(len(open(self.t + "/trace").readlines()), n); self.assertIn("WAITS FOR AN OUTSIDE GRADE", self.out.getvalue())
        self.quiet("grade", a, "grade", "7.5", "--by", "x"); self.assertEqual(F.Episode(a, "cloud").view()["yes"], "before"); self.quiet("grade", a, "grade", "8", "--by", "x"); self.assertEqual(F.Episode(a, "cloud").view()["yes"], "user")
        with self.assertRaises(SystemExit): self.quiet("ok", b, "yes", "--words", "fine")
        self.quiet("ok", a, "yes", "--words", "love it"); self.assertTrue(F.Episode(a, "cloud").finished()); open(f"{self.t}/projects/demo/episodes/ep11/film", "w").write("another film"); self.assertFalse(F.Episode(a, "cloud").finished())      # an answer counts only for what was shown
    def test_failure_stays_in_its_episode(self):
        a, b = self.make("ep11", "2026-12-30"), self.make("ep12", "2027-01-05"); os.environ["BREAK"] = "ep11_shot_a1"; self.assertEqual(self.run_(a, b), 1); T = self.trace(); self.assertIn("ep12_film", T); self.assertNotIn("ep11_film", T); self.assertIn("ep11_shot_b1", T); self.assertEqual(len(T["ep11_shot_a1"]), 1); self.assertIn("the lamp fell over", self.out.getvalue())
        os.environ["BREAK"] = ""; os.remove(self.t + "/trace"); self.assertEqual(self.run_(a, b), 2); self.assertEqual(set(self.trace()), {"ep11_shot_a1", "ep11_film"})
    def test_change_runs_only_what_depends_on_it(self):
        a = self.make("ep11", None); self.run_(a); os.remove(self.t + "/trace"); d = self.t + "/projects/demo/episodes/ep11/"; open(d + "voice", "w").write("new voice"); self.run_(a); self.assertEqual(set(self.trace()), {"ep11_film"})
    def test_other_place(self):
        S = [dict(id="voice", lane="card", place="pc", run=["{py}", "{t}/job.py", "voice", "0", "{episode}/voice"], out=["{episode}/voice"]), dict(id="sound", place="cloud", after=["voice"], run=["{py}", "{t}/job.py", "sound", "0", "{episode}/sound"], out=["{episode}/sound"]), dict(id="film", place="pc", after=["sound"], run=["{py}", "{t}/job.py", "film", "0", "{episode}/film"], out=["{episode}/film"])]; a = self.make("ep11", None, S)
        self.assertEqual(self.run_(a), 2); self.assertEqual(self.trace(), {}); self.assertIn("waits for the other computer", self.out.getvalue()); self.assertEqual(self.run_(a, place="pc"), 2); self.assertEqual(set(self.trace()), {"voice"}); self.run_(a); self.assertEqual(self.run_(a, place="pc"), 0); self.assertEqual(set(self.trace()), {"voice", "sound", "film"})
    def test_interrupted_and_too_long(self):
        S = [dict(id="slow", run=["{py}", "{t}/job.py", "slow", "30", "{episode}/slow"], out=["{episode}/slow"], minutes=.01)]; a = self.make("ep11", None, S); t = time.time(); self.assertEqual(self.run_(a), 1); self.assertLess(time.time() - t, 10); self.assertIn("too long", self.out.getvalue())
        S[0]["minutes"] = 5; self.make("ep11", None, S); os.remove(self.t + "/trace"); p = subprocess.Popen([sys.executable, H + "/factory.py", "run", a, "--place", "cloud"], stdout=subprocess.DEVNULL)
        for _ in range(100):
            if self.trace(): break
            time.sleep(.05)
        with self.assertRaisesRegex(SystemExit, "already running"): self.run_(a)
        p.kill(); p.wait()
        with self.assertRaisesRegex(SystemExit, "still work: ep11 slow"): self.run_(a)
        subprocess.run(["pkill", "-f", self.t + "/job.py"]); time.sleep(.3); S[0]["run"][3] = "0"; self.make("ep11", None, S); self.assertEqual(self.run_(a), 0)
    def test_hold_and_mistakes_in_the_list(self):
        a = self.make("ep11", None); open(self.t + "/factory/HOLD", "w").close(); self.assertEqual(self.run_(a), 2); self.assertEqual(self.trace(), {}); os.remove(self.t + "/factory/HOLD")
        for bad, say in (([dict(id="x", run=["{py}"], after=["y"])], "comes after y"), ([dict(id="x")], "'run' or 'gate'"), ([dict(id="x", run=["{nothing}"])], "not in 'vars'")): self.make("ep12", None, bad); self.assertRaisesRegex(SystemExit, say, self.run_, "demo/ep12")
    def test_preset(self):
        d = self.t + "/projects/demo/episodes/ep11"; os.makedirs(d); open(d + "/config.json", "w").write("{}"); self.quiet("new", "demo/ep11", "--work", self.t + "/w", "--due", "2026-12-30"); E = F.Episode("demo/ep11", "cloud"); self.assertEqual(E.ready()[0][2], "settings")
        os.makedirs(self.t + "/w"); open(self.t + "/w/shots.txt", "w").write("b1a:32:0.4 sub4:0.5\n"); s = next(s for s in E.steps if s["id"] == "export"); c = E.command(s, E.jobs(s)[0][1]); self.assertEqual(c[-3:], ["b1a:32:0.4", self.t + "/w/shots/b1a", "sub4:0.5"])
        for s in E.steps:
            for x in s.get("run", []):
                if x.startswith("{studio}"): self.assertTrue(os.path.exists(E.put(x)), x)


if __name__ == "__main__": unittest.main()
