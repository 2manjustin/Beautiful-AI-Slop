"""run_all.py : all tests of sound, captions and checks, with tones and stand-in pictures. About two minutes, no graphics card.
Tests called old_... run the program as it was before (sound_and_captions) and prove that the fault was real."""
import json, os, shutil, subprocess, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WORK = Path(os.environ.get("VIDEO_WORK") or ROOT / "pipeline" / "work") / "tests" / "sound_and_checks"
os.environ["VIDEO_WORK"] = str(WORK)
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "pipeline" / "sound_and_checks"))
import build_audio, captions, check, common, demo, quality_floor
from common import paths
from episode import Episode
import numpy as np
from PIL import Image

PASS, FAIL, OPEN = check.PASS, check.FAIL, check.OPEN


def settings(lines, frames=240, **more):
    d = dict(demo=True, episode=90, title="test", fps=24, size=[1080, 1920], max_seconds=45.0, shots=[dict(id="s1", frames=frames)],
             vo_lines=lines, sfx=[], music=[], music_mute_windows=[], hud_states=[])
    return dict(d, **more)


def line(name, who, text, at, **more):
    return dict(id=name, character=who, text=text, at=at, **more)


TWO = [line("1_leo", "leo", "I only need five more minutes, I promise you!", 0.5),
       line("2_mom", "mom", "You said that an hour ago. Dishes. Now.", 1.1),
       line("3_leo", "leo", "And a third line comes much later.", 6.0)]


def status(rows, part):
    """status of the one rule whose text contains `part`"""
    hit = [r for r in rows if part in (r[1] if len(r) == 3 else r[2])]
    assert len(hit) == 1, (part, hit)
    return hit[0][0] if len(hit[0]) == 3 else hit[0][1]


def scene(seed=1, size=(1080, 1920)):
    """a stand-in picture: a slice of a benchmark picture"""
    with Image.open(paths.kit("quality_benchmark", "original_F2.png")) as im:
        w = im.height * 9 // 16
        x = 200 + 40 * seed
        return im.convert("RGB").crop((x, 0, x + w, im.height)).resize(size, Image.LANCZOS)


class Base(unittest.TestCase):
    def setUp(self):
        shutil.rmtree(WORK, ignore_errors=True)
        WORK.mkdir(parents=True)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(WORK, ignore_errors=True)


