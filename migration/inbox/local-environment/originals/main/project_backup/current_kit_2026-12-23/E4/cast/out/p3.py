s=open("cast_ep4.py",encoding="utf-8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
r('if ex in ("for_yale", "snap") and mo is None:','if ex in ("for_yale", "snap", "disbelief") and mo is None:')
r('_shape(q, F["my"], 15.5, F["my"] + 6, F["my"] - 13.5, 2.2, "row", 3.)','_shape(q, F["my"], 15.5, F["my"] + 6, F["my"] - 13.5, 2.2, "row", 3.) if ex != "disbelief" else _shape(q, F["my"], 9.5, F["my"] + 4.5, F["my"] - 7.5, 1.6, "row", 2.2)')
r('Vector((0, 0, .50 * (1 - sm(t / .6))))','Vector((0, 0, 1.0 * (1 - sm(t / .8))))')
r('go(hi + .52 * (1 - close), s)','go(hi + .42 * (1 - close), s)')
open("cast_ep4.py","w",encoding="utf-8").write(s)
t=open("stage2.py",encoding="utf-8").read(); i=t.index('elif w in ("clip3", "clip3s"):'); j=t.index('elif w == "clip1c":')
t=t[:i]+'''elif w in ("clip3", "clip8"):
    f0 = fam("TEEN"); A.place(f0, dict(MK["booth4_leo"], rot=-2), table=T); A.pose(f0, "arms_on_table", table=T) if w == "clip8" else C4.hands_up(f0, T); C4.show(f0, "snap" if w == "clip3" else "satisfied"); leg0(f0); heads["leo"] = hd(f0); print("check leo", A.check(f0, [], T))
    fur = {k: A.Solid([o for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and o.name.startswith(k)]) for k in ("hero_", "table_hero", "chair_4", "table_table4")}; al = lambda g: np.concatenate([A._co(o)[0] for o in A.meshes(g)]); P_ = {}
    for n, x, y, r, e in (("angry1", -2.15, -3.1, 24, "shouting"), ("angry2", 3.0, -2.75, -32, "shouting"), ("angry3", 3.2, -.75, -40, "angry")):
        f = C4.make(n); A.place(f, dict(pos=(x, y), rot=r)); [A.hang(f, A.M(f), s) for s in "RL"]; f.show(e if w == "clip3" else "stunned")
        if w == "clip3" and n == "angry1": print("point", A.pose(f, "point", side="R", target=V(9.3, -2.6, 2.9), stretch=.9))
        A.look_at(f, hd(f0) + V(0, -3.5, 0), body_=0); heads[n] = hd(f); q = al(f); print("hold", n, A.check(f), "furniture", {k: round(v.depth(q)[0], 3) for k, v in fur.items()}, "others", {k: round(A.Solid(A.meshes(g)).depth(q)[0], 3) for k, g in P_.items()}); P_[n] = f
    rg = "booth_four"; shoot(V(.45, -13.6, 6.0), V(.5, .3, 2.95), 29, heads["leo"], 8)
'''+t[j:]
def r2(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a); t=t.replace(a,b)
r2('dict(MK["booth4_leo"], rot=8), table=T); bk = C4.physics_book("PHYS", s=.8); g','dict(MK["booth4_leo"], pos=(MK["booth4_leo"]["pos"][0] - .25, *MK["booth4_leo"]["pos"][1:]), rot=4), table=T); bk = C4.physics_book("PHYS", s=.8); g')
r2('pos=(3.2, 1.30), rot=-42','pos=(2.95, .20), rot=-62'); r2('p = q @ V(.0, -1.98, 0)','p = q @ V(.0, -1.85, 0)')
r2('L_ = [o for o in A.meshes(f) if "_arm" in o.name or "_bd" in o.name]','L_ = A.meshes(f)')
r2('cup.location = (1.72, -.45,','cup.location = (1.30, -.62,')
r2('c = (V(4.6, -7.4, 4.5), V(8.0, .8, 2.9), 36)','c = (V(3.4, -6.6, 5.0), V(8.1, .7, 2.9), 36)')
open("stage2.py","w",encoding="utf-8").write(t)
