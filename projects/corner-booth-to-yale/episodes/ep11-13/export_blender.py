"""one shot -> WORK/shots/ID with the Blender program itself, for a computer without the bpy module (MacBook):
  blender -b --python export_blender.py -- 12 e2 WORK          (12 = episode, e2 = shot)
Processor only. Needs Pillow in Blender's Python; it says so if it is missing."""
import os, runpy, sys
A = sys.argv[sys.argv.index("--") + 1:]; H = os.path.dirname(os.path.abspath(__file__)); ep, s, W = A[0], A[1], os.path.abspath(A[2]); E = f"{H}/ep{ep}"
try: import PIL
except ImportError: sys.exit("Pillow is missing in Blender's Python: " + sys.executable)
sys.path.insert(0, E); import plan; n, o, _ = plan.info(s); os.environ["FILM_SCENES"] = E; os.makedirs(f"{W}/shots/{s}", exist_ok=True); X = os.path.abspath(H + "/../../../../studio/film/export_shot.py"); sys.path.insert(0, os.path.dirname(X))
sys.argv = [X, f"{s}:{n}:{o:.3f}", f"{W}/shots/{s}", "sub2:.5"]; runpy.run_path(X, run_name="__main__")
