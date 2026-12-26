"""fastkit.py: keeps finished shapes of the figure kit on disk, so that hands, light guests and fused shapes are worked out once instead of in every shot.
    import fastkit; fastkit.on()      after load_kit; the kit's own files are not changed, fastkit.off() goes back
A shape is found again by everything that decides it (its points, faces, settings, Blender version). The stored shape is Blender's own mesh, so the picture is the same (tests/test_scenes.py compares them)."""
import hashlib, inspect, os
import bpy
import numpy as np

DIR = None; OLD = {}; COUNT = dict(found=0, made=0)


def _get(col, k, t, w=1): a = np.empty(len(col) * w, t); col.foreach_get(k, a); return a
def _key(me, *more):
    h = hashlib.sha1(repr((bpy.app.version, more)).encode())
    for a in (_get(me.vertices, "co", np.float32, 3), _get(me.loops, "vertex_index", np.int32), _get(me.polygons, "loop_start", np.int32), _get(me.polygons, "material_index", np.int32)): h.update(a.tobytes())
    for a in sorted(me.attributes, key=lambda a: a.name):      # smooth faces, sharp edges, creases, picture coordinates
        if a.name in ("position", ".corner_vert", ".corner_edge", "material_index") or a.name.startswith(".") and a.name != ".edge_verts": continue
        k = {"FLOAT_VECTOR": ("vector", 3, np.float32), "FLOAT2": ("vector", 2, np.float32), "FLOAT_COLOR": ("color", 4, np.float32), "BYTE_COLOR": ("color", 4, np.float32), "INT32_2D": ("value", 2, np.int32), "INT16_2D": ("value", 2, np.int32), "FLOAT": ("value", 1, np.float32), "INT": ("value", 1, np.int32), "BOOLEAN": ("value", 1, bool), "INT8": ("value", 1, np.int32)}.get(a.data_type)
        h.update(repr((a.name, a.domain, a.data_type)).encode())
        if k is None: return None      # something this page does not know: do not store it
        h.update(_get(a.data, k[0], k[2], k[1]).tobytes())
    return h.hexdigest()
def _materials(me, mats):
    """other materials on the same faces (clearing the list alone would put every face on the first one)"""
    i = _get(me.polygons, "material_index", np.int32); me.materials.clear(); [me.materials.append(m) for m in mats]
    if i.any(): me.polygons.foreach_set("material_index", i)
def _mesh(key, make):
    """the stored mesh, or make() stored"""
    p = key and f"{DIR}/{key}.blend"
    if p and os.path.exists(p):
        with bpy.data.libraries.load(p, link=False) as (a, b): b.meshes = list(a.meshes)
        if b.meshes and b.meshes[0]: COUNT["found"] += 1; return b.meshes[0]
    me = make(); COUNT["made"] += 1
    if p: c = me.copy(); _materials(c, ()); c.name = "shape"; q = f"{p}.{os.getpid()}"; bpy.data.libraries.write(q, {c}, fake_user=False); os.replace(q, p); bpy.data.meshes.remove(c)
    return me
def _settings(o): return [(q.type, [(k.identifier, repr(v) if not hasattr(v, "name") else v.name) for k in q.bl_rna.properties if not k.is_readonly and k.type != "COLLECTION" and k.identifier not in ("name", "is_active", "show_expanded", "execution_time", "persistent_uid") for v in [getattr(q, k.identifier)] for v in [tuple(v) if k.type != "POINTER" and getattr(k, "is_array", False) else v]]) for q in o.modifiers]


def _light(o, r):
    """what lighten() does with one part: its modifiers and a share r of its faces, as a finished mesh"""
    plain = not any(getattr(q, k, None) for q in o.modifiers for k in ("object", "target", "vertex_group")) and not o.data.shape_keys
    def make(): bpy.context.view_layer.update(); return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mats = [s.material for s in o.material_slots]; me = _mesh(_key(o.data, "light", _settings(o), o.data.name.startswith("hand_") and "hand") if plain else None, make)
    if [m for m in me.materials] != mats: _materials(me, mats)
    return me


def on(folder=None):
    global DIR
    try: import cast_kit as CK, figure_sculpt as FS, newhair as NH
    except ImportError: return      # another kit: nothing to do
    if OLD: return
    DIR = folder or os.path.join(os.environ.get("BRICK_WORK") or os.path.join(os.path.expanduser("~"), ".brick_shapes"), "shapes"); os.makedirs(DIR, exist_ok=True)
    G = NH.GREY; OLD.update(dec=(G, "decimate", G.decimate), fuse=(FS, "_fuse", FS._fuse), light=(CK, "lighten", CK.lighten)); dec, fuse = G.decimate, FS._fuse
    def decimate(V, F, keep):
        p = f"{DIR}/{hashlib.sha1(repr((bpy.app.version, V.shape, F.shape, V.dtype.str, F.dtype.str, keep)).encode() + V.tobytes() + F.tobytes()).hexdigest()}.npz"
        if os.path.exists(p): z = np.load(p); COUNT["found"] += 1; return z["v"], z["t"]
        v, t = dec(V, F, keep); q = f"{p}.{os.getpid()}.npz"; np.savez(q, v=v, t=t); os.replace(q, p); COUNT["made"] += 1; return v, t
    def _fuse(name, me, voxel, smooth):
        k = _key(me, "fuse", voxel, smooth); done = []
        m = _mesh(k, lambda: done.append(1) or fuse(name, me, voxel, smooth))
        m.name = name; return m
    G.decimate, FS._fuse = decimate, _fuse
    s = inspect.getsource(CK.lighten); a = "bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))"
    if s.count(a) == 1: e = {}; exec(compile(s.replace(a, "me = _light(o, r)"), CK.__file__ + " (fastkit)", "exec"), dict(vars(CK), _light=_light), e); CK.lighten = e["lighten"]      # the rest of lighten stays the kit's own text


def off():
    for m, k, f in OLD.values(): setattr(m, k, f)
    OLD.clear()
