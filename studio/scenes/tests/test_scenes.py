"""Tests of the picture check, the kept shapes and the shared library, with small made-up shots.   PYTHON_WITH_BPY studio/scenes/tests/test_scenes.py   (about a minute)"""
import json, os, shutil, subprocess, sys, tempfile, unittest
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = tempfile.mkdtemp(prefix="scenes_"); os.environ.update(FILM_SCENES=T, BRICK_WORK=T + "/work")
try: import bpy
except ImportError: bpy = None
SHOTS = '''
import sys; sys.path.insert(0, %r)
from moves import *
from PIL import Image
os.makedirs(HERE + "/scr", exist_ok=True); os.path.exists(HERE + "/scr/red.png") or Image.new("RGB", (64, 64), "red").save(HERE + "/scr/red.png")
COLOUR = "#2F6FB5"
def leo(s, rot=0): f = CK.make("leo"); A.place(f, dict(pos=(0, 0, 0), rot=rot, seated=False)); s.pose(f, 0); s.face(f, 0, "smile", "AH"); SK.block("floor", (40, 40, .1), (0, 0, -.05), FS.pmat("t_floor", COLOUR, .5, 0), None); SK.block("wall", (40, .1, 40), (0, 9, 10), FS.pmat("t_floor", COLOUR, .5, 0), None); s.camk(0, (0, -9, 3.4), (0, 0, 3.2), 50); return f
def lamp(): l = bpy.data.objects.new("lamp", bpy.data.lights.new("lamp", "SUN")); l.data.energy = 3; bpy.context.scene.collection.objects.link(l); l.rotation_euler = (.6, 0, .3)
def a1(s): leo(s); lamp()      # as it should be
def a2(s): leo(s); lamp(); SK.block("post", (3, .3, 9), (0, -5, 3), FS.pmat("t_post", "#555555", .5, 0), None)      # something in the way
def a3(s): leo(s, 180); lamp()      # turned away
def a4(s): leo(s); s.C = []; s.camk(0, (.95, -4, 3.4), (.95, 0, 3.2), 50); lamp()      # cut off at the edge
def a5(s): leo(s); c = card("sign", 1, 1, "red"); c.location = (0, 5, 2)      # sign behind him, and no lamp
ALL = {k: v for k, v in globals().items() if len(k) == 2 and k[0] == "a" and k[1].isdigit()}
KIND = {k: None for k in ALL}
SHOW = {"a5": ["sign"]}
''' % (HERE + "/library")


def look(*a):
    r = subprocess.run([sys.executable, HERE + "/look.py", *a], cwd=T, capture_output=True, text=True); assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-1500:]
    return json.load(open(T + "/look/report.json"))


@unittest.skipUnless(bpy, "needs Blender as a Python module")
class Scenes(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        open(T + "/shots.py", "w").write(SHOTS); open(T + "/plan.py", "w").write('def info(s): return 24, 0., {}\nif __name__ == "__main__": [print(f"a{i}:24:0") for i in range(1, 6)]\n'); c.r = look("--draw", "1", "--size", "20")

    def test_1_faults(s):
        k = {n: r["keys"] for n, r in s.r.items()}; s.assertEqual(k["a1"], []); s.assertIn("front post", k["a2"]); s.assertIn("Leo blocked", k["a2"]); s.assertIn("Leo away", k["a3"]); s.assertIn("Leo cropped", k["a4"]); s.assertIn("sign unseen", k["a5"]); s.assertIn("dark", k["a5"])

    def test_2_only_changed_pictures_are_drawn(s):
        s.assertEqual({r["drawn"] for r in s.r.values()}, {1}); s.assertEqual(sum(r["drawn"] for r in look("--draw", "1", "--size", "20").values()), 0)
        t = open(T + "/shots.py").read(); open(T + "/shots.py", "w").write(t.replace('(0, -5, 3)', '(0, -5, 3.1)')); r = look("--draw", "1", "--size", "20"); s.assertEqual({n for n, x in r.items() if x["drawn"]}, {"a2"})      # moved
        from PIL import Image
        Image.new("RGB", (64, 64), "green").save(T + "/scr/red.png"); r = look("--draw", "1", "--size", "20"); s.assertEqual({n for n, x in r.items() if x["drawn"]}, {"a5"})      # another picture under the same name
        open(T + "/shots.py", "w").write(t.replace("#2F6FB5", "#2F6FB6")); r = look("--draw", "1", "--size", "20", "a1"); s.assertEqual(r["a1"]["drawn"], 1)      # one colour, one step

    def test_3_kept_shapes_are_the_same(s):
        sys.path[:0] = [HERE, HERE + "/library", T]; import numpy as np, fastkit, base as B; got = []
        def points():
            B.L.begin(); f = B.CK.extra(41); B.bpy.context.view_layer.update(); dg = B.bpy.context.evaluated_depsgraph_get(); out = {}
            for o in f.root.children_recursive:
                if o.type != "MESH": continue
                e = o.evaluated_get(dg).data; v = np.empty(len(e.vertices) * 3, np.float32); e.vertices.foreach_get("co", v); m = np.empty(len(e.polygons), np.int32); e.polygons.foreach_get("material_index", m); q = np.empty(len(e.polygons), bool); e.polygons.foreach_get("use_smooth", q); out[o.name] = (v.tobytes(), m.tobytes(), q.tobytes(), [x.name for x in e.materials if x])
            return out
        got.append(points()); fastkit.on(T + "/shapes"); got.append(points()); n = dict(fastkit.COUNT); got.append(points()); m = dict(fastkit.COUNT); fastkit.off()
        s.assertGreater(n["made"], 3); s.assertEqual(m["made"], n["made"]); s.assertGreater(m["found"], n["found"]); s.assertEqual(got[0], got[1]); s.assertEqual(got[0], got[2])


if __name__ == "__main__":
    try: unittest.main(verbosity=1)
    finally: shutil.rmtree(T, ignore_errors=True)
