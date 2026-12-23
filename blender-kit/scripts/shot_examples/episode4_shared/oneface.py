"""oneface.py FOLDER_IN FOLDER_OUT : same scene, but every figure keeps ONE face for the whole shot and only its picture changes per frame (faces that are switched on in a moving frame have no past for the motion blur and turn pale)"""
import bpy, sys, os, re, json, time, shutil, hashlib, numpy as np
src, out = sys.argv[1].rstrip("/"), sys.argv[2].rstrip("/"); b = json.load(open(src + "/built.json")); assert not os.path.exists(out), "OUT exists"; N = b["frames"]
bpy.ops.wm.open_mainfile(filepath=f"{src}/pack/{b['code']}.blend"); sc = bpy.context.scene; code = hashlib.md5(f"{out}{time.time()}".encode()).hexdigest()[:10]; G = {}
for o in bpy.data.objects:
    if o.type == "MESH" and re.search(r"_shown\d*$", o.name): G.setdefault((o.name.split("_shown")[0], o.parent and o.parent.name), []).append(o)
def pn(o): return next(n for m in o.data.materials if m for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image)
def co(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", a); return a
vis = {k: [] for k in G}
for f in range(1, N + 1):
    sc.frame_set(f)
    for k, L in G.items(): vis[k].append([o for o in L if not o.hide_render])
os.makedirs(out + "/pack"); done = {}
for k, L in G.items():
    V = vis[k]; used = list(dict.fromkeys(o for v in V for o in v)); n_ = [len(v) for v in V]
    ever = [o for o in used if all(o in v for v in V)]
    if set(n_) == {2} and len(ever) == 1 and len(used) > 2:      # the face of the still was left switched on under the changing ones: drop it
        print("FACE", k, "left-over face dropped", ever[0].name); used.remove(ever[0]); V = [[o for o in v if o is not ever[0]] for v in V]; n_ = [1] * N
    if len(used) < 2: print("FACE", k, "one face, nothing to do", [o.name for o in used]); continue
    if set(n_) != {1}: print("FACE", k, "SKIPPED, shown per frame:", sorted(set(n_))); continue
    one = used[0]; dm = [(o.name, round(float(np.abs(co(o) - co(one)).max()), 4), round(float(np.abs(np.array(o.matrix_local) - np.array(one.matrix_local)).max()), 4)) for o in used if len(o.data.vertices) == len(one.data.vertices)]; print("FACE diff", max(dm, key=lambda q: q[1]), max(dm, key=lambda q: q[2])); bad = [o.name for o in used if len(o.data.vertices) != len(one.data.vertices) or np.abs(co(o) - co(one)).max() > 1e-4 or np.abs(np.array(o.matrix_local) - np.array(one.matrix_local)).max() > 1e-4]
    if bad: print("FACE", k, "SKIPPED, shapes differ", bad); continue
    sw = [f + 1 for f in range(1, N) if V[f][0] is not V[f - 1][0]]; d = f"{out}/pack/{code}_seq/{k[0]}"; os.makedirs(d)
    for f in range(1, N + 1):
        im = pn(V[f - 1][0]).image; p = f"{d}/face_{f:04d}.png"
        if im.packed_file: open(p, "wb").write(im.packed_file.data)
        else: shutil.copyfile(bpy.path.abspath(im.filepath), p)
    nd = pn(one); cs = nd.image.colorspace_settings.name; al = nd.image.alpha_mode; one.animation_data_clear() if one.animation_data and all("hide" in c.data_path for a in [one.animation_data.action] if a for l in a.layers for s in l.strips for q in s.channelbags for c in q.fcurves) else print("other keys stay on", one.name)
    for o in used[1:] + [o for o in L if o not in used]: bpy.data.objects.remove(o, do_unlink=True)
    one.hide_render = one.hide_viewport = False; im = bpy.data.images.load(f"{d}/face_0001.png", check_existing=False); im.name = "faceseq_" + k[0]; im.source = "SEQUENCE"; im.colorspace_settings.name = cs; im.alpha_mode = al; nd.image = im; u = nd.image_user; u.frame_duration = N; u.frame_start = 1; u.frame_offset = 0; u.use_auto_refresh = True; u.use_cyclic = False; done[k[0]] = sw; print("FACE", k, "one face now, picture changes at", sw)
if not done: shutil.rmtree(out); print("ONEFACE nothing to change", src); sys.exit(0)
sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{out}/pack/{code}.blend", relative_remap=False, compress=True)
for im in bpy.data.images:
    if im.source == "SEQUENCE" and im.name.startswith("faceseq_"): im.filepath = f"//{code}_seq/{im.name[8:].split('.')[0]}/face_0001.png"
bpy.ops.wm.save_mainfile(relative_remap=False); print("IMAGES missing", [i.name for i in bpy.data.images if i.filepath and not i.packed_file and not os.path.exists(bpy.path.abspath(i.filepath))])
b.update(code=code, faces_from=b["code"], face_changes=done); json.dump(b, open(out + "/built.json", "w"), indent=1); print("ONEFACE", os.path.basename(out), code, N, "frames")
