"""python shotE.py F1,F2,F3 : E's frames (snapshot in snapE/) with hair.py -> snapE/F*.png"""
import sys, os
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/snapE", H + "/snapE/skill/scripts"]
import hair, figure_e as FE, shots
for c in ("TEEN", "MOM", "GIRL"): setattr(FE.Figure, "_h_" + c, (lambda c: lambda self: hair.build(c, (self.hw, self.hh, self.hd), self.hp))(c))
for f in sys.argv[1].split(","): shots.run(f, "final")
