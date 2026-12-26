"""Tests of the voice tools. No graphics card, no model, no internet; needs Python 3.10+ and numpy.

  python studio/voice/tests/run_tests.py

What they prove: the tools ask the model for exactly the same thing as the original scripts that made the approved voices;
the locked files are whole; pitch reads right. What they cannot prove: how a voice sounds.
"""
import json, os, re, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOOLS = HERE.parent; REPO = TOOLS.parents[1]
sys.dont_write_bytecode = True; sys.path[:0] = [str(TOOLS), str(HERE)]
import fakes, voicelib as V, check_pitch, check_words, listening_file

SLUG = "corner-booth-to-yale"; PROJECT = REPO / "projects" / SLUG      # the example project whose approved voices are the measure
OLD = REPO / "migration/inbox/export-01/originals"; OLD2 = REPO / "migration/inbox/export-02/originals"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="voice_test_")); self.addCleanup(shutil.rmtree, self.tmp, True); self.n = 0
        self.lib = fakes.make(self.tmp / "fakes"); self.home = self.tmp / "studio_home"
        for m in (V.CLONE_MODEL, V.DESIGN_MODEL): (self.home / "models" / m).mkdir(parents=True)

    def run_py(self, script, *args, ok=True, cwd=None, **env):
        """run a script with the stand-ins; returns (printed text, model calls)"""
        self.n += 1; log = self.tmp / f"log{self.n}"; log.touch()
        e = {k: v for k, v in os.environ.items() if not k.startswith(("VOICE_", "STUDIO_"))}
        e.update(PYTHONPATH=self.lib, PYTHONDONTWRITEBYTECODE="1", FAKE_LOG=str(log), VOICE_STUDIO_HOME=str(self.home), VOICE_TOOLS=str(TOOLS), PYTHONIOENCODING="utf-8"); e.update(env)
        r = subprocess.run([sys.executable, str(script), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=e, cwd=cwd)
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr); return r.stdout + r.stderr, [json.loads(x) for x in log.read_text(encoding="utf-8").splitlines()]

    def project(self, lines, ep="ep01"):
        """a small project in the scratch folder with copies of the locked voices"""
        P = self.tmp / "demo"
        if not P.exists():
            (P / "voices").mkdir(parents=True)
            for c in ("leo", "mom"): shutil.copytree(PROJECT / "voices" / c, P / "voices" / c)
            for f in ("cast.json", "pronunciations.json"): shutil.copy(PROJECT / "voices" / f, P / "voices" / f)
        V.write_json(P / "episodes" / ep / "config.json", {"vo_lines": lines}); return P


def ep02_lines(): return json.loads((OLD2 / "studio_pipeline/config/ep02.json").read_text(encoding="utf-8"))["vo_lines"]


@unittest.skipUnless(PROJECT.exists(), "example project not here")
class LockedFiles(unittest.TestCase):
    def test_checksums(self):
        rows = [r.split("  ", 1) for r in (PROJECT / "voices/SHA256SUMS").read_text().splitlines()]
        self.assertGreaterEqual(len(rows), 13)
        for h, f in rows: self.assertEqual(V.sha256(PROJECT / "voices" / f), h, f)
        have = {f.relative_to(PROJECT / "voices").as_posix() for f in (PROJECT / "voices").rglob("*.wav") if "work" not in f.parts}
        self.assertEqual(have - {f for _, f in rows}, set(), "wav files without a checksum")

    @unittest.skipUnless(OLD.exists(), "archive not here")
    def test_same_bytes_as_the_archive(self):
        for c in ("leo", "mom", "grandpa"):
            for f in ("voice.wav", "voice.json"): self.assertEqual((PROJECT / "voices" / c / f).read_bytes(), (OLD / "VoiceStudio/voices" / c / f).read_bytes())
        for d, o in (("ep01", "ep1"), ("ep02", "ep2_v3")):
            for f in (OLD / "VoiceStudio/out" / o).glob("*.wav"): self.assertEqual(f.read_bytes(), (PROJECT / "voices/takes" / d / f.name).read_bytes())

    def test_clip_and_words_belong_together(self):
        for c, v in V.read_json(PROJECT / "voices/cast.json")["voices"].items():
            y, sr = V.read_wav(PROJECT / "voices" / c / "voice.wav"); J = V.read_json(PROJECT / "voices" / c / "voice.json"); a, b = V.speech_span(y, sr)
            self.assertEqual((J["name"], sr), (c, 24000)); self.assertLess(abs(y).max(), 1); wps = len(check_words.words(J["text"])) / (b - a)
            self.assertTrue(1.5 < wps < 5, f"{c}: {wps:.1f} words a second, transcript and clip do not fit"); self.assertIn(v["language"], ("English", "Chinese"))
            if v.get("recipe"): self.assertEqual(V.read_json(PROJECT / "voices" / v["recipe"])["text"], J["text"])

    def test_approved_lists(self):
        for f in (PROJECT / "voices/takes").glob("*/approved.json"):
            for i, l in V.read_json(f)["lines"].items():
                w = f.parent / l["file"]; self.assertEqual(V.sha256(w), l["sha256"], i); y, sr = V.read_wav(w); self.assertGreater(len(y), sr * .3)
                self.assertIn(l["status"], ("user_approved", "used_not_separately_approved"))
                if l["status"] == "user_approved": self.assertTrue(l["user_words"], i)

    def test_no_private_recording(self):
        self.assertEqual([f for f in (PROJECT / "voices").rglob("*") if re.search(r"tone_guide|user_recording|user_mad", f.name)], [])


