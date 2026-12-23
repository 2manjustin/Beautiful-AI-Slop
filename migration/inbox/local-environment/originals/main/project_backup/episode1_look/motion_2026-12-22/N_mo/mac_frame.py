"""mac_frame.py IN.blend FRAME OUT.blend : one frame as a single self-contained file for still_mac.sh (face sequence -> one packed picture)"""
import bpy, sys, os, re, glob
b, f, o = sys.argv[1], int(sys.argv[2]), os.path.abspath(sys.argv[3]); bpy.ops.wm.open_mainfile(filepath=os.path.abspath(b)); sc = bpy.context.scene; sc.frame_set(f)
def trees():
    for m in bpy.data.materials:
        if m.node_tree: yield m.node_tree
for t in trees():
    for n in t.nodes:
        if n.type == "TEX_IMAGE" and n.image and n.image.source == "SEQUENCE":
            u = n.image_user; k = max(1, min(u.frame_duration, f - u.frame_start + 1)) + u.frame_offset; p = bpy.path.abspath(n.image.filepath); m = re.search(r"(\d+)(\.\w+)$", p); q = p[:m.start(1)] + f"{k:0{len(m.group(1))}d}" + m.group(2); assert os.path.exists(q), q
            im = bpy.data.images.load(q); im.colorspace_settings.name = n.image.colorspace_settings.name; im.alpha_mode = n.image.alpha_mode; n.image = im; print("FACE", os.path.basename(q))
bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.pack_all(); sc.frame_start = sc.frame_end = f; bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=o, copy=True, compress=True); print("MACFILE", f, round(os.path.getsize(o) / 1e6, 1), "MB")
