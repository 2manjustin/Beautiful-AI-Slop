"""load_kit.py - loads the figure, prop, set and motion code of blender-kit/E4, wherever the repository lies.

    import load_kit as L
    L.begin()                       # empty scene
    leo = L.make("leo")             # figure

The kit normally saves new pictures (faces, clothes, screens) INSIDE blender-kit. This loader sends the pictures of
figures and props, and the hand shapes of motion, to a work folder instead: environment variable BRICK_WORK, or
characters_and_sets/_work. NOT redirected: new sign texts and wall pictures of the rooms (E4/shots/kit/tex)."""
import glob, os, shutil, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
E4 = os.path.normpath(os.path.join(HERE, "..", "blender-kit", "E4"))
KIT = os.path.join(E4, "shots", "kit")
WORK = os.path.abspath(os.environ.get("BRICK_WORK", os.path.join(HERE, "_work")))
sys.path[:0] = [KIT, os.path.join(KIT, "skill", "scripts"), os.path.join(E4, "cast"), os.path.join(E4, "places")]

import bpy
import kit_env as env, brick_engine as E, figure_sculpt as FS, figure_b as FB, figure_e as FE      # kit_env first: it sets up the rest
import cast_kit as CK, cast_outfits as CO, cast_hair as CH, cast_faces as CF
import props_kit as K, act_kit as A, set_kit as SK, places_kit as PK, cam_kit as C, lipsync, move_kit as MK
import places_ep4 as PL, cast_ep4 as C4
# sync_kit is left out on purpose: importing it starts copying files.

REPO_PICTURES = FB.TX                                   # E4/shots/kit/skill/assets/texb
PICTURES = os.path.join(WORK, "pictures")
for d in (PICTURES, os.path.join(WORK, "props"), os.path.join(WORK, "ep4"), os.path.join(WORK, "hair"), os.path.join(WORK, "hands")): os.makedirs(d, exist_ok=True)
for f in [f"torso_{c}.png" for c in FB.SPEC] + ["knit_yellow.png", "rib_yellow.png", "tweed.png"]:      # the clothes that get recoloured
    if not os.path.exists(os.path.join(PICTURES, f)): shutil.copyfile(os.path.join(REPO_PICTURES, f), os.path.join(PICTURES, f))
for f in glob.glob(os.path.join(CH.CACHE, "*.npz")):      # finished hair shapes, so they are not sculpted again
    t = os.path.join(WORK, "hair", os.path.basename(f)); os.path.exists(t) or shutil.copyfile(f, t)
FB.TX = CO.OUT = PICTURES; CH.CACHE = os.path.join(WORK, "hair"); K.OUT = os.path.join(WORK, "props"); C4.TEX = PL.TX = os.path.join(WORK, "ep4"); MK.CACHE = os.path.join(WORK, "hands")


def _img(f):
    """a picture of the work folder, or else the one of the repository"""
    p = os.path.join(PICTURES, f); return bpy.data.images.load(p if os.path.exists(p) else os.path.join(REPO_PICTURES, f), check_existing=True)


FB._img = _img


def begin(size=(1080, 1920)):
    """empty scene with the kit's settings; returns (camera, camera target). Call it before every new scene"""
    return env.start(size)


def make(who, outfit=None, name=None, **k):
    """leo mei mom nainai grandpa, robot, or any name of CK.PRESETS / C4.PEOPLE"""
    return C4.make(who, name, **k) if who in C4.PEOPLE and not outfit else CK.make(who, outfit, name, **k)


def shown(o): return o.type == "MESH" and not o.hide_render


def bounds(root):
    """world size of what is really visible: (lowest corner, highest corner)"""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); lo, hi = [1e9] * 3, [-1e9] * 3
    for o in root.children_recursive:
        if not shown(o): continue
        q = o.evaluated_get(dg); me = q.to_mesh()
        for v in me.vertices:
            p = q.matrix_world @ v.co
            for i in range(3): lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
        q.to_mesh_clear()
    return lo, hi


def lost_pictures(): return [i.filepath for i in bpy.data.images if i.source == "FILE" and i.filepath and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))]


def repo_files():
    """every file of E4 with size and time: compare before / after to prove nothing was touched"""
    return {os.path.join(d, f): (os.path.getsize(os.path.join(d, f)), os.path.getmtime(os.path.join(d, f))) for d, _, F in os.walk(E4) for f in F}
