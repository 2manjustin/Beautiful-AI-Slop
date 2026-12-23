"""The whole service with painted stand-in pictures for a small fake episode 5: crash, freeze, damaged file, killed service, repair.
The colour finish, the video and the check are the real ones. About 2 minutes."""
import json, os, subprocess, sys, threading, time, unittest
from common import Case, FARM, PIPE

import farm, finals, paths, store

TWO = dict(PC=dict(batch=3), PC2=dict(enabled=True, kind="local", lock="gpu2", batch=3))


class Final(Case):
    def test_only_a_matching_check_counts(self):
        """The real case h3a: all frames there, no video, no check, and it still counted as final."""
        F = self.episode(shots=["s1"], frames=4)
        self.release("s1", frames=4)
        self.assertEqual(finals.is_final(5, "s1"), (False, "no check"))
        self.settings(computers=TWO)
        code, out = self.farm(5, "run", "s1", "go")
        self.assertEqual(code, 0, out)
        self.assertEqual(finals.is_final(5, "s1"), (True, "final"))
        d = F / "s1"
        check, video, picture = d / "check.json", d / "s1.mp4", d / "graded" / "0002.png"

        def without(p, text):
            q = p.with_name("kept_aside")
            p.rename(q)
            self.assertIn(text, finals.is_final(5, "s1")[1])
            q.rename(p)
        without(video, "no video")
        without(picture, "1 frames missing")
        without(check, "no check")
        self.old_program_said_final(d, check)
        keep = picture.read_bytes()
        picture.write_bytes((d / "graded" / "0003.png").read_bytes())
        self.assertIn("pictures were changed", finals.is_final(5, "s1")[1])
        picture.write_bytes(keep)
        k = store.load(check)
        for change, text in ((dict(ok=False), "found something"), (dict(scene="0" * 32), "another scene"),
                             (dict(pictures=None), "pictures were changed")):
            store.save(check, dict(k, **change))
            self.assertIn(text, finals.is_final(5, "s1")[1])
        store.save(check, k)
        rel = store.load(d / "release.json")
        store.save(d / "release.json", dict(rel, code="0123456789"))
        self.assertIn("another scene", finals.is_final(5, "s1")[1])
        store.save(d / "release.json", rel)
        self.assertIn("episode wants 5", finals.is_final(5, "s1", 5)[1])
        self.assertTrue(finals.is_final(5, "s1")[0])

    def old_program_said_final(self, d, check):
        lib = PIPE.parent / "blender-kit/scripts/studio/scripts"
        if not (lib / "render_episode.py").exists():
            return
        code = (f"import sys; sys.dont_write_bytecode = True; sys.path[:0] = [{str(lib)!r}, {str(lib / 'lib')!r}]; import render_episode as R; "
                f"print(R.pictures(dict(id='s1', frames=4, pictures=dict(final={str(d / 'graded')!r})), True)[1])")
        kept = check.rename(check.with_name("kept_aside"))
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", code], capture_output=True, text=True)
        kept.rename(check)
        self.assertEqual(p.stdout.strip(), "final", p.stderr[-300:])


