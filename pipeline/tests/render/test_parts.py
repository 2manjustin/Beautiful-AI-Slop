"""Paths, small files, locks, the card, stopping a frozen program. Without pictures; takes under a minute."""
import json, os, subprocess, sys, threading, time, unittest
from pathlib import Path
from common import Case, PIPE

import bound_process, card, computers, farm_settings, paths, store

PY = [sys.executable, "-X", "utf8"]


def alive(pid):
    if sys.platform == "win32":
        return str(pid) in subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


class Paths(Case):
    def test_any_episode_number(self):
        self.assertEqual([paths.episode_name(x) for x in (5, "5", "ep05", "EP5", 10, "ep123")], ["ep05"] * 4 + ["ep10", "ep123"])
        for bad in (0, "", "ep", "five", "../ep5"):
            self.assertRaises(ValueError, paths.episode_name, bad)
        old = PIPE.parent / "blender-kit/scripts/render_farm3/final3.py"
        if old.exists():                                 # the old program refused every episode but 3 and 4
            p = subprocess.run([*PY, str(old)], env=dict(os.environ, EP="ep05"), capture_output=True, text=True)
            self.assertIn("set EP=ep03 or EP=ep04", p.stderr)

    def test_work_folder(self):
        self.assertEqual(paths.work(), self.work)
        self.assertTrue(paths.temp().is_relative_to(self.work) and card.folder().is_relative_to(self.work))
        self.assertTrue(paths.kit().is_dir())

    def test_no_fixed_drive_in_the_code(self):
        import re
        for p in [PIPE / "paths.py", PIPE / "paths.json", *(PIPE / "render").rglob("*.py"), *(PIPE / "render").glob("*.json")]:
            if ".local.json" not in p.name:
                self.assertIsNone(re.search(r"\b[CD]:[\\/]", p.read_text(encoding="utf-8")), p)

    def test_engine_is_the_approved_one(self):
        for f in ("worker.py", "layers.py", "portable.py"):
            a, b = PIPE / "render/engine" / f, PIPE.parent / "setup_and_render/studio_farm" / f
            if b.exists():
                self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_quality_cannot_be_lowered(self):
        self.settings(samples=32)
        self.assertRaises(ValueError, farm_settings.farm)


class Files(Case):
    def test_half_saved_and_bom(self):
        p = self.work / "a.json"
        p.write_bytes(b"\xef\xbb\xbf" + json.dumps([1, 2]).encode())
        self.assertRaises(ValueError, json.loads, p.read_text(encoding="utf-8"))      # what the old farm did
        self.assertEqual(store.load(p), [1, 2])
        p.write_text('{"half": ')
        self.assertEqual(store.load(p, wait=.2, last_good=True), [1, 2])
        self.assertRaises(ValueError, store.load, p, None, .2)
        self.assertEqual(store.load(self.work / "none.json", 7), 7)

    def test_file_held_open_by_another_program(self):
        p = self.work / "a.json"
        store.save(p, 1)
        f = open(p)
        threading.Timer(1.5, f.close).start()
        store.save(p, 2)
        self.assertEqual(store.load(p), 2)
        with open(p):
            ok = store.save_soft(p, 3, wait=.3)
        self.assertEqual(ok, sys.platform != "win32")
        self.assertEqual([x.name for x in self.work.glob("*.part")], [])

    def test_lock_ends_with_its_program(self):
        p = self.work / "x.lock"
        code = (f"import sys, time; sys.path[:0] = {sys.path[:3]!r}; import store; k = store.Lock({str(p)!r}); "
                "print(k.take('me'), flush=True); time.sleep(60)")
        q = subprocess.Popen([*PY, "-c", code], stdout=subprocess.PIPE, text=True)
        self.assertEqual(q.stdout.readline().strip(), "True")
        k = store.Lock(p)
        self.assertFalse(k.take())
        self.assertIn("me", k.holder())
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(q.pid)], capture_output=True) if sys.platform == "win32" else q.kill()
        q.wait()
        q.stdout.close()
        end = time.time() + 10
        while not k.take() and time.time() < end:
            time.sleep(.1)
        self.assertTrue(k.file)
        k.free()


