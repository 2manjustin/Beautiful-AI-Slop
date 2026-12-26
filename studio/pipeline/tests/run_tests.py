"""run_tests.py          all tests, no network, no paid tool, no graphics card, invented pictures and tones
   run_tests.py --long   also mixes the whole sound of ep02, ep03 and ep04 with the original and the ported code and compares every sample (some minutes)"""
import json, os, shutil, signal, subprocess, sys, tempfile, time, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.dirname(HERE); REPO = os.path.dirname(os.path.dirname(PIPE)); sys.dont_write_bytecode = True
sys.path[:0] = [HERE, PIPE, PIPE + "/lib"]
import synthetic as S
ORIGINAL = REPO + "/migration/inbox/export-02/originals/studio_pipeline"; LONG = "--long" in sys.argv; REF = f"{S.SERIES}/{S.EP}"
J = lambda p: json.load(open(p, encoding="utf-8"))


def run(e, script, *a): p = subprocess.run([sys.executable, "-X", "utf8", f"{PIPE}/{script}", *a], env=e, capture_output=True, text=True, encoding="utf-8"); return p.returncode, p.stdout + p.stderr
def probe(f, *a): return subprocess.run(["ffprobe", "-v", "error", *a, "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(c): c.root = tempfile.mkdtemp(prefix="studio_test_"); c.env = S.env(c.root); c.setup()
    @classmethod
    def setup(c): pass
    @classmethod
    def tearDownClass(c): shutil.rmtree(c.root, ignore_errors=True)
    def ok(self, script, *a, env=None): code, out = run(env or self.env, script, *a); self.assertEqual(code, 0, out); return out
    def fails(self, text, script, *a, env=None):
        code, out = run(env or self.env, script, *a); self.assertNotEqual(code, 0, out); self.assertIn(text, out); self.assertNotIn("Traceback", out); return out


class Settings(Base):
    def test_errors_are_clear(self):
        S.write(self.root + "/bad.json", dict(ffmpg="x")); self.fails("unknown setting ffmpg", "lib/machine.py", env=dict(self.env, STUDIO_MACHINE=self.root + "/bad.json"))
        self.fails("there is no file /nowhere/ffmpeg", "lib/machine.py", env=dict(self.env, STUDIO_FFMPEG="/nowhere/ffmpeg"))
        self.fails("there is no file /nowhere/font.ttf", "lib/machine.py", env=dict(self.env, STUDIO_FONT_SEMI="/nowhere/font.ttf"))
        self.fails("ffmpeg was not found", "lib/machine.py", env=dict(self.env, PATH="/nowhere"))
        self.assertIn('voice_python    "/from/env"', self.ok("lib/machine.py", env=dict(self.env, STUDIO_VOICE_PYTHON="/from/env")))
    def test_example_is_valid(self):
        import machine
        d = J(PIPE + "/machine.example.json"); self.assertEqual({k for k in d if not k.startswith("_")}, set(machine.DEFAULT))


class NewEpisode(Base):
    def test_new_episode(self):
        self.fails("there is no series", "new_episode.py", "kites/ep07"); T = f"{self.root}/projects/_template/episodes/ep00"; S.write(T + "/config.json", {}); open(T + "/script.md", "w").write("# Script\n"); os.makedirs(self.root + "/projects/kites")
        self.ok("new_episode.py", "kites/ep07", "--title", 'The "red" kite'); E = self.root + "/projects/kites/episodes/ep07"; d = J(E + "/config.json"); self.assertEqual((d["episode"], d["title"]), (7, 'The "red" kite')); self.assertTrue(os.path.exists(E + "/script.md"))
        self.fails("already exists", "new_episode.py", "kites/ep07"); out = self.fails("still to fill in: vo_lines[1_TODO].text", "check_config.py", "kites/ep07"); self.assertNotIn("unknown field", out)
        t = open(E + "/config.json", encoding="utf-8").read().replace("TODO character", "ann").replace("TODO", "x"); open(E + "/config.json", "w", encoding="utf-8").write(t); self.ok("check_config.py", "ep07")


    @unittest.skipUnless(os.path.isdir(REPO + "/projects/_template/episodes"), "no blank project in this repository")
    def test_fits_the_blank_project(self):
        R = self.root + "/projects2"; shutil.copytree(REPO + "/projects/_template", R + "/_template"); shutil.copytree(REPO + "/projects/_template", R + "/fresh"); e = dict(self.env, STUDIO_PROJECTS_ROOT=R)
        self.ok("new_episode.py", "fresh/ep01", "--title", "One", env=e); self.ok("new_episode.py", "fresh/ep12", "--title", "Twelve", env=e); have = set(os.listdir(R + "/_template/episodes/ep01")) | {"config.json"}
        self.assertTrue(have <= set(os.listdir(R + "/fresh/episodes/ep12"))); self.assertIn("Episode 12: Twelve", open(R + "/fresh/episodes/ep12/README.md", encoding="utf-8").read()); self.assertFalse(os.path.exists(REPO + "/projects/_template/episodes/ep01/config.json"), "two blank settings files")


class Checker(Base):
    @classmethod
    def setup(c): c.P, c.E, _ = S.series(c.root, pictures=False, voices=False)
    def test_good(self): self.assertIn("0 faults, 0 notes", self.ok("check_config.py", REF, "--final"))
    def test_each_problem_is_named(self):
        import check_config, machine; keep = dict(os.environ); os.environ.update(self.env); machine._seen.clear()
        def broken(change, text, final=False, note=False):
            d = S.config(); change(d); f = self.E + "/config.json"; S.write(f, d); c = check_config.Check(REF, final); got = c.notes if note else c.faults
            self.assertTrue(any(text in t for t in got), f"{text!r} not in {got}")
        try:
            for change, text in [
                (lambda d: d["shots"][0].pop("frames"), "shot a: 'frames' is missing"), (lambda d: d["shots"][1].update(id="a"), "used twice"), (lambda d: d["shots"][0].update(frames=2000), "add up to"),
                (lambda d: d["sfx"][0].update(sound="vine_bom"), "did you mean 'vine_boom'"), (lambda d: d["sfx"][0].update(at="a.dropp"), "no beat 'dropp'"), (lambda d: d["sfx"][0].update(at="z9"), "neither a shot nor a voice line"),
                (lambda d: d["sfx"][1].update(at="2_gull:banana"), "names the word 'banana'"), (lambda d: d["sfx"][2].pop("until"), "need 'until'"), (lambda d: d["music"][0].update(style="polka"), "unknown style"), (lambda d: d["music"][0].update({"from": "d.end"}), "before it starts"),
                (lambda d: d["vo_lines"][0].pop("character"), "'character' is missing"), (lambda d: d["vo_lines"][0].update(text="Say f—[BLEEP]—k now"), "'say'"), (lambda d: d["vo_lines"][0].update(caption="Other"), "'caption' and 'text' differ"),
                (lambda d: d["vo_lines"][0].update(text="快点 now"), "captions are always English"), (lambda d: d["vo_lines"][0].update(approval=dict(status="maybe")), "approval status"), (lambda d: d["vo_lines"][0].update(avoid_takes=[dict(take="1_keeper.wav", why="noise")]), "avoid_takes"),
                (lambda d: d["hud_states"][0].update(color="mauve"), "unknown colour"), (lambda d: d.update(size=[1920, 1080]), "size must be"), (lambda d: d.pop("open_loop"), "open_loop is missing"), (lambda d: d["captions"].update(overrides=[dict(line="x")]), "captions.overrides"), (lambda d: d["shots"][0].update(lines=["nope"]), "'nope', which does not exist")]: broken(change, text)
            broken(lambda d: d["shots"][0].update(framse=3), "did you mean 'frames'", note=True); broken(lambda d: d["shots"][0].update(hold="wrong hat"), "on hold", True); broken(lambda d: d["shots"][0].update(approval=dict(status="rejected")), "rejected", True)
            broken(lambda d: d["sfx"][0].update(gain="loud"), "'gain' must be a number"); broken(lambda d: d["vo_lines"][0].update(approval=dict(status="pending")), "not approved these voice lines yet: 1_keeper", True, True)
            text = json.dumps(S.config()).replace("\n", "\r\n"); open(self.E + "/config.json", "w", encoding="utf-8-sig").write(text); self.assertEqual(check_config.Check(REF).faults, [])      # Windows Notepad writes a mark at the start
            open(self.E + "/config.json", "w").write('{"title": "x",}'); self.assertIn("not valid JSON", check_config.Check(REF).faults[0])
        finally: os.environ.clear(); os.environ.update(keep); machine._seen.clear(); S.write(self.E + "/config.json", S.config())


class Film(Base):
    """config -> sound -> captions and HUD -> preview -> final -> check, with invented material"""
    @classmethod
    def setup(c): c.P, c.E, c.media = S.series(c.root); c.B = f"{c.root}/build/{REF}"
    def test_1_missing_voice(self):
        a, b = f"{self.P}/voices/takes/2_gull.wav", self.root + "/gone.wav"; os.rename(a, b)
        try: out = self.fails("these lines have no voice yet: 2_gull.", "render_episode.py", REF, "--preview"); self.assertIn("voices/takes/2_gull.wav, was not found", out); self.fails("no approved voice for 'gull'", "build_audio.py", REF, "--make-voices"); self.assertFalse(os.path.exists(self.B + "/preview.mp4"))
        finally: os.rename(b, a)
    def test_2_preview_and_missing_picture(self):
        a = f"{self.media}/pictures/c/graded/0010.png"; os.rename(a, a + ".gone")
        try:
            out = self.ok("render_episode.py", REF, "--preview"); self.assertRegex(out, r"c +2\.00 s +24 frames +CARD"); self.assertIn("540,960", probe(self.B + "/preview.mp4", "-select_streams", "v", "-show_entries", "stream=width,height"))
            self.fails("all pictures finished: 3 of 4; open: c", "render_episode.py", REF, "--final"); self.assertFalse(os.path.exists(f"{self.B}/final/{S.EP}.mp4"))
            T = f"{self.media}/tests/c/try1/motion"; S.shot(T, 2, (20, 120, 60), size=(270, 480)); out = self.ok("render_episode.py", REF, "--preview"); self.assertRegex(out, r"c +2\.00 s +24 frames +test"); self.assertIn("1 of 4 shots made new", out)      # a low test render replaces the grey card
        finally: os.rename(a + ".gone", a)
        k = f"{self.media}/pictures/b/check.json"; S.write(k, dict(ok=False)); self.fails("open: b", "render_episode.py", REF, "--final"); S.write(k, dict(ok=True))
        S.shot(f"{self.media}/pictures/b/graded", 1, (80, 70, 100), 1, (540, 960)); self.fails("a final needs 1080x1920", "render_episode.py", REF, "--final"); S.shot(f"{self.media}/pictures/b/graded", 1, (80, 70, 100))
    def test_3_killed_final_goes_on(self):
        F = f"{self.B}/final"; shutil.rmtree(F, ignore_errors=True); group = dict(start_new_session=True) if os.name != "nt" else {}
        p = subprocess.Popen([sys.executable, "-X", "utf8", PIPE + "/render_episode.py", REF, "--final"], env=self.env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **group); t = time.time()
        while not os.path.exists(F + "/b.mkv.json") and time.time() - t < 60 and p.poll() is None: time.sleep(.02)
        self.assertIsNone(p.poll(), "ended before it could be stopped"); os.killpg(p.pid, signal.SIGKILL) if group else p.kill(); p.wait(); done = [i for i in "abcd" if os.path.exists(f"{F}/{i}.mkv.json")]; self.assertEqual(done, ["a", "b"]); self.assertFalse(os.path.exists(f"{F}/{S.EP}.mp4"))
        old = {i: os.path.getmtime(f"{F}/{i}.mkv") for i in done}; out = self.ok("render_episode.py", REF, "--final"); self.assertIn("2 of 4 shots made new", out); self.assertIn("sound: nothing changed, kept", out); self.assertEqual(old, {i: os.path.getmtime(f"{F}/{i}.mkv") for i in done})
        self.assertRegex(out, rf"CHECK {REF}: OK, 0 faults"); type(self).out = out
    def test_4_finished_file(self):
        f = f"{self.B}/final/{S.EP}.mp4"; n = 4 * S.FRAMES; self.assertEqual(probe(f, "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames"), f"1080,1920,24/1,{n}")
        for s in "va": self.assertAlmostEqual(float(probe(f, "-select_streams", s, "-show_entries", "stream=duration")), n / 24, delta=.05)
        import sound_kit as K; I, P = K.measure(f"{self.B}/audio/mix.wav"); self.assertAlmostEqual(I, -14, delta=.5); self.assertLessEqual(P, -1.0); I, P = K.measure(f); self.assertAlmostEqual(I, -14, delta=.7)
        self.assertTrue(os.path.getsize(f"{self.B}/final/{S.EP}_phone.mp4") < 30e6); self.assertTrue(all(w["music_peak"] < 1e-4 for w in J(self.B + "/audio/report.json")["mute_windows"]))
    def test_5_captions_follow_the_words(self):
        t = open(f"{self.B}/final/{S.EP}.srt", encoding="utf-8").read().strip().split("\n\n"); W = {l["id"]: l["words"] for l in J(self.B + "/audio/timing.json")["lines"]}; sec = lambda s: sum(float(x) * k for x, k in zip(s.replace(",", ".").split(":"), (3600, 60, 1)))
        Q = [(*map(sec, b.split("\n")[1].split(" --> ")), b.split("\n")[2]) for b in t]; self.assertEqual(" ".join(q[2] for q in Q), "Not my letter. Then READ IT!")
        self.assertAlmostEqual(Q[0][0], W["1_keeper"][0][1] - .04, delta=.002); self.assertAlmostEqual(W["1_keeper"][0][1], 1.05, delta=.001); read = next(q for q in Q if "READ" in q[2]); self.assertLessEqual(read[0], W["2_gull"][1][1]); self.assertTrue(all(b > a for a, b, _ in Q)); self.assertTrue(all(x[1] <= y[0] + .001 for x, y in zip(Q, Q[1:])))
        from PIL import Image; p = self.root + "/still.png"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.3", "-i", f"{self.B}/final/{S.EP}.mp4", "-frames:v", "1", p], check=True); im = Image.open(p).convert("L").crop((140, 1330, 940, 1500)); self.assertGreater(im.getextrema()[1], 235, "no white caption in the picture")
    def test_6_only_what_changed(self):
        self.assertIn("0 of 4 shots made new", self.ok("render_episode.py", REF, "--final")); d = S.config(); d["hud_states"][0]["title"] = "MAIL: 2/2"; S.write(self.E + "/config.json", d); self.assertIn("1 of 4 shots made new", self.ok("render_episode.py", REF, "--final"))
    def test_7_new_take(self):
        f = f"{self.P}/voices/takes/1_other.wav"; S.voice(f, "Not my letter.", 3); self.ok("build_audio.py", REF, "--use", "1_keeper", f); l = J(self.E + "/config.json")["vo_lines"][0]; self.assertEqual(l["import_from"], "voices/takes/1_other.wav"); self.fails("needs a line id", "build_audio.py", REF, "--use", "nobody", f)
        S.write(f[:-4] + ".json", dict(words=[["Wrong", 0, 1]])); self.fails("are not the words of line", "build_audio.py", REF, "--use", "2_gull", f)
    def test_7b_take_map(self):
        d = S.config(); l = d["vo_lines"][0]; l.update(take="unknown name"); l.pop("import_from"); l.pop("approval"); S.write(self.E + "/config.json", d); T = f"{self.P}/voices/takes/{S.EP}"; S.voice(T + "/best.wav", l["text"], 2); S.write(T + "/approved.json", dict(lines={"1_keeper": dict(file="best.wav", status="user_approved", user_words="this one")}))
        self.assertRegex(self.ok("build_audio.py", REF, "--lines"), "1_keeper +keeper +TAKE"); self.assertIn("1_keeper: 0.82 s", self.ok("build_audio.py", REF)); self.ok("handoff.py", REF); self.assertEqual(J(self.B + "/handoff.json")["lines"][0]["approval"]["user_words"], "this one"); shutil.rmtree(T)
    def test_7c_voice_program_is_started(self):
        f = self.root + "/fake_voice"; open(f, "w").write(f"""#!{sys.executable}
import json, sys; sys.path.insert(0, {HERE!r}); import synthetic as S; j = json.load(open(sys.argv[-1])); assert j["text"] == "Then READ IT!" and j["language"] == "English" and j["voice_dir"].endswith("/voices/gull"), j
for k in range(j["n"]): S.voice(j["out"] + str(k + 1) + ".wav", j["text"], k)
"""); os.chmod(f, 0o755); V = self.P + "/voices/gull"; S.voice(V + "/voice.wav", "a b"); S.write(V + "/voice.json", dict(text="a b")); S.write(self.E + "/config.json", S.config())
        e = dict(self.env, STUDIO_VOICE_STUDIO=self.root, STUDIO_VOICE_PYTHON=f); self.assertIn("2_gull_t2.wav", self.ok("build_audio.py", REF, "--reroll", "2_gull", "2", env=e)); self.ok("build_audio.py", REF, "--reroll", "2_gull", "1", env=dict(e, STUDIO_GPU_LOCK="/usr/bin/env", STUDIO_VOICE_COMMAND='["{gpu_lock}", "{voice_python}", "{script}", "{job}"]'))
        self.fails("'gpu_lock' is missing", "build_audio.py", REF, "--reroll", "2_gull", env=dict(e, STUDIO_VOICE_COMMAND='["{gpu_lock}", "{voice_python}"]'))
    def test_7d_bank(self):
        S.write(self.P + "/bank.json", dict(refs=dict(stamp="episodes/ep01/art/stamp.png", later=None), reactions=dict(smug=dict([("from", f"{S.EP}/pictures/c/graded"), ("first", 3), ("frames", 12)])))); out = self.ok("bank.py", S.SERIES); self.assertRegex(out, "stamp +ready"); self.assertRegex(out, "later +WAITING"); self.assertRegex(out, "smug +0.50 s +ready"); self.assertEqual(len(os.listdir(f"{self.root}/media/{S.SERIES}/bank/reactions/smug")), 12)
    def test_7e_cut_off_and_overlapping_lines(self):
        try:
            d = S.config(); d["vo_lines"][1]["at"] = "d.end-0.3"; S.write(self.E + "/config.json", d); self.fails("every line ends before the film ends", "render_episode.py", REF, "--final")
            d = S.config(); d["vo_lines"][1].update(at="1_keeper.start+0.3", character="keeper"); S.write(self.E + "/config.json", d); self.fails("lines do not talk over each other", "render_episode.py", REF, "--final")
        finally: S.write(self.E + "/config.json", S.config())
    def test_7f_failed_take_leaves_the_settings_alone(self):
        f = f"{self.P}/voices/takes/bad.wav"; S.voice(f, "Not my letter.", 3); S.write(f[:-4] + ".json", dict(words=[["Wrong", 0, 1]])); old = open(self.E + "/config.json", "rb").read(); self.fails("as before", "build_audio.py", REF, "--use", "1_keeper", f); self.assertEqual(open(self.E + "/config.json", "rb").read(), old)
    def test_7g_pause_is_said(self):
        S.write(self.P + "/STATE.json", dict(pause=dict(paused=True, resume_word="continue"))); p = f"{self.media}/pictures/c/graded/0010.png"; os.rename(p, p + ".gone")
        try: self.assertIn("PAUSED", run(self.env, "render_episode.py", REF, "--final")[1])
        finally: os.rename(p + ".gone", p); os.remove(self.P + "/STATE.json")
    def test_8_handoff(self):
        S.write(self.E + "/config.json", S.config()); self.ok("handoff.py", REF); d = J(self.B + "/handoff.json"); b = d["shots"][1]; self.assertEqual((b["speaker"], b["expressions"], b["approval"]["status"]), ("keeper", {"keeper": "tired"}, "approved")); s = next(x for x in b["spoken"] if x["line"] == "1_keeper"); self.assertAlmostEqual(s["words"][0][1], .05, delta=.002)
        l = d["lines"][0]; self.assertTrue(l["voice_ready"] and l["on_camera"] and os.path.exists(l["file"])); self.assertEqual(l["spoken"], "Not my let-ter."); self.assertAlmostEqual(l["speech_seconds"], .82, delta=.01); self.assertEqual(d["shots"][0]["hud"][0]["title"], "MAIL: 1/2")


@unittest.skipUnless(os.path.isdir(ORIGINAL), "the original code in migration/inbox is not there")
class SameAsOriginal(Base):
    """the untouched code of export-02 and the ported code get the same settings files and the same invented voices"""
    @classmethod
    def setup(c):
        c.O = c.root + "/original"; shutil.copytree(ORIGINAL, c.O); [os.makedirs(f"{c.O}/assets/{d}", exist_ok=True) for d in ("sfx_own", "voice_cache")]; os.makedirs(c.O + "/build", exist_ok=True); P = c.root + "/projects/old"
        os.makedirs(P + "/voices"); shutil.copy(ORIGINAL + "/pronunciations.json", P + "/voices/"); shutil.copy(ORIGINAL + "/templates/captions.json", P)
        for e in ("ep02", "ep03", "ep04"): os.makedirs(f"{P}/episodes/{e}"); shutil.copyfile(f"{ORIGINAL}/config/{e}.json", f"{P}/episodes/{e}/config.json")
        c.env.update(STUDIO_WHISPER_PYTHON=sys.executable, STUDIO_PATH_MAP=json.dumps({"D:/AI slop for claude": c.root + "/pc"})); S.shot(c.root + "/pic", 1, (90, 60, 50), 1)
    def both(self, e, *more):
        import glob; f = next(iter(glob.glob("/usr/share/fonts/**/DejaVuSans-Bold.ttf", recursive=True)), None) if os.name != "nt" else None; same = dict(self.env, STUDIO_FONT_SEMI=f, STUDIO_FONT_BOLD=f) if f else self.env      # without Segoe the original falls back to this font, the newer code to Inter
        a, b = f"{self.root}/{e}_old.json", f"{self.root}/{e}_new.json"; P = [subprocess.Popen([sys.executable, "-X", "utf8", HERE + "/dump_state.py", code, ref, out, *more], env=same, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) for code, ref, out in ((self.O + "/scripts", e, a), (PIPE, "old/" + e, b))]
        for p in P: out = p.communicate()[0]; self.assertEqual(p.returncode, 0, out[-3000:])
        a, b = J(a), J(b); self.assertEqual(set(a), set(b)); [self.assertEqual(a[k], b[k], f"{e}: {k}") for k in a]; return a
    def test_timing_captions_hud(self):
        for e, n in (("ep02", 1031), ("ep03", 983), ("ep04", 1080)): a = self.both(e, "frame", self.root + "/pic/0001.png"); self.assertEqual(a["frames"], n); self.assertTrue(a["captions"] and a["hud"] and a["pixels"])
    def test_old_files_pass_the_check(self):
        for e in ("ep02", "ep03", "ep04"): out = self.ok("check_config.py", "old/" + e, "--final"); self.assertIn("0 faults", out); self.assertNotIn("unknown field", out)
    def test_old_paths_are_mapped(self):
        f = f"{self.root}/pc/render_work/swarm/look4/E2_v3/finals/s1/graded"; S.shot(f, 0, (9, 9, 9), 36); self.assertRegex(self.ok("handoff.py", "old/ep02"), "s1 "); d = J(self.root + "/build/old/ep02/handoff.json"); self.assertEqual(d["shots"][0]["pictures"], f)
    def test_sound_sample_by_sample(self):
        d = S.config(); d["sfx"][1]["sound"] = "keys"; d["graphics"] = []; S.write(self.O + "/config/mini.json", d); S.write(self.root + "/projects/old/episodes/mini/config.json", d); a = self.both("mini", "mix"); self.assertEqual(len(a["audio"]), 3)
    @unittest.skipUnless(LONG, "only with --long")
    def test_whole_sound_of_the_old_episodes(self):
        for e in ("ep02", "ep03", "ep04"): print(e, self.both(e, "mix")["report"]["lufs"], "LUFS, same samples")


if __name__ == "__main__":
    if "--long" in sys.argv: sys.argv.remove("--long")
    t = time.time(); r = unittest.main(exit=False, verbosity=2, warnings="ignore"); print(f"{time.time() - t:.0f} s"); sys.exit(not r.result.wasSuccessful())
