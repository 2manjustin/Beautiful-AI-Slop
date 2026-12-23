"""A private work folder with a space in its name and a small fake episode 5. Nothing here touches the graphics card or real pictures."""
import hashlib, json, os, shutil, subprocess, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PIPE = HERE.parent.parent
sys.path[:0] = [str(PIPE / "render"), str(PIPE), str(HERE)]
BASE = Path(os.environ.get("FARM_TEST_DIR") or PIPE / "work" / "tests").resolve()
FARM = PIPE / "render" / "farm.py"
FAST = dict(engine=str(HERE / "standin_worker.py"), min_free_gb=0, retry_seconds=.2, frozen_minutes=.1)


class Case(unittest.TestCase):
    def setUp(self):
        self.work = BASE / f"work folder {self._testMethodName}"
        shutil.rmtree(self.work, ignore_errors=True)
        self.work.mkdir(parents=True)
        self.keep = dict(os.environ)
        self.plan_file = self.work / "plan.json"
        self.set_file = self.work / "farm settings.json"
        self.settings()
        os.environ.update(VIDEO_WORK=str(self.work), VIDEO_FARM_SETTINGS=str(self.set_file), STANDIN=str(self.plan_file), PYTHONDONTWRITEBYTECODE="1")

    def tearDown(self):
        os.environ.clear()
        os.environ.update(self.keep)
        shutil.rmtree(self.work, ignore_errors=True)

    def settings(self, **x):
        self.set_file.write_text(json.dumps(dict(FAST, **x)))

    def plan(self, **shots):
        self.plan_file.write_text(json.dumps(shots))

    def episode(self, n=5, frames=8, shots=("s1", "s2", "s3")):
        import paths
        d = paths.episode_dir(n, make=True)
        (d / "episode.json").write_text(json.dumps(dict(episode=n, fps=24, shots=[dict(id=s, frames=frames) for s in shots])))
        return paths.finals(n)

    def scene(self, shot, frames=8, build=1):
        d = self.work / "scenes" / f"{shot}_{build}"
        code = hashlib.md5(f"{shot}{build}".encode()).hexdigest()[:10]
        (d / "pack").mkdir(parents=True)
        (d / "pack" / f"{code}.blend").write_bytes(b"stand-in scene " + code.encode())
        (d / "built.json").write_text(json.dumps(dict(code=code, frames=frames, look="beauty_v3")))
        return d

    def release(self, shot, n=5, **k):
        import finals
        return finals.release(n, shot, self.scene(shot, **k), "stand-in, passed by the test")

    def farm(self, *a, wait=240):
        p = subprocess.run([sys.executable, "-X", "utf8", str(FARM), *map(str, a)], capture_output=True, text=True, encoding="utf-8", timeout=wait)
        return p.returncode, p.stdout + p.stderr
