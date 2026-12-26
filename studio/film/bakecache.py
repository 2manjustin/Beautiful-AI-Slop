"""bakecache.py: a colour picture that was baked before is taken from WORK/bake_cache instead of being baked again.

The key holds everything the bake can see: mesh, all its UV layers and colours, place and size of the object, every node, value, link and picture
of its materials, the picture size, and the camera where the colour depends on the view. If anything in a material is not understood, the part is
baked as before and nothing is stored. Stored files carry a checksum: a damaged one is thrown away and baked again. Deleting the folder is always safe."""
import hashlib, os
import bpy
import numpy as np
VERSION = "1"
PLAIN = ("BOOLEAN", "INT", "FLOAT", "STRING", "ENUM")
# only for display or bookkeeping, no influence on colours
SKIP = {"rna_type", "name", "label", "location", "location_absolute", "width", "height", "width_hidden", "hide", "select", "show_options", "show_preview", "show_texture", "color", "use_custom_color", "parent", "dimensions",
        "internal_links", "warning_propagation", "color_tag", "bl_idname", "bl_label", "bl_description", "bl_icon", "bl_static_type", "bl_width_default", "bl_width_min", "bl_width_max", "bl_height_default", "bl_height_min", "bl_height_max", "is_active_output", "panel_states"}


class Unknown(Exception): pass


def value(o, p):
    v = getattr(o, p.identifier)
    if getattr(p, "is_array", False): return tuple(np.array(v).reshape(-1).tolist())
    return tuple(sorted(v)) if isinstance(v, set) else v


