"""beauty3.py : the beauty look for Episode 3. Uses beauty.py / dress.py without changing them (Episode 2 stays exactly as it is).
finish(sc, clip) runs on the finished clip; CLIPS says which light each clip has; the grade is post3:<mood>.
morning = clear day (7, 8, 9): approved window shadows stay, only faces and sleeves get more light, no table lamp, room stays bright.
evening = 1b, 5, 6 as Episode 2.  night = 3, 4 darker room with the approved lanterns.  kitchen = 2.  screen = 1a, 8: a page fills the picture, nothing is added.
Stickers: dumpling, boba, star. No number: Episode 3's panels go from 99.9% to -12%, "0.4%" would contradict them.
Cup: only in the morning clips (what is left of the night's tea).
  python beauty3.py SRC OUT CLIP : puts the look on a built pack (SRC is only read)"""
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); H in sys.path or sys.path.insert(0, H)
import bpy, beauty as B, dress as D; V = B.V
CLIPS = {"1a": "screen", "1b": "evening", "2": "kitchen", "3": "night", "4": "night", "5": "evening", "6": "evening", "7": "morning", "8": "screen", "9": "morning"}
MOOD = dict(
    morning=dict(fill=.72, key=.95, keysize=2.6, figkey=.60, sun=1.18, rim=1.3, edge=170, amb=1., base=.80, gain=.22, wood=.9, paper=.9, lan=1.4, fst=.80, steam=.16, sway=.6, lamp=0),
    evening={}, night=dict(base=.42, lamp=380, fill=.6), kitchen=dict(base=.55, fill=.8, key=1.3), screen={})
ON = dict(morning="rig pools gloss dress steam sway dof", evening="rig pools gloss pool dress sway dof", night="rig pools gloss pool dress sway dof", kitchen="rig pools gloss sway dof", screen="")
SOFT = {"table_tan": (.42, .10), "tabletop_": (.42, .10)}      # morning: a shiny table would wash out the window shadows
def base_clip(c): return next((k for k in sorted(CLIPS, key=len, reverse=True) if c == k or c.startswith((k + "_", k + "r", k + "e"))), None)


