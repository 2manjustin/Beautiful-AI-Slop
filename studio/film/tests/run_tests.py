"""Tests of the filming tools and of preflight.py. No Roblox Studio, no Blender, no graphics card: both are played by stand-ins.

  python studio/film/tests/run_tests.py
What they prove: a packed shot holds the same bytes as with the tools of Episodes 8 to 10; shared blocks are stored once; a cut-off shot goes on where it stopped and
nothing is filmed twice; everything out of date is noticed. What they cannot prove: how the pictures look. That needs the PC and a comparison side by side."""
import hashlib, json, os, re, shutil, subprocess, sys, tempfile, types, unittest, zipfile
from contextlib import redirect_stdout
from io import StringIO
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); FILM = os.path.dirname(HERE); STUDIO = os.path.dirname(FILM); REPO = os.path.dirname(STUDIO)
sys.dont_write_bytecode = True; sys.path[:0] = [FILM, STUDIO, STUDIO + "/pipeline/lib"]
import state, pack, join, run_film, preflight
try: import zstandard
except ImportError: zstandard = None
OLD = REPO + "/projects/corner-booth-to-yale/tools_backup/ep10.zip"


def shot(W, s, frames=4, sub=1, seed=1):
    """a small made-up export: two parts (one bends, one moves), one picture"""
    d = f"{W}/shots/{s}"; os.makedirs(d, exist_ok=True); r = np.random.default_rng(seed); blob = bytearray(); same = np.random.default_rng(0)
    def put(a): o = len(blob); blob.extend(a.tobytes()); return [o, a.nbytes]
    f4 = lambda q, *n: q.random(n, np.float32); P = []
    for k in range(2):
        q = same if k == 0 else r; p = dict(name=f"p{k}", nt=2, img=0, v=put(f4(q, 6, 3)), n=put(f4(q, 6, 3)), uv=put(f4(q, 6, 2)), t=put(np.array([0, 1, 2, 3, 4, 5], "<u2")))
        if k: p["cf"] = put(f4(r, frames, 12)); p["df"] = [[put(f4(r, 6, 3) - .5), put(f4(r, 6, 3) - .5)] if f != 1 else 0 for f in range(frames)]
        P.append(p)
    img = put(np.random.default_rng(0).integers(0, 255, (4, 4, 4), np.uint8)); Image.fromarray(r.integers(0, 255, (48, 27, 3), np.uint8)).save(d + "/key.png")
    J = dict(key=hashlib.sha256(open(d + "/key.png", "rb").read()).hexdigest()[:16], frames=frames, sub=sub, vfov=[40.] * frames, cam=put(f4(r, frames, 12)), pal=[0], lights=[], parts=P, images=[dict(w=4, hh=4, data=img)])
    json.dump(J, open(d + "/scene.json", "w")); open(d + "/blob.bin", "wb").write(blob); return d


def blocks(place, sid=None):
    """what build.lua would read: name -> text"""
    x = open(place).read(); folders = {m[1]: "".join(re.findall(r'name="Value">([^<]*)<', m[2])) for m in re.finditer(r'<Item class="Folder" referent="(\w+)"><Properties><string name="Name">\1</string></Properties>(.*?)</Item></Item>', x.split('referent="BLOBS"')[-1], re.S)}
    if not sid: return folders
    refs = json.loads(re.search(rf'<string name="Name">{sid}</string><string name="Value">(.*?)</string>', x)[1]); return {n: folders[h] for n, h in refs.items()}


class Base(unittest.TestCase):
    def setUp(self):
        self.W = tempfile.mkdtemp(prefix="film_test_"); self.addCleanup(shutil.rmtree, self.W, True); self.out = StringIO(); q = redirect_stdout(self.out); q.__enter__(); self.addCleanup(q.__exit__, None, None, None)
    def packed(self, **n):
        for k, (s, f) in enumerate(n.items(), 1): shot(self.W, s, f, seed=k)
        pack.add(self.W, list(n)); pack.unpack(self.W)
    def look(self, s, err=.1):
        for f in ("look", "tint"): state.save(f"{self.W}/shots/{s}/{f}.json", dict(err=err) if f == "look" else {})
        state.look_made(self.W, s)