class Card(Case):
    JOB = "import sys, time; f = open(sys.argv[1], 'a'); f.write('+'); f.flush(); time.sleep(.4); f.write('-'); f.close()"

    def test_one_job_at_a_time(self):
        log = self.work / "log.txt"
        run = [*PY, str(PIPE / "render/card.py")]
        P = [subprocess.Popen([*run, *(["--test"] if i % 2 else []), "--", sys.executable, "-c", self.JOB, str(log)]) for i in range(6)]
        self.assertEqual([p.wait(60) for p in P], [0] * 6)
        self.assertEqual(log.read_text(), "+-" * 6)

    def test_tests_first_but_finals_get_their_turn(self):
        card.folder().mkdir(exist_ok=True)
        store.save(card.folder() / "gpu_turn.json", dict(tests=0, final_end=time.time()))
        order, hold = [], store.Lock(card.folder() / "gpu.lock")
        self.assertTrue(hold.take())

        def go(kind):
            with card.turn(kind):
                order.append(kind)
                time.sleep(.2)
        T = [threading.Thread(target=go, args=(k,)) for k in ("final", "test", "test", "test")]
        [t.start() for t in T]
        time.sleep(1.5)
        hold.free()
        [t.join(60) for t in T]
        self.assertEqual(order, ["test", "test", "final", "test"])

    def test_render_ends_with_a_killed_service(self):
        """The program on the card must not go on alone when the one that started it is killed."""
        pid = self.work / "pid.txt"
        job = f"import os, time; open({str(pid)!r}, 'w').write(str(os.getpid())); time.sleep(60)"
        q = subprocess.Popen([sys.executable, str(PIPE / "render/card.py"), "--", sys.executable, "-c", job])
        end = time.time() + 20
        while not (pid.exists() and pid.read_text()) and time.time() < end:
            time.sleep(.1)
        child = int(pid.read_text())
        self.assertTrue(alive(child))
        if sys.platform == "win32":                      # the start program of a venv has the real one as its child
            subprocess.run(["powershell", "-NoProfile", "-Command", "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object "
                            f"{{ $_.ProcessId -eq {q.pid} -or $_.ParentProcessId -eq {q.pid} }} | "
                            "ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"])
        else:
            q.kill()
        q.wait(20)
        end = time.time() + 10
        while time.time() < end and sys.platform == "win32" and alive(child):
            time.sleep(.2)
        k = store.Lock(card.folder() / "gpu.lock")
        if sys.platform == "win32":
            self.assertFalse(alive(child))
            self.assertTrue(k.take())
            k.free()
        else:                                            # there the child itself still holds the lock until it ends
            self.assertFalse(k.take())
            os.kill(child, 9)

    def test_frozen_program_is_stopped(self):
        t = time.time()
        code, why = bound_process.run([sys.executable, "-c", "import time; time.sleep(60)"], progress=lambda: 0, frozen=1)
        self.assertTrue(code is None and "frozen" in why and time.time() - t < 15)


class SecondComputer(Case):
    """No computer is contacted: every ssh and scp command is caught."""
    def setUp(self):
        super().setUp()
        self.calls, self.fail = [], None
        self.old = computers.process.run, paths.program
        computers.process.run, paths.program = self.run_, lambda x: x
        self.x = dict(kind="ssh", enabled=True, address="tester@studio-mac", dir="brick_render/studio",
                      blender="/Applications/Blender.app/x", lock="mac")
        self.d = self.work / "ep 5" / "s1"

    def tearDown(self):
        computers.process.run, paths.program = self.old
        super().tearDown()

    def run_(self, command, log=None, **k):
        self.calls.append([str(c) for c in command])
        if self.fail and self.fail in " ".join(self.calls[-1]):
            return 255, None
        if "worker.py --" in self.calls[-1][-1]:
            Path(log).write_text("FARM aaaaaaaaaa done 2 frames, 14.20s per frame\n")
        return 0, None

    def go(self):
        return computers.batch("Mac", self.x, self.d, dict(code="aaaaaaaaaa"), [1, 2], "final_raw", "t")

    def test_commands(self):
        self.assertEqual(self.go()[0], 14.2)
        text = [" ".join(c) for c in self.calls]
        self.assertTrue(all("tester@studio-mac" in c for c in text))
        a = next(c for c in text if "worker.py --" in c)
        self.assertIn("alarm", a)
        self.calls.clear()
        self.go()
        b = next(c for c in map(" ".join, self.calls) if "worker.py --" in c)
        self.assertNotEqual(a.split("jobs_")[1], b.split("jobs_")[1])       # finding 16: own job list for each batch

    def test_not_reachable_is_not_the_fault_of_the_shot(self):
        self.fail = "mkdir"
        self.assertRaises(computers.Away, self.go)

    def test_strange_address_is_refused(self):
        for k, v in (("address", "x; rm -rf ~@h"), ("address", "-oProxy@h"), ("dir", "../other"), ("blender", "/a b; c")):
            keep, self.x[k] = self.x[k], v
            self.assertRaises(ValueError, self.go)
            self.x[k] = keep
        self.assertEqual(self.calls, [])

    def test_optional(self):
        self.assertEqual(list(farm_settings.computers())[:1], ["PC"])
        self.settings(computers=dict(Mac2=dict(enabled=True, kind="ssh", address="<user>@<name>")))
        self.assertNotIn("Mac2", farm_settings.computers())


if __name__ == "__main__":
    unittest.main()