class Captions(Base):
    def test_old_captions_vanish(self):
        old = WORK / "old"
        for d in ("scripts", "templates"):
            shutil.copytree(ROOT / "sound_and_captions" / d, old / d)
        shutil.copy2(ROOT / "sound_and_captions" / "pronunciations.json", old)
        (old / "assets" / "voice_cache").mkdir(parents=True)
        (old / "config").mkdir()
        demo.write(90, settings(TWO))
        shutil.copy2(paths.episode_config(90), old / "config" / "t.json")
        for p in common.assets("voice_cache").iterdir():
            shutil.copy2(p, old / "assets" / "voice_cache")
        code = "import sys, json; sys.path.insert(0, sys.argv[1]); import manifest; print(json.dumps(manifest.Episode('t').captions()))"
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", code, str(old / "scripts" / "lib")], capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0, p.stderr)
        gone = [q["text"] for q in json.loads(p.stdout) if q["t1"] <= q["t0"]]
        self.assertTrue(gone, "the old program should lose captions here")

    def test_two_people_are_both_shown(self):
        E = demo.write(90, settings(TWO))
        C, R = captions.make(E), captions.rules(E)
        for rule in ("every spoken word", "at least 0.7", "both readable", "app's buttons"):
            for s, r, info in R:
                if rule in r:
                    self.assertEqual(s, PASS, (r, info))
        both = [(a, b) for a in C for b in C if a["who"] == "leo" and b["who"] == "mom" and captions.together(a, b)]
        self.assertTrue(both)
        self.assertTrue(all(a["color"] != b["color"] and a["row"] != b["row"] for a, b in both))
        for q in C:      # the rule is also true in the drawn picture
            self.assertGreater(captions.box(q, 1080, 1920)[1], .2)

    def test_order_in_the_file_does_not_matter(self):
        A = captions.make(demo.write(90, settings(TWO)))
        B = captions.make(demo.write(90, settings(TWO[::-1])))
        self.assertEqual([(q["t0"], q["t1"], q["text"]) for q in A], [(q["t0"], q["t1"], q["text"]) for q in B])

    def test_same_colour_is_changed(self):
        E = demo.write(90, settings([line("1", "mom", "Who eats a dumpling at midnight?", .5), line("2", "grandpa", "I was very hungry.", .9)]))
        self.assertEqual(len({(q["who"], q["color"]) for q in captions.make(E)}), 2)
        self.assertEqual(len({q["color"] for q in captions.make(E)}), 2)

    def test_two_yelling_people_keep_their_colours(self):
        mom = line("2", "mom", "Wash the dishes first!", .6, yell=True)
        E = demo.write(90, settings([line("1", "leo", "Give me the laptop back!", .5, yell=True), mom]))
        self.assertEqual(len({q["color"] for q in captions.make(E)}), 2)
        E = demo.write(90, settings([line("1", "leo", "Give me the laptop back!", .5, yell=True)]))
        self.assertEqual({q["color"] for q in captions.make(E)}, {common.template("captions.json")["colors"]["yell"]})

    def test_too_short_fails(self):
        E = demo.write(90, settings([line("1", "leo", "Give me THAT right back now.", .5, scream=[[2, 2]])]))
        self.assertEqual(status(captions.rules(E), "at least 0.7"), FAIL)

    def test_three_at_once_fails(self):
        L = [line(str(i), w, "All of us are talking at once.", .5 + i / 10) for i, w in enumerate(("leo", "mom", "grandpa"))]
        self.assertEqual(status(captions.rules(demo.write(90, settings(L))), "both readable"), FAIL)

    def test_punchline(self):
        text = "My essay is about a dumpling."
        loop = dict(opens="s1", answered="s1.end", hidden=["a dumpling"], hidden_until=8.0)
        E = demo.write(90, settings([line("1", "leo", text, .5)], open_loop=loop))
        self.assertEqual(status(captions.rules(E), "punchline"), FAIL)
        E = demo.write(90, settings([line("1", "leo", text, .5)], open_loop=dict(loop, hidden_until=0.0)))
        self.assertEqual(status(captions.rules(E), "punchline"), PASS)
        E = demo.write(90, settings([line("1", "leo", text, .5)]))
        self.assertEqual(status(captions.rules(E), "punchline"), OPEN)
        E = demo.write(90, settings([line("1", "leo", text, .5, punch="dumpling")]))
        self.assertEqual(status(captions.rules(E), "punchline"), PASS)
        self.assertEqual(captions.make(E)[-1]["text"], "dumpling.")
        C = captions.make(E)
        C[-1]["t0"] -= 1
        self.assertEqual(status(captions.rules(E, C), "punchline"), FAIL)
        box = dict(title="ESSAY: A DUMPLING", **{"from": 1, "to": 2})
        E = demo.write(90, settings([line("1", "leo", "Nothing here.", .5)], open_loop=loop, hud_states=[box]))
        self.assertEqual(status(captions.rules(E), "punchline"), FAIL)

    def test_no_voice_is_not_checked(self):
        demo.write(90, settings(TWO))
        shutil.rmtree(common.assets("voice_cache"))
        R = captions.rules(Episode(90))
        self.assertEqual(status(R, "every spoken word"), OPEN)
        self.assertNotIn(PASS, [s for s, r, _ in R if r.startswith("caption") or "sentence" in r])


