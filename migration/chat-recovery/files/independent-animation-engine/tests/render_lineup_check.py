"""Render the 4 canonical characters front-on, spaced like the original lineup, for visual + numeric comparison.
blender -b -P tests/render_lineup_check.py -- OUT.png"""
import bpy, sys, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); os.environ["MIOOTH_ROOT"] = ROOT
from engine import assets, lighting
out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
k = 0.002995
xs = {"CHAR_01": (258 - 836) * k, "CHAR_02": (658 - 836) * k, "CHAR_03": (1030 - 836) * k, "CHAR_04": (1418 - 836) * k}
for cid, x in xs.items():
    rig, body, coll = assets.load_character(cid, ROOT); rig.location.x = x
lighting.apply("studio_sheet", ROOT, target=(0, 0, 1.0)); lighting.quality("sheet", ROOT)
sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1672, 941
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1672 * k
cam.location = (0, -10, (941 / 2 - (758 - 470) + 0) * 0 + (758 - 470.5) * k); cam.rotation_euler = (math.radians(90), 0, 0)
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