class Pitch(unittest.TestCase):
    def test_tones(self): self.assertTrue(check_pitch.self_test())

    @unittest.skipUnless(PROJECT.exists(), "example project not here")
    def test_locked_voices(self):
        for c, hz in (("leo", 182), ("mom", 222)): self.assertAlmostEqual(check_pitch.measure(PROJECT / "voices" / c / "voice.wav")[0], hz, delta=2)

    @unittest.skipUnless(OLD.exists() and PROJECT.exists(), "archive not here")
    def test_same_numbers_as_on_the_pc(self):
        want = {m[1]: int(m[2]) for m in re.finditer(r"(?m)^(\S+)\s+(\d+) Hz", (OLD / "VoiceStudio/out/check_v3_pitch.txt").read_text())}
        for f in (OLD / "VoiceStudio/out/ep2_v3").glob("*.wav"): self.assertAlmostEqual(check_pitch.measure(f)[0], want[f.stem], delta=1)

    @unittest.skipUnless(PROJECT.exists(), "example project not here")
    def test_finds_a_much_too_deep_take(self):
        a, b = check_pitch.allowed(V.Project(SLUG), "leo"); self.assertFalse(a <= 111 <= b); self.assertTrue(a <= 184 <= b)


@unittest.skipUnless(OLD.exists() and OLD2.exists() and PROJECT.exists(), "archive not here")
class SameAsTheOriginals(Base):
    """original script and our tool, both with the stand-in model: the model calls must be equal"""

    def old_studio(self):
        R = self.tmp / "VoiceStudio"; shutil.copytree(OLD / "VoiceStudio/scripts", R / "scripts"); shutil.copytree(OLD / "VoiceStudio/voices", R / "voices")
        for d in ("out/ep1", "out/ep2_v3", "takes/accent"): (R / d).mkdir(parents=True)
        return R

    def calls(self, log, kind="clone"): return [c for c in log if kind in c]

    def test_episode_2_lines(self):
        R = self.old_studio(); _, old = self.run_py(R / "scripts/v3_lines.py", cwd=R)
        P = self.project(ep02_lines()); _, new = self.run_py(TOOLS / "make_lines.py", "--project", P, "--episode", "ep01", "--max-new-tokens", 200)
        self.assertEqual(old[0], new[0]); A, B = self.calls(old), self.calls(new); self.assertEqual((len(A), len(B)), (14, 12))
        for c in B: self.assertIn(c, A)

    def test_episode_1_lines(self):
        R = self.old_studio(); _, leo = self.run_py(R / "scripts/leo_lines.py", "ep1", cwd=R); _, mom = self.run_py(R / "scripts/mom_lines.py", "ep1:3b_mom:_z1:1", cwd=R)
        A = V.read_json(PROJECT / "voices/takes/ep01/approved.json"); P = self.project([dict(id=k, character="leo", text=v["spoken"], voice_settings=dict(language=v["language"])) for k, v in A["only_on_pc"].items()])
        V.write_json(P / "voices/pronunciations.json", {})      # Episode 1 was made before the spoken spellings existed
        _, new = self.run_py(TOOLS / "make_lines.py", "--project", P, "--episode", "ep01", "--takes", 6, "--batch", 3, "--seed", 100); self.assertEqual(self.calls(leo), self.calls(new))
        m = A["lines"]["3b_mom"]; self.project([dict(id="3b_mom", character="mom", text=m["text"], say=m["spoken"], voice_settings=dict(language=m["language"]))], ep="ep02")
        _, new = self.run_py(TOOLS / "make_lines.py", "--project", P, "--episode", "ep02", "--takes", 4, "--seed", 200); self.assertEqual(self.calls(mom), self.calls(new))

    def test_design(self):
        R = self.old_studio(); _, old = self.run_py(R / "scripts/design.py", cwd=R); P = self.project([])
        _, new = self.run_py(TOOLS / "design_voice.py", "--project", P, "--spec", PROJECT / "voices/recipes/leo.json"); self.assertEqual(self.calls(old, "design")[:10], self.calls(new, "design"))

    def test_accent(self):
        R = self.old_studio(); shutil.copy(OLD / "VoiceStudio/voices/grandpa/voice.wav", R / "takes/grandpa_clone_0.wav")      # the real base clips are only on the PC; any clip shows the calls
        _, a1 = self.run_py(R / "scripts/accent.py", cwd=R); _, a2 = self.run_py(R / "scripts/accent2.py", cwd=R); P = self.project([]); old = a1 + a2
        for c in ("mom", "grandpa"):
            S = V.read_json(PROJECT / f"voices/recipes/{c}.json"); S["base_clip"] = str(R / "voices/mom/voice.wav" if c == "mom" else R / "takes/grandpa_clone_0.wav"); V.write_json(self.tmp / "s.json", S)
            _, new = self.run_py(TOOLS / "accent_voice.py", "--project", P, "--spec", self.tmp / "s.json"); N = [x for x in new if "load" not in x]; self.assertEqual(len(N), 5)
            for x in N: self.assertIn(x, old)

    def test_convert(self):
        R = self.old_studio(); a, b, o = R / "voices/mom/voice.wav", R / "voices/leo/voice.wav", self.tmp / "o.wav"
        _, old = self.run_py(OLD / "project_backup/episode1_look/voice_tools/vc.py", f"{a},{b},{self.tmp / 'p.wav'}"); _, new = self.run_py(TOOLS / "convert_voice.py", "--source", a, "--target", b, "--out", o, CHATTERBOX_MODEL="x"); self.assertEqual(old, new); self.assertTrue(o.exists())

    def test_acted_shout(self):
        R = self.old_studio(); H = self.tmp / "H"; [(H / d).mkdir(parents=True) for d in ("own", "takes")]
        for l in "146": shutil.copy(OLD / f"VoiceStudio/voices/{'mom' if l == '4' else 'leo'}/voice.wav", H / f"own/u{l}.wav")
        s = (OLD2 / "voice_tools/mad_voice_ep3/own2.py").read_text(encoding="utf-8")
        s = s.replace("D:/AI slop for claude/VoiceStudio/scripts", R.joinpath("scripts").as_posix()).replace("D:/AI slop for claude/render_work/swarm/look4/E3_v3/scream", H.as_posix()); self.assertNotIn("AI slop", s); (self.tmp / "own2.py").write_text(s, encoding="utf-8")
        _, old = self.run_py(self.tmp / "own2.py", "v", 5, "4=0,0.3,0B"); say = re.search(r'"4": "([^"]+)"', s)[1]
        P = self.project([dict(id="4_leo", character="leo", text="x", say="Twelve minutes. Six hundred fifty words. Zero backspace. Pure fucking Shakespeare. I literally told New Haven to build my statue.", voice_settings=dict(language="English"))])
        arg = ("--project", P, "--episode", "ep01", "--line", "4_leo", "--say", say, "--acting", H / "own/u4.wav", "--acting-text", say, "--shares", "0,0.3,0B")
        _, new = self.run_py(TOOLS / "act_line.py", *arg); self.assertEqual(self.calls(old), self.calls(new))
        shutil.copy(H / "own/u4.wav", P / "u4.wav"); t, _ = self.run_py(TOOLS / "act_line.py", *arg, "--acting", P / "u4.wav", "--dry-run", ok=False); self.assertIn("stay outside", t)
        t, _ = self.run_py(TOOLS / "act_line.py", *arg, "--say", "OTHER WORDS", ok=False); self.assertIn("changes the script", t)

    def test_spoken_spelling_same_as_the_builder(self):
        sys.path.append(str(REPO / "studio/pipeline/lib"))
        try: import manifest as M
        except ImportError: self.skipTest("episode builder not here")
        P = V.Project(SLUG); W = M.pronunciations(str(PROJECT))
        for t in ("Two General Tso's, extra bao. AP Calc!", "a Crab Rangoon", "HUD, baobab, AP Physics."): self.assertEqual(P.spoken(t), M.spoken(t, W))


