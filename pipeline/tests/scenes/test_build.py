"""Builds all example shots for real (no render), opens the saved files again and checks them. About three minutes; one place alone:
    python -X utf8 test_build.py Build.test_kitchen"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCENES = Path(__file__).resolve().parents[2] / "scenes"
sys.path[:0] = [str(SCENES), str(SCENES.parent)]
import paths  # noqa: E402

LOOK_INSIDE = """
import bpy, sys, json
from pathlib import Path
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
films = [i for i in bpy.data.images if i.source == "SEQUENCE"]
print("INSIDE", json.dumps(dict(films=[[i.filepath, Path(bpy.path.abspath(i.filepath)).is_file()] for i in films],
      drivers=sum(len(o.animation_data.drivers) for o in bpy.data.objects if o.animation_data),
      frames=[bpy.context.scene.frame_start, bpy.context.scene.frame_end], camera=bool(bpy.context.scene.camera),
      absolute=[i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file and i.users])))
"""


def listing(folder):
    return {str(p): (p.stat().st_size, p.stat().st_mtime_ns) for p in folder.rglob("*") if p.is_file()}


class Build(unittest.TestCase):
    def example(self, name, people):
        base = paths.temp("tests")
        base.mkdir(parents=True, exist_ok=True)
        own = tempfile.TemporaryDirectory(prefix="build_", dir=base, ignore_cleanup_errors=True)   # two runs at once must not share files
        self.addCleanup(own.cleanup)
        out = Path(own.name)
        before = listing(paths.kit("E4"))
        r = subprocess.run([sys.executable, "-X", "utf8", SCENES / "build_scene.py", SCENES / f"examples/{name}.json", out],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout[-1500:] + r.stderr[-1500:])
        after = listing(paths.kit("E4"))
        changed = [p for p in before.keys() | after.keys() if before.get(p) != after.get(p)]
        self.assertEqual(changed, [], "building must not write into blender-kit")
        wanted = json.loads((SCENES / f"examples/{name}.json").read_text(encoding="utf-8"))
        frames = round(wanted["seconds"] * 24)
        r = subprocess.run([sys.executable, "-X", "utf8", "-c", LOOK_INSIDE, out / f"{name}.blend"], capture_output=True, text=True, encoding="utf-8")
        self.assertIn("INSIDE", r.stdout, f"the saved file could not be read, code {r.returncode}: {r.stderr[-1500:]}")
        found = json.loads(r.stdout.split("INSIDE", 1)[1].splitlines()[0])
        self.assertEqual(len(found["films"]), people)
        for path, there in found["films"]:
            self.assertTrue(path.startswith("//") and there, path)
        self.assertEqual((found["frames"], found["camera"], found["absolute"]), ([1, frames], True, []))
        for folder in (out / f"{name}_faces").iterdir():
            self.assertEqual(len(list(folder.glob("face_*.png"))), frames)
            self.assertGreater(len({p.read_bytes() for p in folder.glob("*.png")}), 3, "the face must change")

    def test_leo_alone(self):
        self.example("leo_alone", 1)

    def test_leo_and_mom(self):
        self.example("leo_and_mom", 2)

    def test_kitchen(self):
        self.example("kitchen", 1)

    def test_booth_two(self):
        self.example("booth_two", 2)

    def test_street(self):
        self.example("street", 2)

    def test_laundry(self):
        self.example("laundry", 1)

    def test_every_place_has_an_example(self):
        import kit
        shown = {json.loads(f.read_text(encoding="utf-8"))["place"]["room"] for f in (SCENES / "examples").glob("*.json")}
        self.assertEqual(shown, set(kit.ROOMS))


if __name__ == "__main__":
    unittest.main()
