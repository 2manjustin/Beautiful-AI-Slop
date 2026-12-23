"""Blender entry point: build, QC and render one scene definition.
   xvfb-run -a blender -b -P scripts/render_scene.py -- SCENE.json OUTDIR [--visemes V.json] [--quality q]
          [--frames A-B] [--shots A,B] [--still FRAME] [--save-blend] [--no-qc-gate]
Frames go to OUTDIR/frames/#####.png ; QC to OUTDIR/qc.json ; build info to OUTDIR/blender_manifest.json"""
import bpy, sys, os, json, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); os.environ["MIOOTH_ROOT"] = ROOT
from engine import scene as S_, qc

argv = sys.argv[sys.argv.index("--") + 1:]
spec_path, out = argv[0], argv[1]
opt = {argv[i]: (argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else True) for i in range(2, len(argv)) if argv[i].startswith("--")}
spec = json.load(open(spec_path))
if opt.get("--quality"): spec["quality"] = opt["--quality"]
os.makedirs(os.path.join(out, "frames"), exist_ok=True)
t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
S = S_.Scene(spec, ROOT).build()
S.perform()
S.lipsync(opt.get("--visemes"))
S.cameras()
report = qc.run(S, ROOT)
json.dump(report, open(os.path.join(out, "qc.json"), "w"), indent=1)
for c in report["checks"]:
    if not c["ok"]: print("QC", c["severity"].upper(), c["check"], c["detail"])
print("QC_PASS", report["pass"])
if not report["pass"] and not opt.get("--no-qc-gate"):
    print("QC gate failed: not rendering (use --no-qc-gate to override for debugging)"); sys.exit(3)
sc = bpy.context.scene
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
f0, f1 = sc.frame_start, sc.frame_end
if opt.get("--frames"): f0, f1 = (int(x) for x in opt["--frames"].split("-"))
if opt.get("--shots"):
    keep = opt["--shots"].split(","); rng = [(S.frame(sh["start_s"]), S.frame(sh["end_s"]) - 1) for sh in spec["shots"] if sh["id"] in keep]
    f0, f1 = min(r[0] for r in rng), max(r[1] for r in rng)
if opt.get("--save-blend"): bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "scene_debug.blend"))
build_s = time.time() - t0
if opt.get("--still"):
    sc.frame_set(int(opt["--still"])); sc.render.filepath = os.path.join(out, "frames", "still_%05d.png" % int(opt["--still"]))
    bpy.ops.render.render(write_still=True)
else:
    sc.frame_start, sc.frame_end = f0, f1
    sc.render.filepath = os.path.join(out, "frames", "")
    bpy.ops.render.render(animation=True)
json.dump(dict(blender=bpy.app.version_string, engine=sc.render.engine, samples=sc.eevee.taa_render_samples,
               resolution=[sc.render.resolution_x, sc.render.resolution_y], fps=sc.render.fps, frames=[f0, f1],
               build_seconds=round(build_s, 1), render_seconds=round(time.time() - t0 - build_s, 1),
               shots=[dict(id=sh["id"], f0=a, f1=b) for sh, _, a, b in S.cams]),
          open(os.path.join(out, "blender_manifest.json"), "w"), indent=1)
print("RENDER_DONE", f"still {opt['--still']}" if opt.get("--still") else f"frames {f0}-{f1}", round(time.time() - t0, 1), "s")
