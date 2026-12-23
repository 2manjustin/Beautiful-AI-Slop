import bpy, sys, json
R = "D:/AI slop for claude/render_work/swarm/look4/E4_v3/"
def rd(p, N):
    bpy.ops.wm.open_mainfile(filepath=p); sc = bpy.context.scene; L = [o.name for o in bpy.data.objects if o.type == "MESH" and (("_shown" in o.name) or o.name.startswith(("TEEN", "BABY", "GRANDPA")))]; D = {}
    for f in range(1, N + 1):
        sc.frame_set(f)
        for n in L: o = bpy.data.objects[n]; D[n, f] = (o.hide_render, [round(v, 3) for r in o.matrix_world for v in r])
    return D
for a in sys.argv[1:]:
    J = [json.load(open(R + x + "/built.json")) for x in (a, a + "_r1")]; A, B = [rd(f"{R}{x}/pack/{j['code']}.blend", j["frames"]) for x, j in zip((a, a + "_r1"), J)]
    print(a, "visibility differs:", [k for k in A if k in B and A[k][0] != B[k][0]][:10], "| visible and moved:", [k for k in A if k in B and not A[k][0] and max(abs(x - y) for x, y in zip(A[k][1], B[k][1])) > .002][:10], "| missing", [k for k in A if k not in B][:5], flush=True)
