"""Face decal materials + keyframable face controls.

Controls (custom props on the character rig, keyed by motions / dialogue):
  upper_u, upper_v : atlas cell origin of eyes+brows layer (set via set_expression / blink)
  mouth_u, mouth_v : atlas cell origin of mouth layer (set via set_mouth / set_viseme)
  gaze_u, gaze_v   : small UV offset of the eyes layer (look direction), smooth-interpolated
"""
import bpy, json, os
from . import util as U

_IDX = {}
_TIMELINE = {}   # rig name -> sorted [(frame, expression)] : the expression active at any frame


def expression_at(rig, frame):
    tl = _TIMELINE.get(rig.name, [])
    cur = "neutral"
    for f, e in tl:
        if f <= frame: cur = e
        else: break
    return cur


def index(cid, root):
    if cid not in _IDX:
        _IDX[cid] = json.load(open(os.path.join(root, "assets", "characters", cid, "face", "atlas_index.json")))
    return _IDX[cid]


def decal_material(cid, layer, root):
    name = f"{cid}_face_{layer}"
    m = bpy.data.materials.new(name); m.use_nodes = True
    m.blend_method = 'BLEND'; m.shadow_method = 'NONE'; m.show_transparent_back = False
    nt = m.node_tree; N = nt.nodes; L = nt.links; b = N.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.4; b.inputs["Specular IOR Level"].default_value = 0.45
    ix = index(cid, root)
    rows = ix["upper_rows"] if layer == "upper" else ix["mouth_rows"]; cols = ix["cols"]
    img = bpy.data.images.load(os.path.join(root, "assets", "characters", cid, "face", f"{layer}_atlas.png"), check_existing=True)
    img.name = f"{cid}_{layer}_atlas"; img.alpha_mode = 'STRAIGHT'
    tex = N.new("ShaderNodeTexImage"); tex.name = "atlas"; tex.image = img; tex.interpolation = 'Linear'; tex.extension = 'CLIP'
    uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.name = "cell"; mp.vector_type = 'POINT'
    mp.inputs["Scale"].default_value = (1 / cols, 1 / rows, 1)
    L.new(uv.outputs["UV"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], tex.inputs["Vector"])
    L.new(tex.outputs["Color"], b.inputs["Base Color"]); L.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    m["cols"] = cols; m["rows"] = rows
    return m


def _cell_uv(cell, cols, rows):
    c, r = cell
    return c / cols, (rows - 1 - r) / rows


def install_controls(rig, body, cid, root):
    for p in ("upper_u", "upper_v", "mouth_u", "mouth_v", "gaze_u", "gaze_v"):
        rig[p] = 0.0
    for layer in ("upper", "mouth"):
        m = bpy.data.materials[f"{cid}_face_{layer}"]
        mp = m.node_tree.nodes["cell"]
        for axis, comp in ((0, "u"), (1, "v")):
            fc = mp.inputs["Location"].driver_add("default_value", axis)
            drv = fc.driver; drv.type = 'SUM'
            props = [f"{layer}_{comp}"] + ([f"gaze_{comp}"] if layer == "upper" else [])
            for p in props:
                v = drv.variables.new(); v.name = p; v.type = 'SINGLE_PROP'
                v.targets[0].id_type = 'OBJECT'; v.targets[0].id = rig; v.targets[0].data_path = f'["{p}"]'
    root_ = root
    rig["upper_u"], rig["upper_v"] = _cell_uv(index(cid, root_)["upper"]["neutral"], index(cid, root_)["cols"], index(cid, root_)["upper_rows"])
    rig["mouth_u"], rig["mouth_v"] = _cell_uv(index(cid, root_)["mouth"]["expr:neutral"], index(cid, root_)["cols"], index(cid, root_)["mouth_rows"])


def _key(rig, prop, frame, value, interp='CONSTANT'):
    rig[prop] = value
    if frame is None: return
    rig.keyframe_insert(f'["{prop}"]', frame=frame)
    fc = rig.animation_data.action.fcurves.find(f'["{prop}"]')
    for kp in fc.keyframe_points:
        if abs(kp.co[0] - frame) < 1e-3: kp.interpolation = interp


def _root():
    return os.environ.get("MIOOTH_ROOT")


def set_expression(rig, frame, expr, blink=False, root=None):
    cid = rig["char_id"]; ix = index(cid, root or _root())
    cell = ix["upper_blink" if blink else "upper"][expr]
    u, v = _cell_uv(cell, ix["cols"], ix["upper_rows"])
    _key(rig, "upper_u", frame, u); _key(rig, "upper_v", frame, v)
    if not blink and frame is not None:
        tl = _TIMELINE.setdefault(rig.name, []); tl[:] = [x for x in tl if x[0] != frame] + [(frame, expr)]; tl.sort()


def set_mouth(rig, frame, key, root=None):
    """key: 'expr:<expression>' or 'viseme:<A-H|X>'."""
    cid = rig["char_id"]; ix = index(cid, root or _root())
    u, v = _cell_uv(ix["mouth"][key], ix["cols"], ix["mouth_rows"])
    _key(rig, "mouth_u", frame, u); _key(rig, "mouth_v", frame, v)


def set_face(rig, frame, expr, root=None):
    set_expression(rig, frame, expr, root=root); set_mouth(rig, frame, "expr:" + expr, root=root)


def blink(rig, frame, dur=3, root=None):
    """Closed for `dur` frames then back to the current expression."""
    # never blink across an expression change (the change would be overwritten)
    nxt = [f for f, _ in _TIMELINE.get(rig.name, []) if frame - 1 <= f <= frame + dur + 1]
    if nxt: return
    expr = expression_at(rig, frame)
    set_expression(rig, frame, expr, blink=True, root=root)
    # restore without registering a new timeline entry
    cid = rig["char_id"]; ix = index(cid, root or _root())
    u, v = _cell_uv(ix["upper"][expr], ix["cols"], ix["upper_rows"]); _key(rig, "upper_u", frame + dur, u); _key(rig, "upper_v", frame + dur, v)


def set_gaze(rig, frame, x, y, root=None):
    """x,y in [-1,1] (character's own left/right, up/down). Small decal shift (<= 2.5% of head)."""
    cid = rig["char_id"]; ix = index(cid, root or _root())
    _key(rig, "gaze_u", frame, -x * 0.025 / ix["cols"], 'BEZIER')
    _key(rig, "gaze_v", frame, -y * 0.02 / ix["upper_rows"], 'BEZIER')