@unittest.skipUnless(PROJECT.exists() and OLD2.exists(), "example project not here")
class Working(Base):
    def test_dry_run_needs_nothing(self):
        P = self.project(ep02_lines()); t, log = self.run_py(TOOLS / "make_lines.py", "--project", P, "--episode", "ep01", "--dry-run", VOICE_STUDIO_HOME="/does/not/exist")
        self.assertEqual(log, []); self.assertIn("哎呀", t); self.assertIn("seed 301", t); self.assertFalse((P / "voices/work").exists())

    def test_missing_voice_stops(self):
        P = self.project([dict(id="1", character="customer1", text="Hey!")]); t, log = self.run_py(TOOLS / "make_lines.py", "--project", P, "--episode", "ep01", ok=False); self.assertIn("no locked voice for: customer1", t); self.assertEqual(log, [])

    def test_bleep_needs_say(self):
        P = self.project([dict(id="1", character="leo", text="What the f—[BLEEP]—k?")]); t, _ = self.run_py(TOOLS / "make_lines.py", "--project", P, "--episode", "ep01", "--dry-run", ok=False); self.assertIn("'say'", t)

    def test_whole_round(self):
        L = ep02_lines()[:2]; P = self.project(L); a = ("--project", P, "--episode", "ep01"); T = TOOLS
        self.run_py(T / "make_lines.py", *a); W = P / "voices/work/ep01"; self.assertEqual(len(list(W.glob("*.wav"))), 16); self.assertEqual((P / "voices/work/.gitignore").read_text(), "*\n")
        _, log = self.run_py(T / "make_lines.py", *a); self.assertEqual(log, [], "a second start must keep finished takes")
        heard = json.dumps({"1_mom_t1.wav": "dishes now", "2_leo_t1.wav": "10 minutes, words left."}); t, _ = self.run_py(T / "check_words.py", *a, FAKE_HEARD=heard)
        self.assertRegex(t, r"1_mom_t1 .*words 100%"); self.assertRegex(t, r"2_leo_t1 .*not heard: eight")
        t, _ = self.run_py(T / "check_pitch.py", *a); self.assertIn("2_leo_t1", t); before = V.sha256(W / "1_mom_t3.wav")
        self.run_py(T / "listening_file.py", *a, "--pick", "2_leo=t1,t4", "--pick", "1_mom=t3"); n = (W / "listen/ep01_voices.txt").read_text(encoding="utf-8"); self.assertLess(n.index("1_mom"), n.index("2_leo A")); self.assertIn("2_leo B", n); self.assertEqual(before, V.sha256(W / "1_mom_t3.wav"))
        t, _ = self.run_py(T / "make_lines.py", *a, "--approve", "1_mom", W / "1_mom_t3.wav", ok=False); self.assertIn("--user-words", t)
        t, _ = self.run_py(T / "make_lines.py", *a, "--approve", "1_mom", W / "1_mom_t3.wav", "--user-words", "yes B"); self.assertIn("--use 1_mom", t)
        k = P / "voices/takes/ep01"; self.assertEqual(V.sha256(k / "1_mom_t3.wav"), before); self.assertEqual(V.read_json(k / "approved.json")["lines"]["1_mom"]["user_words"], "yes B"); self.assertIn(before, (P / "voices/SHA256SUMS").read_text())
        t, _ = self.run_py(T / "make_lines.py", *a, "--status"); self.assertIn("user_approved: 1_mom_t3.wav", t); self.run_py(T / "listening_file.py", *a, "--approved")
        L[0]["text"] = "Trash. Right now."; self.project(L); t, _ = self.run_py(T / "make_lines.py", *a, "--status"); self.assertIn("OTHER WORDS", t)
        t, _ = self.run_py(T / "make_lines.py", *a, "--approve", "1_mom", W / "1_mom_t2.wav", "--user-words", "x", ok=False); self.assertIn("other words", t)
        _, log = self.run_py(T / "make_lines.py", *a); self.assertEqual(sum("clone" in c for c in log), 2); self.assertEqual(len(list(W.glob("old/*/*.wav"))), 8, "old takes are moved aside, not deleted")
        self.run_py(T / "make_lines.py", *a, "--approve", "1_mom", W / "1_mom_t3.wav", "--user-words", "new words fine"); self.assertEqual(len(V.read_json(k / "approved.json")["replaced"]), 1, "a second approval of the same take number must work and keep the first"); self.assertEqual(len(list(k.glob("1_mom_t3*.wav"))), 2)

    def test_only_as_many_takes_as_needed(self):
        L = [dict(id="1_mom", character="mom", text="Dishes now.", at="s1"), dict(id="2_leo", character="leo", text="Ten minutes, two words left.", at="s1"), dict(id="3_leo", character="leo", text="Quiet please.", at="s1")]
        P = self.project(L); a = ("--project", P, "--episode", "ep01", "--takes", 8, "--enough", 3)
        good = {f"1_mom_t{k}.wav": "dishes now" for k in range(1, 9)}; good.update({f"2_leo_t{k}.wav": "ten minutes two words left" for k in (2, 5, 6)})
        t, calls = self.run_py(TOOLS / "run_takes.py", *a, FAKE_HEARD=json.dumps(good)); n = lambda c, w: sum(len(x["clone"]) for x in c if "clone" in x and x["clone"][0].startswith(w))
        self.assertEqual((n(calls, "Dishes"), n(calls, "Ten"), n(calls, "Quiet")), (4, 6, 8), t); self.assertIn("NO TAKE PASSED", t); self.assertIn("18 takes instead of 24", t)
        t, calls = self.run_py(TOOLS / "run_takes.py", *a, "--line", "1_mom", "--line", "2_leo", FAKE_HEARD=json.dumps(good)); self.assertEqual(calls, [], t)      # nothing is made twice
        L[0]["text"] = "Dishes later."; self.project(L); t, calls = self.run_py(TOOLS / "run_takes.py", *a, "--line", "1_mom", "--line", "2_leo", FAKE_HEARD=json.dumps({k: v.replace("now", "later") for k, v in good.items()}))
        self.assertEqual((n(calls, "Dishes"), n(calls, "Ten")), (4, 0), t)      # changed words: only this line, all takes new
        self.assertTrue(list((P / "voices/work/ep01/old").rglob("1_mom_t1.wav")))

    def test_acting_clip_keeps_the_speaker(self):
        l = dict(id="1_leo", character="leo", text="Dishes now.", at="s1", voice_settings=dict(language="English")); P = self.project([l]); a = ("--project", P, "--episode", "ep01", "--takes", 2, "--batch", 2)
        _, calls = self.run_py(TOOLS / "make_lines.py", *a); plain = next(c for c in calls if "clone" in c)["prompt"][0]
        l["voice_settings"]["acting"] = dict(file="voices/mom/voice.wav", text="other words"); self.project([l]); _, calls = self.run_py(TOOLS / "make_lines.py", *a); act = next(c for c in calls if "clone" in c)["prompt"][0]
        self.assertEqual(act[0], "other words"); self.assertNotEqual(act[1], plain[1]); self.assertEqual(act[2], plain[2])
        l["voice_settings"]["acting"]["file"] = "gone.wav"; self.project([l]); t, _ = self.run_py(TOOLS / "make_lines.py", *a, ok=False); self.assertIn("gone.wav was not found", t)

    def test_lock_a_new_voice(self):
        P = self.project([]); src = PROJECT / "voices/grandpa/voice.wav"; a = ("--project", P, "--name", "cop", "--take", src, "--text", "Yale is good.", "--language", "English", "--user-words", "number 2")
        self.run_py(TOOLS / "lock_voice.py", *a); self.assertEqual(V.sha256(P / "voices/cop/voice.wav"), V.sha256(src)); C = V.read_json(P / "voices/cast.json"); self.assertIn("cop", C["voices"]); self.assertNotIn("cop", C["no_voice_yet"])
        self.run_py(TOOLS / "lock_voice.py", *a, ok=False); self.run_py(TOOLS / "lock_voice.py", *a, "--replace"); self.assertEqual(len(list((P / "voices/unused").iterdir())), 1)

    def test_card_lock_is_used_once(self):
        P = self.project(ep02_lines()[:1]); _, log = self.run_py(TOOLS / "make_lines.py", "--project", P, "--episode", "ep01", VOICE_GPU_LOCK="env LOCKED=1"); self.assertEqual(sum("clone" in c for c in log), 2)

    def test_listening_levels(self):
        o = self.tmp / "l.wav"; listening_file.build([("1", "", PROJECT / "voices/leo/voice.wav"), ("2", "", PROJECT / "voices/mom/voice.wav")], o); y, sr = V.read_wav(o); n = len(V.read_wav(PROJECT / "voices/leo/voice.wav")[0])
        self.assertAlmostEqual(listening_file.loud(y[:n], sr), listening_file.loud(y[n + int(.8 * sr):], sr), delta=.1); self.assertLess(abs(y).max(), .9)

    def test_numbers(self):
        self.assertEqual(check_words.compare("Six hundred fifty words in twelve minutes", "650 words in 12 minutes."), (100, [])); self.assertEqual(check_words.words("375 degrees"), "three hundred seventy five degrees".split())


if __name__ == "__main__": unittest.main(verbosity=1)
