"""Build + freeze environments and the prop library.
   blender -b -P scripts/build_environment.py
Writes assets/environments/restaurant/{restaurant.blend,layout.json} and assets/props/props.blend (+ props.json)."""
import bpy, sys, os, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from engine import environment as E

bpy.ops.wm.read_factory_settings(use_empty=True)
coll, layout = E.build_restaurant(ROOT)
out = os.path.join(ROOT, "assets", "environments", "restaurant"); os.makedirs(out, exist_ok=True)
json.dump(layout, open(os.path.join(out, "layout.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "restaurant.blend"), compress=True)
print("ENV restaurant objects:", len(coll.objects))
bpy.ops.wm.read_factory_settings(use_empty=True)
made = E.build_props()
out = os.path.join(ROOT, "assets", "props"); os.makedirs(out, exist_ok=True)
json.dump({"props": sorted(made), "_doc": "collection name = PROP_<id>; origin = contact point (bottom centre)"}, open(os.path.join(out, "props.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "props.blend"), compress=True)
print("PROPS", sorted(made))