class Pack(Base):
    @unittest.skipUnless(zstandard, "needs zstandard")
    def test_same_bytes_as_before_and_shared_once(self):
        shot(self.W, "a1", 4, seed=1); shot(self.W, "b1", 5, seed=2)
        with zipfile.ZipFile(OLD) as z: n = next(x for x in z.namelist() if x.endswith("/pack_place.py")); open(self.W + "/old_pack.py", "wb").write(z.read(n))
        for s in ("a1", "b1"): r = subprocess.run([sys.executable, self.W + "/old_pack.py", f"{self.W}/shots/{s}", f"{self.W}/{s}.rbxlx"], capture_output=True, text=True); self.assertEqual(r.returncode, 0, r.stderr)
        pack.add(self.W, ["a1", "b1"]); pack.unpack(self.W); pack.reel(self.W, ["a1", "b1"], self.W + "/reels/r.rbxlx"); un = lambda t: zstandard.ZstdDecompressor().decompress(__import__("base64").b64decode(t))
        for s in ("a1", "b1"):
            old, new = blocks(f"{self.W}/{s}.rbxlx"), blocks(self.W + "/reels/r.rbxlx", s); self.assertEqual(set(old), set(new))
            for k in old:
                a, b = un(old[k]), un(new[k])
                if k == "scene": a, b = json.loads(a), json.loads(b); [q.pop("alb", None) for q in b["parts"]]; b.pop("key"); a.pop("key")
                self.assertEqual(a, b, (s, k))
        self.assertLess(len(blocks(self.W + "/reels/r.rbxlx")), len(blocks(self.W + "/a1.rbxlx")) + len(blocks(self.W + "/b1.rbxlx")))      # the shared part and picture are there once
        pack.old_place(self.W, self.W + "/a1.rbxlx", "old", self.W + "/shots/a1/key.png", self.W + "/shots/a1/scene.json"); pack.unpack(self.W); pack.reel(self.W, ["old"], self.W + "/reels/o.rbxlx"); self.assertEqual(blocks(self.W + "/reels/o.rbxlx", "old"), blocks(self.W + "/a1.rbxlx"))

    @unittest.skipUnless(zstandard, "needs zstandard")
    def test_only_new_blocks_and_pieces(self):
        self.packed(a1=4, b1=4); shot(self.W, "b1", 4, seed=9); f = pack.add(self.W, ["b1"]); names = zipfile.ZipFile(f).namelist(); self.assertFalse([n for n in names if n.startswith("shots/a1")]); all_ = len(set(json.loads(zipfile.ZipFile(f).read("shots/b1/refs.json")).values())); self.assertLess(sum(n.startswith("blobs/") for n in names), all_)
        pack.main(["split", f]); os.remove(f); pack.unpack(self.W); self.assertTrue(os.path.exists(f)); self.assertIn("new or changed: b1", self.out.getvalue())
        shutil.copy(self.W + "/shots/a1/key.png", self.W + "/shots/b1/key.png"); shot(self.W, "c1", 4, seed=3); shutil.copy(self.W + "/shots/a1/key.png", self.W + "/shots/c1/key.png")
        with self.assertRaisesRegex(SystemExit, "does not belong"): pack.add(self.W, ["c1"])


