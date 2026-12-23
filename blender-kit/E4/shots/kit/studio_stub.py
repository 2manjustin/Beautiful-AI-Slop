"""studio_stub.py - thin stand-ins with the kit interface, built from N's room and cast. Each is used only while the real kit file is missing."""
import math, os
import bpy
from mathutils import Vector
import shots as N, brick_engine as E, figure_e as FE, room as R, props_a as PA
rad = math.radians


class set_kit:
    MARKS = ["booth_left", "booth_right", "booth_back", "aisle_left", "aisle_right"]; DEFAULT = MARKS; TABLES = ["table"]
    @staticmethod
    def restaurant(mood="evening", focus=None):
        TZ = 1.92; C = N.Cam((.81, -10.1, 3.76), 0, 50, 300); Lt = [C.lan(160, 172, 78, .45), C.lan(640, 70, 92, .5), C.lan(1370, 105, 90, .5), C.lan(-40, 20, 70, .5)]
        A = [C.plane(*q, TZ) for q in ((230, 838), (1230, 965), (1665, 822), (770, 770))]; m = sum(A, Vector()) / 4
        S = R.build_room(E, lanterns=Lt, hero_table=dict(loc=(m.x - .08, m.y), size=(3.95, 2.80), rot=-25, col="tan", corner=.24, th=.28, z=TZ), booth_right=1.7, booth_left=.9, backdrop=(C, "F3"))
        S["marks"] = {k: dict(pos=(x, y, 0), rot=r, seated=s) for k, x, y, r, s in (("booth_left", -1.75, 1.3, 25, 1), ("booth_right", 3.7, 1.3, -25, 1), ("booth_back", .7, 2.45, 0, 1), ("aisle_left", -3.6, -.4, 40, 0), ("aisle_right", 5.4, -.4, -40, 0))}
        S["tables"] = {"table": dict(pos=(m.x - .08, m.y, TZ), size=(3.95, 2.8), rot=-25)}; S["screens"] = {}; return S


class cast_kit:
    CAST = ["TEEN", "MOM", "GRANDMA", "GRANDPA", "GIRL"]
    @staticmethod
    def make(id, outfit=None, name=None): return FE.Figure(name or id, cid=id if id in cast_kit.CAST else "TEEN")
    @staticmethod
    def custom(spec, name=None): return FE.Figure(name or "NEW", cid="TEEN")


class act_kit:
    POSES = ["rest", "hands_on_table", "arms_up"]
    @staticmethod
    def place(f, mark):
        x, y, z = mark["pos"]; s = mark.get("seated"); f.root.location = (x, y, (z or 1.3) + .28 - f.hips_z if s else z); f.root.rotation_euler = (0, 0, rad(mark["rot"]))
        for q in "LR": f.legs[q].rotation_euler = (rad(-88 if s else 0), 0, 0)
        bpy.context.view_layer.update()
    @staticmethod
    def look_at(f, target):
        p = target if not hasattr(target, "head") else target.head.matrix_world.translation; bpy.context.view_layer.update(); v = f.torso.matrix_world.inverted() @ Vector(p) - f.head.location
        f.head.rotation_euler = (0, 0, max(-.9, min(.9, math.atan2(v.x, -v.y))))
    @staticmethod
    def pose(f, name):
        for q, s in (("L", -1), ("R", 1)):
            f.set_hand(q, "slab" if name == "hands_on_table" else "mitt")
            f.arms[q].rotation_euler, f.elbows[q].rotation_euler = {"arms_up": ((rad(-165), 0, rad(s * 12)), (rad(-15), 0, 0)), "hands_on_table": ((rad(-22), 0, rad(-s * 8)), (rad(-62), 0, 0))}.get(name, ((rad(-14), 0, 0), (rad(-50), 0, 0)))
    @staticmethod
    def hold(f, prop, hand="R"):
        act_kit.pose(f, "hands_on_table"); prop.parent = f.props["hand" + hand]; prop.location = (0, -.1, -.5)
    @staticmethod
    def expr(f, name): f.expr(name)


class props_kit:
    NAMES = ["cup", "teapot", "bao", "paper", "steam"]
    @staticmethod
    def get(name, **o):
        i = o.get("id", name); return {"cup": lambda: PA.cup(i), "teapot": lambda: PA.teapot(i, None, .8), "bao": lambda: PA.plate_bao(i, None, .85, 4, .6), "paper": lambda: PA.paper(i)}[name]()