class Voices(Base):
    def test_heard_text(self):
        L = dict(text="Six hundred fifty words. Twelve minutes.")
        go = lambda heard, l=L: check.heard_line(l, dict(heard=heard))[0]
        self.assertEqual(go("650 words, 12 minutes."), PASS)
        self.assertEqual(go("Where did you put the kitchen timer?"), FAIL)
        self.assertEqual(go(""), OPEN)
        self.assertEqual(check.heard_line(L, None)[0], OPEN)
        self.assertEqual(go("He writes", dict(text="He writes like his father.", say="他写得像他爸爸。")), OPEN)

    def test_changed_recording_is_found(self):
        E = demo.write(90, settings(TWO[:1]))
        common.sound_kit().save(E.lines["1_leo"]["wav"], np.zeros((48000, 2)))
        rows = check.every(90, False)
        self.assertEqual(status(rows, "line 1_leo"), FAIL)

    def test_missing_folder_does_not_stop(self):
        demo.write(90, settings(TWO[:1], sfx=[dict(sound="cartoon_pop", at=.2)]))
        folder = paths.assets("sfx_own")
        shutil.rmtree(folder, ignore_errors=True)
        E = Episode(90)
        build_audio.mix(E)
        self.assertTrue(folder.is_dir())
        rows = check.every(90, False)
        for rule in ("mix belongs", "loudness", "crackle", "as long as", "every effect"):
            self.assertEqual(status(rows, rule), PASS, rule)
        d = common.load(paths.episode_config(90))
        d["sfx"][0]["gain"] = 4
        common.save(paths.episode_config(90), d)
        self.assertEqual(status(check.every(90, False), "mix belongs"), FAIL)

    def test_failed_use_keeps_the_old_voice(self):
        E = demo.write(90, settings(TWO[:1]))
        before, keep = common.load(E.path), build_audio._listen
        def broken(*a):
            raise common.Stop("listener broken")
        build_audio._listen = broken
        try:
            with self.assertRaises(common.Stop):
                build_audio.use(E, "1_leo", E.lines["1_leo"]["wav"])
        finally:
            build_audio._listen = keep
        self.assertEqual(common.load(E.path), before)


