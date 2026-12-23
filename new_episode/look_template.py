"""look_template.py SCENE.blend OUT_FOLDER [SPEC.json]   puts the approved light and surfaces ("beauty_v3", Episodes 2 to 4) on a finished shot. It never renders.
    python -X utf8 look_template.py D:/my_episode/s3/s3_motion.blend D:/my_episode/s3/look_a
 -> OUT/pack/<code>.blend, OUT/pack/<code>_seq/ (the face pictures), OUT/built.json (code, number of frames, look). The source is only read; OUT must be new.
SPEC (all optional): {"heads": ["TEEN_headm"], "table": "table_hero", "off": ["dress", "steam"]}
  heads = whose faces the light aims at (default: everybody)   table = the table under the warm lamp
  off = parts of the look to leave out: rig pools gloss halo pool beam dust steam sway dof dress kitchen
This is the same path as Episode 4's look4.py; the police light of its last shot is not included."""
import hashlib, json, os, shutil, sys, time
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); KIT = os.environ.get("BRICK_KIT", os.path.dirname(HERE) + "/blender-kit").replace("\\", "/")
if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    src, out = (os.path.abspath(p).replace("\\", "/") for p in sys.argv[1:3]); spec = {"off": ["dress", "steam"], **(json.load(open(sys.argv[3], encoding="utf-8")) if len(sys.argv) > 3 else {})}
    if os.path.exists(out): sys.exit(f"STOP: {out} exists. Every new build gets a new folder, so a checked build is never overwritten")
    sys.path.insert(0, KIT + "/scripts/beauty"); import bpy, beauty_v3 as B, episode4_look4 as L4
    wrong = set(spec["off"]) - set(B.ALL)
    if wrong: sys.exit(f"STOP: unknown parts in off: {sorted(wrong)}; known: {B.ALL}")
    bpy.ops.wm.open_mainfile(filepath=src); bpy.context.preferences.filepaths.save_version = 0; sc = bpy.context.scene
    missing = [n for n in spec.get("heads", []) if n not in bpy.data.objects]
    if missing: sys.exit(f"STOP: these heads are not in the scene: {missing}")
    seq = [(im, bpy.path.abspath(im.filepath)) for im in bpy.data.images if im.source == "SEQUENCE"]
    log = L4.make_look(spec)(os.path.basename(out), "look", [k for k in B.ALL if k not in spec["off"]]).go(); print("LOOK", json.dumps(log))
    code = hashlib.md5(f"{out}{time.time()}".encode()).hexdigest()[:10]; os.makedirs(out + "/pack"); path = f"{out}/pack/{code}.blend"; bpy.ops.file.pack_all()
    for im, p in seq:                                # films of faces cannot be packed: they travel beside the file
        d = f"{out}/pack/{code}_seq/{im.name}"; shutil.copytree(os.path.dirname(p), d); im.filepath = f"{d}/{os.path.basename(p)}"
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=False)
    for im, p in seq: im.filepath = f"//{code}_seq/{im.name}/{os.path.basename(p)}"
    bpy.ops.wm.save_mainfile(compress=True, relative_remap=False)
    lost = [im.name for im in bpy.data.images if im.source in ("FILE", "SEQUENCE") and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath))]
    json.dump(dict(code=code, frames=sc.frame_end, look="beauty_v3", grade="post:look", camera="moving", from_file=src, spec=spec, log=log), open(out + "/built.json", "w"), indent=1)
    print("BUILT", path, sc.frame_end, "frames", "| MISSING PICTURES " + str(lost) if lost else ""); sys.exit(1 if lost else 0)
