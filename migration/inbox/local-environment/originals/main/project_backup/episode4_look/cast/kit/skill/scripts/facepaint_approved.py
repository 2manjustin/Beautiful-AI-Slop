"""facepaint.py - continuous faces for talking heads.  Runs the figure's own texb.face() through a recording pen, keeps its skin lines, freckles
and brows, and replaces only the eyes (lid, gaze) and the mouth (open / wide / smile).  Follows any later change of texb automatically."""
import texb as TB
BK = TB.BK; EDGE = {"GRANDPA": dict(w=17.5, h=17.5, dy=-2.2)}
class Rec(TB.Pen):
    F = None; browup = 0.; mouth = False
    def _what(s, x, y, c):
        F = s.F
        if tuple(c[:3]) == tuple(TB.SKL): return "skin"
        if min(abs(x - F["ex"]), abs(x + F["ex"])) < 12 and abs(y - F["ey"]) < 13.5: return "eye"
        if F["brow"] and y > F["by"] - 9 and abs(abs(x) - F["ex"]) < 14: return "brow"
        if abs(x) < F["mw"] + 9 and y < F["my"] + 13: return "mouth"
        return "other"
    def _ok(s, pts, c):
        k = s._what(sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), c); return k if not (k == "eye" or (k == "mouth" and s.mouth)) else None
    def ell(s, x, y, rx, ry, c, bl=0): s._ok([(x, y)], c) and super().ell(x, y, rx, ry, c, bl)
    def stroke(s, pts, w, c, taper=0.0, bl=0):
        k = s._ok(pts, c)
        if k: super().stroke([(x, y + s.browup) for x, y in pts] if k == "brow" else pts, w, c, taper, bl)
    def poly(s, pts, c): s._ok(pts, c) and super().poly(pts, c)
def mouth(q, cid, op, wd, smile=1.0):
    """one mouth from continuous parameters: op 0 shut .. 1 wide open, wd -1 round .. +1 spread, smile = lifted corners"""
    F = TB.FACE[cid]; g = EDGE.get(cid); W0, H, my = (g["w"], g["h"], F["my"] + g["dy"]) if g else (F["mw"] * .80, 14.5, F["my"] + 2); LIP = {"MOM": (222, 118, 106, 255), "GRANDMA": (178, 84, 66, 255)}.get(cid)
    ro = max(0., -wd); sp = max(0., wd); w = W0 * (1 + .14 * sp - .54 * ro) * (1 - .10 * max(0, op - .5)); h = H * op ** .9 * (1 + .45 * ro); sm = 4.2 * smile * (.25 + .75 * sp) * (1 - ro); n = 28
    X = [-1 + 2 * i / n for i in range(n + 1)]; top = [(w * x, my + sm * x * x + ro * h * .34 * max(0, 1 - x * x) ** .5) for x in X]; bot = [(w * x, my + sm * x * x - h * max(0, 1 - x * x) ** (.62 - .12 * ro)) for x in X]; a = min(1., max(0., (h - .6) / 1.8))      # a = how far the lips have parted: fades the closed line into the open mouth
    if a < 1:
        c = lambda col: (*col[:3], int(col[3] * (1 - a)))
        if LIP: q.stroke([(-w, my + sm), (0, my + 1.4), (w, my + sm)], 3.4, c(LIP), .7); q.stroke([(-w, my + sm), (0, my - 2.2), (w, my + sm)], 3.8, c(LIP), .7)
        q.stroke([(x * w * 1.1, my + sm * 1.35 * x * x - h * .5) for x in (-1, -.5, 0, .5, 1)], 2.6, c(BK), .35)
        if a <= 0: return
    al = lambda col, k=1.: (*col[:3], int(col[3] * a * k))
    if LIP: q.stroke([(b[0] * 1.03, b[1] - 1.0) for b in bot[::4]], 4.4, al(LIP)); q.stroke([(b[0] * 1.02, b[1] + .8) for b in top[::4]], 3.2, al(LIP))
    q.poly(top + bot[::-1], al((34, 14, 13, 255)))
    if op > .55 and not ro: q.poly([b for b in bot if b[1] < my - h * .70] + [(0, my - h * .70)], al((126, 44, 38, 255), min(1, (op - .55) / .2)))
    tw = min(1., max(0., (.46 - op) / .12)) * min(1., max(0., (sp - .5) / .2)); WH = (250, 246, 238, 255)       # tw = teeth together (grin, s, t)
    tt = min(4.4, h * .42) * (1 - .55 * ro); q.poly(top[1:-1] + [(b[0], max(b[1], p[1] - tt)) for p, b in zip(top[1:-1], bot[1:-1])][::-1], al(WH))
    if sp > .3 and op < .60: k = min(3.4, h * .34) * min(1, (.60 - op) / .15); q.poly(bot[1:-1] + [(b[0], min(p[1], b[1] + k)) for p, b in zip(top[1:-1], bot[1:-1])][::-1], al((240, 234, 224, 255)))
    if tw > 0: q.poly(top[1:-1] + bot[1:-1][::-1], al(WH, tw)); q.stroke([(p[0] * .93, (p[1] + b[1]) / 2) for p, b in zip(top[2:-1:4], bot[2:-1:4])], .7, al((120, 104, 96, 255), tw))
    q.stroke(top[::4], 1.8, al(BK)); q.stroke(bot[::4], 1.5, al(BK))
    if sp > .2: q.stroke([(-w - 2.0 * sp, my + sm + 1.3 * sp), (-w, my + sm)], 1.8, al(BK)); q.stroke([(w, my + sm), (w + 2.0 * sp, my + sm + 1.3 * sp)], 1.8, al(BK))
def eyes(q, cid, lid, gaze):
    F = TB.FACE[cid]; e, ey, rx, ry = F["ex"], F["ey"], F["rx"], F["ry"]
    for s in (-1, 1):
        x = s * e
        if lid > .86: q.stroke([(x - 6.6, ey - 2.4), (x, ey - 1.4), (x + 6.6, ey - 2.4)], 2.4, BK, .2); continue
        r = max(1.6, ry * (1 - lid)); y = ey - 2.2 * lid; x0 = x; x += gaze[0]; y += gaze[1]; q.ell(x, y, rx * (1 + .10 * lid), r, BK)
        if lid < .5: q.ell(x + 1.9, y + r * .42, 2.0, 3.1 * (1 - lid), (255, 252, 246, 255))
        if F.get("lash"):
            for k, (dx, dy) in enumerate(((8.5, 6.8), (10.2, 3.4))): q.stroke([(x0 + s * rx * .75, y + r * (.62 - .25 * k)), (x0 + s * dx, y + (dy + 1.4) * (1 - lid))], 1.5, BK, .2)
def paint(cid, ex, lid=0., gaze=(0, 0), mo=None, browup=0.):
    keep = TB.Pen; Rec.F = TB.FACE[cid]; Rec.browup = browup; Rec.mouth = mo is not None; box = []
    def mk(): box.append(Rec()); return box[-1]
    TB.Pen = mk
    try: TB.face(cid, ex)
    finally: TB.Pen = keep
    q = TB.Pen(); q.im = box[0].im; eyes(q, cid, lid, gaze)
    if mo is not None: mouth(q, cid, *mo)
    return q.im