class Floor(Base):
    def picture(self, im, name="0001.png"):
        p = WORK / name
        im.save(p)
        return p

    def test_old_floor_passes_grey_without_benchmark(self):
        p = self.picture(Image.new("RGB", (540, 960), (128, 128, 128)))
        code = "import sys; sys.path.insert(0, sys.argv[1]); import finish_kit as K; r = K.check([sys.argv[2]], workers=1); print('SAYS', r['ok'])"
        env = dict(os.environ, BRICK_FLOOR=str(WORK / "nothing here"))
        out = subprocess.run([sys.executable, "-c", code, str(common.LIB), str(p)], capture_output=True, text=True, env=env).stdout
        self.assertIn("SAYS True", out)

    def test_missing_or_grey_benchmark_stops(self):
        with self.assertRaises(quality_floor.NoBenchmark):
            quality_floor.benchmark(WORK / "nothing here")
        copy = WORK / "bench"
        shutil.copytree(paths.kit("quality_benchmark"), copy)
        quality_floor.benchmark(copy)
        Image.new("RGB", (960, 540), (120, 120, 120)).save(copy / "floor_F1.png")
        with self.assertRaises(quality_floor.NoBenchmark):
            quality_floor.benchmark(copy)
        (copy / "floor_F1.png").unlink()
        with self.assertRaises(quality_floor.NoBenchmark):
            quality_floor.benchmark(copy)

    def test_pictures(self):
        good = scene()
        black = good.copy()
        black.paste((0, 0, 0), (0, 0, 1080, 700))
        burnt = good.copy()
        burnt.paste((255, 255, 250), (300, 300, 480, 480))
        cases = dict(good=(good, True), grey=(Image.new("RGB", (1080, 1920), (128, 128, 128)), False), black=(black, False), burnt=(burnt, False),
                     dark=(good.point(lambda v: v // 2), False), pale=(good.convert("L").convert("RGB"), False),
                     soft=(good.resize((40, 71)).resize((1080, 1920), Image.BICUBIC), False))
        for name, (im, ok) in cases.items():
            for mood in ("evening", "night", "screen") if name == "grey" else ("evening",):
                r = quality_floor.check([self.picture(im)], mood)
                self.assertEqual(r["ok"], ok, (name, mood, r["faults"]))

    def test_check_uses_the_floor(self):
        E = demo.write(90, settings([], frames=3))
        folder = paths.finals(90, "s1") / "graded"
        folder.mkdir(parents=True)
        for f in (1, 2, 3):
            scene(f).save(folder / f"{f:04d}.png")
        self.assertEqual(status(check.every(90, False), "quality floor"), PASS)
        self.assertEqual(status(check.every(90, False), "s1: finished"), FAIL)      # pictures without a release are never final
        self.assertEqual(status(check.every(90, False), "colour grade"), OPEN)
        Image.new("RGB", (1080, 1920), (128, 128, 128)).save(folder / "0002.png")
        self.assertEqual(status(check.every(90, False), "quality floor"), FAIL)
        (folder / "0002.png").unlink()
        self.assertEqual(status(check.every(90, False), "quality floor"), OPEN)
        keep = paths.kit
        paths.kit = lambda *a: WORK / "no kit" / Path(*a)
        try:
            rows = check.every(90, False)
        finally:
            paths.kit = keep
        self.assertEqual(status(rows, "benchmark pictures"), FAIL)
        self.assertEqual(status(rows, "quality floor"), FAIL)


class Report(Base):
    def test_not_checked_never_passes(self):
        row = lambda s: ("part", s, "rule", "")
        self.assertEqual(check.verdict([row(PASS), row(OPEN)]), OPEN)
        self.assertEqual(check.verdict([row(PASS), row(OPEN), row(FAIL)]), FAIL)
        self.assertEqual(check.verdict([row(PASS)]), PASS)
        self.assertEqual(check.verdict([]), OPEN)

    def test_broken_check_is_not_checked(self):
        demo.write(90, settings(TWO[:1]))
        keep = captions.rules
        def broken(E):
            raise RuntimeError("broken")
        captions.rules = broken
        try:
            rows = check.every(90, False)
        finally:
            captions.rules = keep
        self.assertEqual([r[1] for r in rows if r[0] == "Captions and boxes"], [OPEN])

    def test_report_file_and_exit_code(self):
        demo.write(90, settings(TWO[:1]))
        self.assertEqual(check.report(90), 1)
        text = (paths.episode_dir(90) / "check_report.txt").read_text(encoding="utf-8")
        for word in ("PASS", "FAIL", "NOT CHECKED"):
            self.assertIn(word, text)
        self.assertEqual(check.report(91), 1)      # no settings file

    def test_film(self):
        E = demo.write(90, settings(TWO[:2], frames=96))
        for f in range(1, 97):
            (E.folder / "finals" / "s1" / "graded").mkdir(parents=True, exist_ok=True)
            scene(1, (1080, 1920)).save(E.folder / "finals" / "s1" / "graded" / f"{f:04d}.png", compress_level=1) if f < 3 else shutil.copy2(
                E.folder / "finals" / "s1" / "graded" / "0001.png", E.folder / "finals" / "s1" / "graded" / f"{f:04d}.png")
        build_audio.mix(E)
        import make_film
        film = make_film.make(E, True)
        rows = check.every(90)
        for rule in ("film: size", "film: newer", "film: no black", "film: loudness", "film: does not crackle"):
            self.assertEqual(status(rows, rule), PASS, [r for r in rows if rule in r[2]])
        plain_, last = scene(1), film.with_name("last.png")
        make_film.ff("-ss", "2.0", "-i", film, "-frames:v", "1", last)
        changed = np.abs(np.asarray(Image.open(last).convert("RGB"), int) - np.asarray(plain_, int)).max(-1) > 60
        rows_with_text = np.flatnonzero(changed.mean(1) > .01)
        self.assertTrue(len(rows_with_text) and rows_with_text.min() > 1920 * .4 and rows_with_text.max() < 1920 * .8)
        os.utime(E.path)
        self.assertEqual(status(check.every(90), "film: newer"), FAIL)


if __name__ == "__main__":
    unittest.main(verbosity=2)
