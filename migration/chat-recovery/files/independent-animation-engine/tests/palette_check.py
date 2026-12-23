"""Numeric palette check: compare rendered colours at sample points with canon swatches (CIE76 dE in Lab).
Usage: python3 tests/palette_check.py RENDER.png  (expects the lineup_check framing)"""
import sys, json, numpy as np, cv2, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def lab(rgb):
    a = np.uint8([[rgb[::-1]]]); l = cv2.cvtColor(a, cv2.COLOR_BGR2LAB)[0, 0].astype(float)
    return np.array([l[0] * 100 / 255, l[1] - 128, l[2] - 128])
def hx(h): h = h.lstrip('#'); return [int(h[i:i+2], 16) for i in (0, 2, 4)]
# sample points (x,y) in the 1672x941 lineup framing, shared by ORIGINAL and our render
PTS = {"CHAR_01": {"skin": (258, 330), "jacket": (125, 470), "tee": (258, 480), "jeans": (210, 660), "hair": (300, 175)},
       "CHAR_02": {"skin": (658, 330), "apron": (660, 500), "blouse": (520, 385), "pants": (610, 680), "hair": (585, 250)},
       "CHAR_03": {"skin": (1030, 390), "cardigan": (960, 540), "pants": (1000, 690), "hair": (935, 300)},
       "CHAR_04": {"skin": (1418, 300), "blazer": (1290, 470), "shirt": (1418, 460), "pants": (1460, 660), "hair": (1350, 230)}}
def main(render, orig=os.path.join(ROOT, "references/original-character-lineup/family_lineup_ORIGINAL.png")):
    R = cv2.imread(render)[:, :, ::-1]; O = cv2.imread(orig)[:, :, ::-1]
    canon = json.load(open(os.path.join(ROOT, "canon/characters.json")))["characters"]
    rows = []; worst = 0
    for cid, pts in PTS.items():
        for k, (x, y) in pts.items():
            r = np.median(R[y-4:y+5, x-4:x+5].reshape(-1, 3), 0); o = np.median(O[y-4:y+5, x-4:x+5].reshape(-1, 3), 0)
            de = float(np.linalg.norm(lab(r) - lab(o))); worst = max(worst, de)
            rows.append((cid, k, '#%02x%02x%02x' % tuple(int(v) for v in o), '#%02x%02x%02x' % tuple(int(v) for v in r), round(de, 1)))
    for r in rows: print("%-8s %-9s orig %s render %s  dE %5.1f %s" % (*r, "" if r[4] < 12 else "<-- check"))
    print("mean dE %.1f  max %.1f" % (np.mean([r[4] for r in rows]), worst))
    return rows
if __name__ == "__main__": main(sys.argv[1])
