"""run7c.py SHOT : s7c_m exactly as in b3, then tuck.py on the finished shot"""
import sys, os; sys.dont_write_bytecode = True; HB = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HB)
import run3, shots3, tuck; Z = run3.Z; import look
import json; FR = {int(f) for f, r in json.load(open(os.path.dirname(HB) + "/s7c_c/vis_before.json"))["None"]["R"].items() if r[0] > .003} - {46, 59, 72, 96, 109, 121, 122} | {53, 66, 79}; print("SOUNDS frames changed", len(FR), sorted(FR))
b_, t_, fn, *pre = shots3.S["s7c_m"]; shots3.S["s7c_e"] = (b_, t_, fn, *pre); f0 = look.finish
def fin(sc, w): f0(sc, w); tuck.tuck(Z.FIG["TEEN"], sc.frame_end, frames=FR, sides="R")
look.finish = fin
if __name__ == "__main__": run3.go(sys.argv[1])
