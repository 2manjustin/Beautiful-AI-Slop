"""Build canonical character assets.  Run with Blender:
   blender -b -P scripts/build_character.py -- [CHAR_ID ...]
Writes assets/characters/<ID>/<ID>.blend and lock.json (geometry + material fingerprint).
A built character is FROZEN: scenes append it, never rebuild it. Re-running this script
is only allowed after a canon change has been approved (lock version bump)."""
import bpy, sys, os, json, hashlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
os.environ["MIOOTH_ROOT"] = ROOT
from engine import characters, util


def fingerprint(body, rig):
    h = hashlib.sha256()
    for v in body.data.vertices:
        h.update(("%.5f,%.5f,%.5f;" % tuple(v.co)).encode())
    for m in body.data.materials:
        h.update(m.name.encode()); h.update(("%.4f,%.4f,%.4f" % tuple(m.diffuse_color[:3])).encode())
    for b in rig.data.bones:
        h.update(b.name.encode()); h.update(("%.5f,%.5f,%.5f" % tuple(b.head_local)).encode())
    return h.hexdigest()


def main(ids):
    canon = characters.load_canon(ROOT)
    for cid in ids:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        rig, body, coll = characters.build(cid, ROOT)
        out = os.path.join(ROOT, "assets", "characters", cid); os.makedirs(out, exist_ok=True)
        lock = dict(char_id=cid, canon_version=canon["version"], vertices=len(body.data.vertices),
                    materials=[m.name for m in body.data.materials], fingerprint=fingerprint(body, rig),
                    height_m=round(rig["dim_hair_top"], 4), blender=bpy.app.version_string,
                    status="PROPOSED - not yet approved")
        json.dump(lock, open(os.path.join(out, "lock.json"), "w"), indent=1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, f"{cid}.blend"), compress=True)
        print("BUILT", cid, lock["vertices"], "verts", lock["fingerprint"][:12])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    main(argv or ["CHAR_01", "CHAR_02", "CHAR_03", "CHAR_04"])