class cam_kit:
    @staticmethod
    def shot(kind, subjects, side, S, move="none", frames=72, lens=None):
        cam = bpy.context.scene.camera; P = [f.head.matrix_world.translation + Vector((0, 0, .5)) for f in subjects if hasattr(f, "head")] or [Vector(s.matrix_world.translation) for s in subjects]
        if kind in ("over_shoulder", "medium", "close_up", "insert"): P = P[:1]
        c = sum(P, Vector()) / len(P); span = max([abs(p.x - c.x) for p in P] + [0]); d = {"wide": 12.4, "two_shot": max(9, 4.4 + 2.9 * span), "over_shoulder": 8.2, "medium": 7.2, "close_up": 5.2, "insert": 4}[kind]; yaw = rad({"left": -10, "right": 10}.get(side, 0)); lens = lens or 50
        fw = Vector((-math.sin(yaw), math.cos(yaw), 0)); loc = c - fw * d; loc.z = max(c.z + .1, 3.0); cam.location = loc; cam.data.lens = lens; cam.data.shift_y = -.055 if kind != "insert" else -.1
        t = bpy.data.objects["studio_target"]; t.location = loc + fw * 10; fo = bpy.data.objects.new("focus", None); fo.location = c; bpy.context.scene.collection.objects.link(fo); cam.data.dof.use_dof = True; cam.data.dof.focus_object = fo; cam.data.dof.aperture_fstop = .8
        if move != "none":
            dv = fw * d * .07 if move == "push" else Vector((fw.y, -fw.x, 0)) * .5
            for k, f in ((-.5, 1), (.5, frames[1])):
                for o in (cam, t): b = o.location.copy(); o.location = b + dv * k; o.keyframe_insert("location", frame=f); o.location = b
        S["_c"] = c; return cam
    @staticmethod
    def light(S, subjects, mood="evening"):
        k = {"evening": 1, "day": 1.25, "night": .6}.get(mood, 1); R.light_rig(bpy.context.scene.camera.location, S["_c"], key=470 * k, fill=520 * k, key_off=1.0); N.soft_downs(); N.ambient(.30 * k)


class move_kit:
    """same calls as move_kit, very plain motion"""
    GEST = {"wave": 0}; FPS = 24; Q = []
    @classmethod
    def begin(c): c.Q = []
    @classmethod
    def idle(c, f, life=1.0): pass
    @classmethod
    def look(c, f, target, t=-1e6, dur=.4):
        r0 = f.head.rotation_euler.copy(); act_kit.look_at(f, target); r1 = f.head.rotation_euler.copy(); f.head.rotation_euler = r0; q = max(1, round(t * c.FPS) + 1); f.head.keyframe_insert("rotation_euler", frame=q) if q > 1 else 0; f.head.rotation_euler = r1; f.head.keyframe_insert("rotation_euler", frame=q + (round(dur * c.FPS) if q > 1 else 0))
    @classmethod
    def expr(c, f, name, t=-1e6, dur=.3): f.expr(name); f._e = name
    @classmethod
    def talk(c, f, wav=None, t0=0., text=None, words=None, dur=1.0):
        a, b = round(t0 * c.FPS) + 1, round((t0 + dur) * c.FPS) + 1; r = [(1, False)] + [(q, i % 2 == 0) for i, q in enumerate(range(a, b, 3))] + [(b, False)]
        for (e, tk), os_ in f.faces.items():
            for o in os_ if e == getattr(f, "_e", "smile") else []:
                for q, on in r: o.hide_render = tk != on; o.keyframe_insert("hide_render", frame=q)
    @classmethod
    def gesture(c, f, name, t0, t1, side="R", target=None):
        o = f.arms[side]; b = o.rotation_euler.copy(); n = 6
        for i in range(n + 1): o.rotation_euler = b if i in (0, n) else (rad(-160), 0, rad(14 + 12 * (-1) ** i)); o.keyframe_insert("rotation_euler", frame=round((t0 + (t1 - t0) * i / n) * c.FPS) + 1)
    @classmethod
    def react(c, f, name, t, amount=1.0): pass
    @classmethod
    def walk(c, f, to, t0, t1=None):
        f.root.keyframe_insert("location", frame=round(t0 * c.FPS) + 1); f.root.location.xy = to["pos"][:2]; f.root.keyframe_insert("location", frame=round((t1 or t0 + 2) * c.FPS) + 1)
    @classmethod
    def bake(c, n, fps, seqdir): return {}


