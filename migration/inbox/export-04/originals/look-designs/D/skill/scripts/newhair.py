"""newhair.py - one hair source for designs D and E: sculpted modules hair_grey (Grandpa) and hair_black (Leo, Mom, Mei), Nai Nai = design E's curl shell."""
import importlib.util, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
def _mod(n):
    s = importlib.util.spec_from_file_location(n + "_mod", f"{HERE}/{n}/hair.py"); m = importlib.util.module_from_spec(s); sys.modules[s.name] = m; s.loader.exec_module(m); return m
GREY, BLACK = _mod("hair_grey"), _mod("hair_black")
def black(cid, f, hp): return BLACK.build(cid, (f.hw, f.hh, f.hd), hp)
def grandpa(f, hp, mat): return GREY.build("GRANDPA", (f.hw, f.hd, f.hh), hp, mat)
def nainai_data(f):
    z = np.load(f"{HERE}/nainai.npz"); return z["V"] * (np.array([f.hw, f.hd, f.hh]) / z["dims"]), z["F"]
