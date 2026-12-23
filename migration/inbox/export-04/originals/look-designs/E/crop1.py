"""python crop1.py : crops sheet from work/*_d.png (draft) without touching the finals"""
import os, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, "work", "dd"); os.makedirs(D, exist_ok=True)
for f in ("F1", "F2", "F3"): shutil.copy(f"{H}/work/{f}_d.png", f"{D}/{f}.png")
subprocess.run([sys.executable, os.path.join(H, "..", "crops.py"), D, os.path.join(H, "work", "crops_d.jpg")])