def _mat(n, col, rough=.55, emit=0.):
    m = bpy.data.materials.get("st_" + n) or bpy.data.materials.new("st_" + n); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; c = [((int(col[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5)] + [1]; b.inputs["Base Color"].default_value = c; b.inputs["Roughness"].default_value = rough
    if emit: b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = emit
    return m
def _root(n): o = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(o); return o
def _box(n, size, loc, col, parent, bev=.05, rough=.55):
    import bmesh; me = bpy.data.meshes.new(n); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); bmesh.ops.scale(b, vec=size, verts=b.verts); r = min(bev, min(size) * .4); bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=3, profile=.6, affect="EDGES"); b.to_mesh(me); b.free(); [setattr(q, "use_smooth", True) for q in me.polygons]
    o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; me.materials.append(_mat(col, col, rough)); return o
def _text(n, t, h, loc, rot, col, parent, width=None):
    c = bpy.data.curves.new(n, "FONT"); c.body = t; c.size = h; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .004; o = bpy.data.objects.new(n, c); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc; o.rotation_euler = rot; c.materials.append(_mat("txt" + col, col)); bpy.context.view_layer.update()
    if width and o.dimensions.x > width: c.size *= width / o.dimensions.x
    return o


class places_kit:
    @staticmethod
    def plain(mood="evening", focus=None):
        """stand-in room for places that are not built yet: floor and a warm back wall, nothing else"""
        g = _root("plain_room"); night = mood == "night"; _box("floor", (40, 40, .2), (0, 0, -.1), "#3A3430" if night else "#8A6A4A", g, .01, .5); _box("wall", (40, .3, 12), (0, 7, 6), "#1B2436" if night else "#B4835A", g, .01, .8); w = bpy.context.scene.world; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[1].default_value = .08 if night else .25
        l = bpy.data.lights.new("lamp", "AREA"); l.energy = 260 if night else 500; l.size = 3; l.color = (1, .72, .45); o = bpy.data.objects.new("lamp", l); o.location = (0, -1, 6.4); bpy.context.scene.collection.objects.link(o)
        return dict(marks={k: dict(pos=(x, y, 0), rot=r, seated=0) for k, x, y, r in (("centre", 0, 0, 0), ("left", -1.6, 0, 30), ("right", 1.6, 0, -30), ("far_left", -3.6, .5, 40), ("far_right", 3.6, .5, -40))}, spots={}, tables={}, screens={})


class extra_props:
    """things the prop library does not have yet, simple but usable; a real prop with the same name wins"""
    NAMES = ["basket", "timer", "shirt", "towel", "sock", "place_marker"]
    @staticmethod
    def get(name, id, **o):
        g = _root(id); col = o.get("col"); g["prop"] = name
        if name == "basket":
            try: import places_kit as PK; bpy.data.objects.remove(g); g = PK.basket(id, col or "#4F8A86", fill=o.get("fill", 0)); g["prop"] = name; return g
            except ImportError: _box(id + "_b", (1.45, 1.05, .8), (0, 0, .4), col or "#4F8A86", g, .12)
        elif name == "timer":
            _box(id + "_b", (.46, .24, .46), (0, 0, .25), col or "#B2301E", g, .10, .3); bpy.ops.mesh.primitive_cylinder_add(radius=.17, depth=.03, vertices=48, location=(0, 0, 0)); d = bpy.context.object; d.parent = g; d.location = (0, -.125, .26); d.rotation_euler = (rad(90), 0, 0); d.data.materials.append(_mat("cream", "#EFE3CB")); _box(id + "_h", (.022, .012, .13), (0, -.148, .31), "#2A1C14", g, .003); _box(id + "_k", (.12, .12, .07), (0, 0, .51), "#EFE3CB", g, .03)
        elif name in ("shirt", "towel"):
            c = col or ("#E9E4D8" if name == "shirt" else "#D79A32"); _box(id + "_b", (.62, .09, .74) if name == "shirt" else (.55, .10, .80), (0, 0, .37), c, g, .045, .9)
            if name == "shirt": [_box(f"{id}_s{q}", (.20, .10, .44), (q * .38, 0, .50), c, g, .045, .9) for q in (-1, 1)]; [_box(f"{id}_c{q}", (.22, .11, .07), (q * .38, 0, .28), "#27406B", g, .02, .9) for q in (-1, 1)]; _box(id + "_n", (.26, .11, .08), (0, 0, .76), "#27406B", g, .02, .9)
        elif name == "sock": _box(id + "_a", (.13, .13, .34), (0, 0, .22), col or "#C9573A", g, .05, .9); _box(id + "_f", (.13, .30, .13), (0, -.09, .07), col or "#C9573A", g, .05, .9)
        elif name == "place_marker": _box(id + "_p", (.50, .02, .60), (0, 0, .30), "#F4E296", g, .006, .8); _text(id + "_t", o.get("text", "NIA"), .19, (0, -.0145, .30), (rad(90), 0, 0), "#2A1C14", g, .42)
        return g
    @staticmethod
    def block(id, size, col="#8A8078", text=None):
        g = _root(id); _box(id + "_b", size, (0, 0, size[2] / 2), col, g, .06)
        if text: _text(id + "_t", text, size[2] * .4, (0, -size[1] / 2 - .006, size[2] / 2), (rad(90), 0, 0), "#EFE3CB", g, size[0] * .85)
        return g
