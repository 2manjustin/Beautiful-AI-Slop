"""freeze.py NAME : NAME_ride.blend -> NAME_final.blend with its own copy of the face pictures, so NAME can be rebuilt while it renders"""
import bpy, sys, os, shutil
n = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=f"{H}/{n}_ride.blend"); k = 0
for im in bpy.data.images:
    if im.source == "SEQUENCE":
        p = os.path.normpath(bpy.path.abspath(im.filepath)); d = os.path.dirname(p); t = f"{H}/{n}_final_{os.path.basename(d)}"; shutil.copytree(d, t, dirs_exist_ok=True); im.filepath = os.path.join(t, os.path.basename(p)); k += 1
bpy.ops.wm.save_as_mainfile(filepath=f"{H}/{n}_final.blend", copy=True, relative_remap=False); shutil.copy(f"{H}/{n}_ride.track.json", f"{H}/{n}_final.track.json"); print("FROZEN", n, k, "face sequences")
