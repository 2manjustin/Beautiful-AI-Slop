"""Load frozen assets (characters, environments, props) into the current scene by APPEND,
re-pointing image paths to this checkout so the repo can live anywhere."""
import bpy, os, json


def append_collection(blend, name):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [name]
    coll = dst.collections[0]
    bpy.context.scene.collection.children.link(coll)
    return coll


def fix_images(root):
    for img in bpy.data.images:
        base = os.path.basename(img.filepath)
        if base.endswith("_atlas.png") and img.name.startswith("CHAR_"):
            cid = img.name.split("_")[0] + "_" + img.name.split("_")[1]
            img.filepath = os.path.join(root, "assets", "characters", cid, "face", base); img.reload()


def load_character(cid, root, instance=None):
    """Append a frozen character. instance lets the same actor appear twice (flashbacks, mirrors)."""
    path = os.path.join(root, "assets", "characters", cid, f"{cid}.blend")
    coll = append_collection(path, cid)
    fix_images(root)
    rig = next(o for o in coll.objects if o.type == 'ARMATURE')
    body = next(o for o in coll.objects if o.type == 'MESH')
    if instance:
        coll.name = f"{cid}_{instance}"
    return rig, body, coll