class Cache:
    def __init__(self, folder): self.dir = folder; self.hits = self.made = self.skipped = 0; self.why = {}; self.pics = {}; os.makedirs(folder, exist_ok=True)

    def picture(self, im, add):
        if im is None: add("no picture"); return
        if im.source != "FILE" or im.packed_file or im.is_dirty: raise Unknown("picture " + im.source)
        f = bpy.path.abspath(im.filepath)
        if f not in self.pics:
            if not os.path.isfile(f): raise Unknown("picture file is missing")
            with open(f, "rb") as h: self.pics[f] = hashlib.sha256(h.read()).hexdigest()
        add("picture", self.pics[f], im.colorspace_settings.name, im.alpha_mode)

    def plain(self, o, add, skip=()):
        """simple values of a Blender setting; pointers and lists must be handled by name or the part is not stored"""
        for p in o.bl_rna.properties:
            i = p.identifier
            if i in SKIP or i in skip: continue
            if p.type in PLAIN: add(i, value(o, p))
            elif p.type == "POINTER":
                v = getattr(o, i)
                if v is None: continue
                if i == "image": self.picture(v, add)
                elif i == "node_tree": self.tree(v, add)
                elif i == "color_ramp": add(v.color_mode, v.interpolation, v.hue_interpolation, [(e.position, tuple(e.color)) for e in v.elements])
                elif i == "mapping": add([[(tuple(q.location), q.handle_type) for q in c.points] for c in v.curves], v.extend, v.use_clip, tuple(v.black_level), tuple(v.white_level), v.clip_min_x, v.clip_min_y, v.clip_max_x, v.clip_max_y)
                elif i in ("texture_mapping", "color_mapping", "image_user"): self.plain(v, add, ("color_ramp", "node_tree", "object") if i == "color_mapping" else ())
                else: raise Unknown(f"{o.bl_rna.identifier}.{i}")
            elif p.type == "COLLECTION" and i not in ("inputs", "outputs") and len(getattr(o, i)): raise Unknown(f"{o.bl_rna.identifier}.{i}")

    def tree(self, t, add):
        if t.animation_data and (t.animation_data.drivers or t.animation_data.action): raise Unknown("animated material")
        at = {n.name: k for k, n in enumerate(t.nodes)}
        for n in t.nodes:
            if n.type in ("OBJECT_INFO", "PARTICLE_INFO", "HAIR_INFO", "SCRIPT", "TEX_POINTDENSITY", "TEX_IES", "AMBIENT_OCCLUSION", "BEVEL"): raise Unknown(n.type)
            if n.type == "TEX_COORD" and (n.object or n.from_instancer): raise Unknown("coordinates of another object")
            add("node", n.bl_idname, n.mute, getattr(n, "is_active_output", None)); self.plain(n, add)
            for s in n.inputs:
                d = getattr(s, "default_value", None)
                if d is None or isinstance(d, (int, float, str, bool)): add(s.identifier, s.is_linked, d)
                elif isinstance(d, bpy.types.ID): raise Unknown("input " + s.name)
                else: add(s.identifier, s.is_linked, tuple(d))
            for s in n.outputs:      # a Value or Colour node keeps its number here
                d = getattr(s, "default_value", None)
                if n.type in ("VALUE", "RGB"): add(d if isinstance(d, (int, float)) else tuple(d))
        for l in t.links: add("link", at[l.from_node.name], l.from_socket.identifier, at[l.to_node.name], l.to_socket.identifier, l.is_muted)

    def key(self, b, me, size, infos, cam, lens):
        """fingerprint of one bake, or None = do not store"""
        h = hashlib.sha256()
        def add(*a): h.update(repr(a).encode()); h.update(b"|")
        try:
            if any(i.get("lit") for i in infos): raise Unknown("baked light")
            here = os.path.dirname(os.path.abspath(__file__))
            for f in ("export_shot.py", "unwrap.py", "bakecache.py"):
                with open(f"{here}/{f}", "rb") as q: h.update(hashlib.sha256(q.read()).digest())
            add(VERSION, bpy.app.version_string, size, [sorted(i.items(), key=str) for i in infos], tuple(b.color), b.pass_index, tuple(np.array(b.matrix_world).reshape(-1).tolist()))
            add(sorted((k, repr(b[k])) for k in b.keys()))
            if cam is not None: add(tuple(np.array(cam).reshape(-1).tolist()), lens.lens, lens.sensor_width, lens.type, lens.shift_x, lens.shift_y)
            if me.shape_keys: raise Unknown("shape keys")
            for x, n, c, t in ((me.vertices, "co", 3, np.float32), (me.loops, "vertex_index", 1, np.int32), (me.loops, "edge_index", 1, np.int32), (me.polygons, "loop_start", 1, np.int32), (me.polygons, "loop_total", 1, np.int32), (me.polygons, "material_index", 1, np.int32), (me.corner_normals, "vector", 3, np.float32)):
                a = np.empty(len(x) * c, t); x.foreach_get(n, a); add(n, len(x)); h.update(a.tobytes())
            for u in me.uv_layers: a = np.empty(len(me.loops) * 2, np.float32); u.data.foreach_get("uv", a); add("uv", u.name, u.active, u.active_render); h.update(a.tobytes())
            for u in me.color_attributes: a = np.empty(len(u.data) * 4, np.float32); u.data.foreach_get("color", a); add("colour", u.name, u.domain, u.data_type); h.update(a.tobytes())
            known = {"position", "material_index", "sharp_face", "sharp_edge", *(u.name for u in me.uv_layers), *(u.name for u in me.color_attributes)}
            add("other attributes", sorted(a.name for a in me.attributes if a.name not in known and not a.name.startswith(".")))
            if any(n.type == "ATTRIBUTE" and n.attribute_name and n.attribute_name not in known and n.attribute_type == "GEOMETRY" for m in me.materials if m and m.use_nodes for n in m.node_tree.nodes): raise Unknown("other mesh attribute")
            for m in me.materials:
                if m is None: add("no material"); continue
                add("material", m.use_nodes, tuple(m.diffuse_color), m.metallic, m.roughness, m.pass_index)
                if m.use_nodes: self.tree(m.node_tree, add)
        except Unknown as e: self.skipped += 1; self.why[str(e)] = self.why.get(str(e), 0) + 1; return None
        return h.hexdigest()

    def get(self, k):
        """(picture, uv) or None"""
        if not k: return None
        f = f"{self.dir}/{k}.npz"
        try:
            with np.load(f) as z: a, uv, s = z["a"], z["uv"], str(z["sum"])
            if hashlib.sha256(a.tobytes() + uv.tobytes()).hexdigest() != s: raise ValueError
        except FileNotFoundError: return None
        except Exception:      # damaged: away with it
            try: os.remove(f)
            except OSError: pass
            return None
        self.hits += 1; return a, uv

    def put(self, k, a, uv):
        if not k: return
        t = f"{self.dir}/{k}.{os.getpid()}.part"
        with open(t, "wb") as q: np.savez(q, a=a, uv=uv, sum=hashlib.sha256(a.tobytes() + uv.tobytes()).hexdigest())
        os.replace(t, f"{self.dir}/{k}.npz"); self.made += 1

    def report(self): return f"cache: {self.hits} reused, {self.made} new, {self.skipped} never stored {self.why or ''}"