class Night(Case):
    def test_a_bad_night(self):
        """One crash, one frozen render, one half written picture, a settings file broken while running: all 3 shots become final."""
        F = self.episode()
        for s in ("s1", "s2", "s3"):
            self.release(s)
        self.settings(computers=TWO)
        self.plan(s1=[["crash", 2]], s2=[["freeze", 4]], s3=[["damage", 5]])
        who = F / "who.json"

        def meddle():
            for _ in range(20):
                time.sleep(.5)
                who.write_text('{"s1": ')                # half saved
                time.sleep(.3)
                who.unlink()
        threading.Thread(target=meddle, daemon=True).start()
        code, out = self.farm(5, "serve", "go")
        self.assertEqual(code, 0, out)
        self.assertIn("every shot is final", out)
        self.assertIn("frozen", out)
        self.assertRegex(out, r"failure 1, starts again")
        self.assertEqual(len(list((F / "old").glob("s3_damaged_0005_*.png"))), 1)
        self.assertEqual(self.farm(5, "status")[0], 0)
        self.assertRegex(out, "COMPARISON PC2 with PC")

    def test_broken_shot_does_not_hide(self):
        """One shot always crashes, one is not released, one repair part is there: the service must say so and never call it finished."""
        F = self.episode(shots=("s1", "s2"))
        self.release("s1")
        self.release("s2")
        self.plan(s2=[["always_crash", 0]])
        t = time.time()
        code, out = self.farm(5, "serve", "go")
        self.assertEqual(code, 1, out)
        self.assertIn("NOT FINAL: 1 of 2", out)
        self.assertIn("3 batches in a row made no frame", out)
        self.assertTrue(finals.is_final(5, "s1")[0])
        self.assertLess(time.time() - t, 120)

    def test_repair_part_never_takes_the_place_of_a_shot(self):
        F = self.episode(shots=("s1", "s2"))
        self.release("s1")
        self.assertEqual(self.farm(5, "run", "s1", "go")[0], 0)
        before = (F / "s1/final_raw/0003.png").read_bytes()
        code, out = self.farm(5, "repair", "s1", self.scene("s1", build=2), "3-4", "hand was in the table")
        self.assertEqual(code, 0, out)
        log = open(self.work / "serve.log", "w+", encoding="utf-8")
        p = subprocess.Popen([sys.executable, "-X", "utf8", str(FARM), "5", "serve", "go"], stdout=log, stderr=log)
        end = time.time() + 60
        while time.time() < end and not (store.load(F / "parts.json") and all(x.get("joined") for x in store.load(F / "parts.json").values())
                                         and finals.is_final(5, "s1")[0]):
            time.sleep(.5)
        self.assertTrue(finals.is_final(5, "s1")[0])
        time.sleep(3)
        self.assertIsNone(p.poll(), "the service ended although s2 is not released")      # finding 6
        self.release("s2")
        self.assertEqual(p.wait(120), 0)
        log.close()
        self.assertEqual(set(store.load(F / "s1/release.json")["swapped"]), {"3", "4"})
        kept = next((F / "old").glob("s1_replaced_by_*"))
        self.assertEqual((kept / "0003.png").read_bytes(), before)
        self.assertTrue(list((F / "old").glob("s1_check_*.json")))

    def test_killed_service_goes_on_where_it_was(self):
        F = self.episode(shots=("s1",), frames=12)
        self.release("s1", frames=12)
        os.environ["STANDIN_SLEEP"] = ".3"
        import bound_process
        b = bound_process.Bound([sys.executable, "-X", "utf8", FARM, "5", "serve", "go"], log=self.work / "serve.log")
        raw, end = F / "s1/final_raw", time.time() + 60
        while len(list(raw.glob("*.png"))) < 4 and time.time() < end:
            time.sleep(.1)
        self.assertEqual(self.farm(5, "serve", "go")[0], 1)             # a second service is refused
        b.close()                                                      # killed in the middle of a batch
        there = {p.name: p.stat().st_mtime_ns for p in raw.glob("*.png")}
        self.assertTrue(4 <= len(there) < 12)
        half = raw / "0002.png"
        half.write_bytes(half.read_bytes()[:5000])                      # and one file was damaged
        code, out = self.farm(5, "serve", "go")
        self.assertEqual(code, 0, out)
        self.assertIn("frame 2 is damaged", out)
        same = [n for n, t in there.items() if (raw / n).stat().st_mtime_ns == t]
        self.assertEqual(len(same), len(there) - 1)                     # finished frames were kept

    def test_last_step_is_tried_again(self):
        """The video program fails twice, as in the real case h3a."""
        self.episode(shots=("s1",))
        self.release("s1")
        real, calls = farm.process.run, []

        def run(command, **k):
            if "finish" in map(str, command):
                calls.append(1)
                if len(calls) < 3:
                    return 3221225794, None
            return real(command, **k)
        farm.process.run = run
        try:
            self.assertEqual(farm.Service("ep05").run(), 0)
        finally:
            farm.process.run = real
        self.assertEqual(len(calls), 3)

    def test_error_in_the_worker_itself(self):
        """An unexpected error inside a worker gives the frames back; the worker starts again."""
        self.episode(shots=("s1",))
        self.release("s1")
        real, n = farm.computers.batch, []

        def batch(*a, **k):
            n.append(1)
            if len(n) < 3:
                raise PermissionError("speed.json is held open")
            return real(*a, **k)
        farm.computers.batch = batch
        try:
            self.assertEqual(farm.Service("ep05").run(), 0)
        finally:
            farm.computers.batch = real

    def test_second_computer_with_other_pictures_is_not_used(self):
        F = self.episode(shots=("s1",))
        self.release("s1")
        self.settings(computers=TWO)
        real = finals.compare
        farm.finals.compare = lambda a, b: dict(real(a, b), ok=False)
        try:
            self.assertEqual(farm.Service("ep05").run(), 0)
        finally:
            farm.finals.compare = real
        self.assertEqual(set(store.load(F / "s1/by.json").values()), {"PC"})

    def test_release_and_aside(self):
        F = self.episode(shots=("s1",))
        self.release("s1")
        self.assertEqual(finals.release(5, "s1", self.work / "scenes/s1_1", "again")["note"], "stand-in, passed by the test")
        self.assertRaises(finals.Stop, self.release, "s1", build=2)
        self.assertEqual(self.farm(5, "aside", "s1")[0], 0)
        finals.release(5, "s1", self.work / "scenes/s1_2", "second build")
        self.assertTrue(list((F / "old").glob("s1_*/release.json")))
        self.assertRaises(finals.Stop, finals.release, 5, "s9", self.work / "scenes/s1_2", "x")

    def test_release_from_the_new_scene_builder(self):
        """pipeline/scenes writes SHOT.blend, SHOT_faces and SHOT.json"""
        F, src = self.episode(shots=("s1",)), self.work / "new scene"
        (src / "s1_faces/Leo").mkdir(parents=True)
        (src / "s1.blend").write_bytes(b"stand-in")
        (src / "s1_faces/Leo/face_0001.png").write_bytes(b"face")
        (src / "s1.json").write_text(json.dumps(dict(shot="s1", frames=8, ok=False)))
        self.assertRaises(finals.Stop, finals.release, 5, "s1", src, "x")          # its own check failed
        (src / "s1.json").write_text(json.dumps(dict(shot="s1", frames=8, ok=True)))
        rel = finals.release(5, "s1", src, "x")
        self.assertEqual((F / "s1/pack" / f"{rel['code']}.blend").read_bytes(), b"stand-in")
        self.assertTrue((F / "s1/pack/s1_faces/Leo/face_0001.png").is_file())


if __name__ == "__main__":
    unittest.main()