@unittest.skipUnless(zstandard, "needs zstandard")
class Filming(Base):
    def setUp(self):
        super().setUp(); self.turns = []; self.budget = 25; self.keep = (run_film.turn, run_film.time.sleep, run_film.joining); run_film.time = types.SimpleNamespace(time=lambda: 0, sleep=lambda s: None); run_film.joining = lambda W, s: None; run_film.turn = self.turn; self.addCleanup(self.back)
    def back(self): run_film.turn, _, run_film.joining = self.keep; run_film.time = __import__("time")
    def turn(self, W, reel, mode, shots):
        """film.py with a card that manages BUDGET pictures per turn"""
        self.turns.append(list(shots)); left = self.budget
        for s in shots:
            if s == getattr(self, "broken", None): return 1
            if not state.look_ok(W, s): self.look(s)
            state.start_raw(W, s); d = f"{W}/shots/{s}/raw/"; N = state.load(f"{W}/shots/{s}/scene.json")["frames"]
            for k in range(N):
                if os.path.exists(f"{d}{k + 1:04d}.png"): continue
                if not left: return 4
                open(f"{d}{k + 1:04d}.png", "w").write(s); left -= 1
            state.save(d + "done.json", dict(stamp=state.stamp(W, s), frames=N))
        return 0
    def test_goes_on_where_it_stopped(self):
        self.packed(a1=10, b1=30, c1=8); self.assertEqual(run_film.main([self.W, "full"]), 0); self.assertEqual(self.turns, [["a1", "b1", "c1"], ["b1", "c1"]]); self.turns.clear()
        self.assertEqual(run_film.main([self.W, "full"]), 0); self.assertEqual(self.turns, [])      # nothing twice
        json.dump({"p0": [1, [1, 1, 1]]}, open(self.W + "/shots/c1/fix.json", "w")); run_film.main([self.W, "full"]); self.assertEqual(self.turns, [["c1"]]); self.assertTrue(os.path.isdir(self.W + "/shots/c1/raw_old")); self.turns.clear()
        shot(self.W, "a1", 10, seed=7); pack.add(self.W, ["a1"]); self.assertTrue(state.look_ok(self.W, "b1")); run_film.main([self.W, "full"]); self.assertEqual(self.turns, [["a1"]])      # new export: new lights, new pictures
    def test_a_broken_shot_does_not_block_the_others(self):
        self.packed(a1=4, b1=4, c1=4); self.broken = "a1"; self.assertEqual(run_film.main([self.W, "full"]), 1); self.assertTrue(state.done(self.W, "b1", "full") and state.done(self.W, "c1", "full")); self.assertLess(len(self.turns), 6)
    def test_long_shots_are_spread(self):
        self.packed(a1=300, b1=300, c1=5); S = pack.Store(self.W); self.assertEqual(run_film.choose(self.W, ["a1", "b1", "c1"], "full", S), ["a1"]); S.close(); open(self.W + "/HOLD", "w").close(); self.assertEqual(run_film.main([self.W, "full"]), 3); self.assertEqual(self.turns, [])
    def test_join(self):
        W = self.W; shot(W, "a1", 4, sub=2); pack.add(W, ["a1"]); pack.unpack(W); self.look("a1"); state.start_raw(W, "a1")
        for k, v in enumerate((0, 255, 100, 100)): Image.new("RGB", (8, 8), (v,) * 3).save(f"{W}/shots/a1/raw/{k + 1:04d}.png")
        with self.assertRaisesRegex(SystemExit, "not completely filmed"): join.main(W, ["a1"])
        state.save(W + "/shots/a1/raw/done.json", dict(stamp=state.stamp(W, "a1"))); join.main(W, ["a1"]); z = zipfile.ZipFile(W + "/joined/a1.zip"); g = lambda n: np.asarray(Image.open(z.open(n)))[0, 0, 0]
        self.assertEqual((g("0001.jpg"), g("0002.jpg")), (188, 100)); self.assertTrue(join.joined(W, "a1"))