class Look3(B.Look):
    def __init__(s, clip):
        s.clip = clip; s.mood = CLIPS[clip]; super().__init__("E3_" + clip, "look", B.ALL); s.kitchen_shot = False
    def p(s, k): m = MOOD[s.mood]; return m[k] if k in m else B.P[k][2]
    def gloss(s):
        old = dict(B.GLOSS)
        if s.mood == "morning": B.GLOSS.update({k: (v, v, v) for k, v in SOFT.items()})
        try: super().gloss()
        finally: B.GLOSS.clear(); B.GLOSS.update(old)
    def rig(s):
        super().rig(); lid = s.sc.objects.get("doc_laptop0_lid")      # the lid must not take the figures' rim lights: its shadows would fade
        for c in bpy.data.collections:
            if c.name.startswith("beauty_figures"): [c.objects.unlink(o) for o in list(c.objects) if "laptop" in o.name]
        if getattr(s, "hair", None) and any(o.name.startswith("GRANDPA") for o in s.hair.objects):      # white hair would burn out in the hair lights
            d = bpy.data.collections.new("beauty3_dark_hair"); [d.objects.link(o) for o in s.hair.objects if not o.name.startswith("GRANDPA")]
            for n in ("hair_warm", "hair_cool"): s.sc.objects[n].light_linking.receiver_collection = d
        if s.mood != "morning": return
        k = s.sc.objects["key"]; q = B.area("key_figures", k.location, s.mid, k.data.energy * s.p("figkey"), 4.4, tuple(k.data.color)); fig = bpy.data.collections.new("beauty3_people")      # brighter faces and sleeves without touching the window shadows on table and lid
        for c in bpy.data.collections:
            if c.name.startswith(("beauty_figures", "beauty_hair")): [fig.objects.link(o) for o in c.objects if o.name not in fig.objects]
        q.light_linking.receiver_collection = fig
        for o in s.sc.objects:
            if o.type == "LIGHT" and o.name.startswith("sun3"): o.data.energy *= s.p("sun")
    def pools(s):
        super().pools()
        if s.mood == "morning":      # neutral daylight walls instead of Episode 2's cool night shadows
            g = next(g for g in bpy.data.node_groups if g.name.startswith("beauty_pools")); m = next(n for n in g.nodes if n.bl_idname == "ShaderNodeMix"); b = s.p("base"); m.inputs[4].default_value = (b, b * .99, b * .95)
    def dress(s):
        log = [f"{D.lived_in(s)} tables with chopsticks and menu"]; s.tea = None; sc = s.sc; lid = sc.objects.get("doc_laptop0_lid")
        if lid and any(not c.hide_render for c in lid.children_recursive if c.type == "MESH"):
            for k, x, z, w, a in (("bao", -.42, .52, .36, 9), ("boba", -.10, .18, .32, -10), ("star", .30, .20, .20, 14)): o = D.quad("sticker_" + k, w, w, D.mat("sticker_" + k, rough=.35, coat=.35, img=D.sticker(k)), lid, back=True); o.location = (x, .0375, z); o.rotation_euler.y = D.math.radians(a); o.visible_shadow = False
            log.append("3 stickers")
        src = [o for o in sc.objects if o.name.startswith("laid_cup0")]; t = sc.objects.get("table_hero_top")
        if s.mood == "morning" and src and t:
            z = max((t.matrix_world @ B.Vector(c)).z for c in t.bound_box); X = D.boxes_of(s, 2); box = lambda L: (V(*[min(q[i] for q in L) for i in range(3)]), V(*[max(q[i] for q in L) for i in range(3)]))
            for f in range(1, s.N + 1, 2): sc.frame_set(f); X += [box([o.matrix_world @ B.Vector(c) for c in o.bound_box]) for o in sc.objects if o.type == "MESH" and o.name.startswith("doc_laptop0") and not o.hide_render]
            sc.frame_set(s.N // 2); c = V(*D.TEA, z)
            if D.free(X, c, .17, z - .05, z + .55): cup(s, src, c); log.append(f"cup at {[round(x, 2) for x in c]}")
            else: log.append("CUP LEFT OUT: something comes there")
        s.log["dress"] = log
    def go(s):
        s.on = ON[s.mood].split()
        if s.mood == "screen": return {"screen": "grade only"}
        return super().go()


def cup(s, src, at):
    new = {}; root = next((o for o in src if o.parent not in src), src[0]); m0 = root.matrix_world.copy()
    for o in src: n = o.copy(); n.name = "tea_" + o.name; s.sc.collection.objects.link(n); n.hide_render = n.hide_viewport = False; new[o] = n
    for o, n in new.items(): n.parent = new.get(o.parent); n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
    r = new[root]; r.parent = None; r.matrix_world = B.Matrix.Translation(at - m0.translation + V(0, 0, .002)) @ m0; bpy.context.view_layer.update(); s.tea = at


def finish(sc, clip):
    c = base_clip(clip); assert c, "unknown clip " + clip
    log = Look3(c).go() if CLIPS[c] != "screen" else {"screen": "grade only"}; print("SOUNDS beauty3:", c, CLIPS[c], json.dumps(log), flush=True); return "post3:" + CLIPS[c]


if __name__ == "__main__":
    import shutil, hashlib, time
    a, o, clip = os.path.abspath(sys.argv[1]).replace("\\", "/"), os.path.abspath(sys.argv[2]).replace("\\", "/"), sys.argv[3]; b = json.load(open(a + "/built.json")); c = b["code"]; assert a != o; shutil.rmtree(o, ignore_errors=True) if o.startswith(H) else None; os.makedirs(o + "/pack")
    if os.path.isdir(f"{a}/pack/{c}_seq"): shutil.copytree(f"{a}/pack/{c}_seq", f"{o}/pack/{c}_seq")
    bpy.ops.wm.open_mainfile(filepath=f"{a}/pack/{c}.blend"); bpy.context.preferences.filepaths.save_version = 0; g = finish(bpy.context.scene, clip); n = hashlib.md5(f"{clip}{time.time()}".encode()).hexdigest()[:10]; bpy.ops.wm.save_as_mainfile(filepath=f"{o}/pack/{n}.blend", relative_remap=False); b.update(code=n, look="beauty3", grade=g, from_code=c); json.dump(b, open(o + "/built.json", "w")); print("BUILT3", clip, n, g, flush=True)