class FilmPy(Base):
    """film.py itself with a stand-in for Roblox Studio"""
    def test_time_over_and_resume(self):
        W = self.W; tmp = W + "/captures"; os.makedirs(tmp); shot(W, "a1", 23); shot(W, "b1", 5, seed=2)
        for s in ("a1", "b1"): open(f"{W}/shots/{s}/refs.json", "w").write("{}")
        test = self; test.n = 0; test.asked = []; test.stop_after = 1; test.built = []
        class S:
            def lua(self, c):
                m = re.search(r"for f=(\d+),(\d+) do _G.EP.step", c)
                if m:
                    test.asked.append((int(m[1]), int(m[2])))
                    for k in range(int(m[1]), int(m[2]) + 1): test.n += 1; Image.new("RGB", (1080, 1920), (k, 0, 0)).save(f"{tmp}/wob-{test.n}", "PNG", compress_level=1)
                    if len(test.asked) == test.stop_after: F.time = types.SimpleNamespace(time=lambda: 1e12, sleep=lambda s: None)
                    return "x y"
                return "0"
            def close(self): test.closed = True
        rbx = types.SimpleNamespace(W=""); sys.modules["rbx"] = rbx; sys.modules["sess"] = types.SimpleNamespace(rbx=rbx, open_place=lambda p: S(), build=lambda S, s: test.built.append(s)); self.addCleanup(lambda: [sys.modules.pop(k, 0) for k in ("rbx", "sess", "film")])
        import film as F, time; F.TMP = tmp; F.relight = lambda S, s: dict(err=.1); fits = []
        def fit(S, s, f, O): fits.append(s); [state.save(f"{W}/shots/{s}/{n}.json", dict(err=.1)) for n in ("look", "tint")]; return dict(err=.1)
        F.fit = fit; argv = sys.argv; self.addCleanup(setattr, sys, "argv", argv); sys.argv = ["film.py", W, "r.rbxlx", "full", "9999", "a1", "b1"]
        self.assertEqual(F.main(), 4); self.assertEqual(self.asked, [(0, 9)]); self.assertTrue(self.closed); self.assertEqual(state.missing(W, "a1"), 13); self.assertFalse(state.done(W, "a1", "full"))
        F.time = time; self.asked.clear(); self.stop_after = 99; self.built.clear(); self.assertEqual(F.main(), 0); self.assertEqual(self.asked, [(10, 19), (20, 22), (0, 4)]); self.assertEqual((fits, self.built), (["a1", "b1"], ["a1", "b1"])); self.assertTrue(state.done(W, "a1", "full") and state.done(W, "b1", "full"))
        self.assertEqual([Image.open(f"{W}/shots/a1/raw/{k + 1:04d}.png").getpixel((0, 0))[0] for k in range(23)], list(range(23)))


@unittest.skipUnless(zstandard, "needs zstandard")
class Preflight(Base):
    def test_exported_shots(self):
        self.packed(a1=8, b1=4, c1=4); W = self.W; E = types.SimpleNamespace(shots=[dict(id=s, frames=4) for s in ("a1", "b1", "c1", "d1", "e1")]); shutil.copy(W + "/shots/a1/key.png", W + "/shots/b1/key.png")
        d = W + "/shots/c1/scene.json"; J = state.load(d); J.update(key_kept=True, stretched={"LEO_armL": [1.6, 12]}); state.save(d, J); F, N = preflight.film(E, W, ("e1",)); self.assertEqual([f.split(":")[0] for f in F], ["shot a1", "shot b1", "shot d1"], F); self.assertIn("8 frames", F[0]); self.assertIn("light reference", F[1]); self.assertEqual(len(N), 2); self.assertIn("REFAT=12", N[1])
    def test_voices(self):
        import sound_kit as K; w = self.W + "/v.wav"; K.save(w, np.zeros((K.SR, 2)))
        l = lambda i, t, words, text="Quiet please.": dict(id=i, character="leo", text=text, wav=w, t=t, start=t, end=t + words[-1][2], words=[[q, t + a, t + b] for q, a, b in words]); ok = [["quiet", 0, .4], ["please", .4, .9]]
        run = lambda *L: preflight.voices(types.SimpleNamespace(missing=[], lines={}, length=5., d=dict(vo_lines=list(L)))); self.assertEqual(run(l("1", 0, ok), l("2", 1, ok)), ([], []))
        for bad, say in ((l("1", 0, ok, "Quiet now."), "words of the script"), (l("1", 0, [["quiet", 0, .4], ["please", .4, 1.6]]), "only 1.00 s"), (l("1", 4.5, ok), "after the film"), (l("1", 0, [["quiet", .5, .6], ["please", .1, .3]]), "backwards")): F, _ = run(bad); self.assertTrue(any(say in f for f in F), (say, F))
        self.assertIn("overlap", run(l("1", 0, ok), l("2", .5, ok))[1][0])


class Same(unittest.TestCase):
    """after a small fix only the changed pictures are filmed again"""
    def setUp(self):
        self.W = tempfile.mkdtemp().replace("\\", "/"); self.d = shot(self.W, "a", 6); self.edit(lambda J, B: [J.update(focus=[5.] * 6)] + [p.update(nv=6, center=[0., 0., 0.]) for p in J["parts"]] + [p["df"].__setitem__(1, p["df"][0]) for p in J["parts"] if "df" in p]); self.send()
        for n in ("look", "tint"): state.save(f"{self.d}/{n}.json", {})
        state.look_made(self.W, "a"); state.start_raw(self.W, "a")
        for k in range(6): Image.new("RGB", (4, 4), (k, 0, 0)).save(f"{self.d}/raw/{k + 1:04d}.png")
    def tearDown(self): shutil.rmtree(self.W, ignore_errors=True)
    def edit(self, f):
        J = state.load(self.d + "/scene.json"); B = bytearray(open(self.d + "/blob.bin", "rb").read()); f(J, B); state.save(self.d + "/scene.json", J); open(self.d + "/blob.bin", "wb").write(B); self.full = (json.dumps(J), bytes(B))
    def again(self, f): state.save(self.d + "/scene.json", json.loads(self.full[0])); open(self.d + "/blob.bin", "wb").write(self.full[1]); self.edit(f); self.send()
    def send(self):
        with redirect_stdout(StringIO()): pack.add(self.W, ["a"]); pack.unpack(self.W)
    def left(self): return [k + 1 for k in range(6) if not os.path.exists(f"{self.d}/raw/{k + 1:04d}.png")]
    def test_one_moment_changed(self):
        def f(J, B): o = next(p for p in J["parts"] if "cf" in p)["cf"][0] + 3 * 48; B[o:o + 4] = np.float32(9).tobytes()
        self.again(f); self.assertFalse(state.look_ok(self.W, "a")); self.assertTrue(state.keep_look(self.W, "a")); self.assertEqual(state.start_raw(self.W, "a"), 5); self.assertEqual(self.left(), [4]); self.assertEqual(state.missing(self.W, "a"), 1)
    def test_moving_shape_changed(self):
        def f(J, B): o = next(p for p in J["parts"] if "df" in p)["df"][4][0][0]; B[o:o + 4] = np.float32(.01).tobytes()
        self.again(f); self.assertTrue(state.keep_look(self.W, "a")); state.start_raw(self.W, "a"); self.assertEqual(self.left(), [5])
    def test_lamp_or_picture_changed(self):
        self.again(lambda J, B: J["lights"].append(dict(name="new"))); self.assertFalse(state.keep_look(self.W, "a"))
        self.again(lambda J, B: B.__setitem__(J["images"][0]["data"][0], B[J["images"][0]["data"][0]] ^ 255)); self.assertFalse(state.keep_look(self.W, "a"))
    def test_correction_changed(self):
        state.save(self.d + "/fix.json", {"p": [1, [1, 1, 1]]}); self.assertEqual(state.start_raw(self.W, "a"), 0); self.assertEqual(len(self.left()), 6)


if __name__ == "__main__": unittest.main()
