"""ref_prep.py — cut texture patches + expression face decals from the approved lineup sheets (Pillow + numpy only).

    python ref_prep.py [ID ...] [--debug]

Writes characters/<ID>/tex/:
  body.png        hero crop at 2x, RGBA (alpha = figure mask, colours bled outward), printed face replaced by clean skin
  hair.png        L mask (1x crop res) of the hair / hat zone that figure_ref extrudes into a solid
  face_<expr>.png and face_<expr>_talk.png   RGBA decals (face rect at 4x): eyes/brows/glasses/moustache from the
                  sheet, brows re-posed and mouth re-painted per expression in the character's own ink colour
  colors.json     sampled flat colours per part (used on sides / backs)
"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from ref_specs import SPECS

SHEETS = {"A": os.path.join(ROOT, "assets", "sheet_A.png"), "B": os.path.join(ROOT, "assets", "sheet_B.png")}
UP = 2       # body texture upscale
FUP = 4      # face decal upscale
EXPRS = ["smile", "grin", "open", "frown", "flat", "smirk", "worried", "sad", "shock", "angry"]


def hexrgb(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def sheet_mask(a):
    """figure-vs-beige-background mask for a whole sheet (float 0..1)."""
    L = np.median(a[:, :30], axis=1); R = np.median(a[:, -30:], axis=1)
    t = np.linspace(0, 1, a.shape[1])[None, :, None]
    bg = L[:, None, :] * (1 - t) + R[:, None, :] * t
    lum = a.mean(2); blum = bg.mean(2)
    cd = np.linalg.norm((a - lum[..., None]) - (bg - blum[..., None]), axis=2)
    score = cd * 2.0 + np.maximum(np.abs(lum - blum) - 18, 0)
    m = np.clip((score - 10) / 8, 0, 1)
    # close small gaps, fill holes
    mi = Image.fromarray((m * 255).astype(np.uint8))
    mi = mi.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3))
    hard = mi.point(lambda v: 255 if v > 100 else 0)
    inv = Image.eval(hard, lambda v: 255 - v)
    ImageDraw.floodfill(inv, (0, 0), 128)
    holes = np.asarray(inv) == 255
    m = np.asarray(mi).astype(np.float32) / 255
    m[holes] = 1.0
    return m


def bleed(rgb, alpha, iters=12):
    """push colours of opaque pixels outward into transparent ones (texture padding)."""
    rgb = rgb.copy(); w = (alpha > 0.5).astype(np.float32)
    for _ in range(iters):
        acc = np.zeros_like(rgb); cnt = np.zeros(w.shape, np.float32)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)):
            acc += np.roll(np.roll(rgb * w[..., None], dy, 0), dx, 1)
            cnt += np.roll(np.roll(w, dy, 0), dx, 1)
        new = (w == 0) & (cnt > 0)
        rgb[new] = acc[new] / cnt[new][:, None]
        w = np.maximum(w, new.astype(np.float32))
    return rgb, w


def blur(a, r):
    """approx. gaussian blur of a 2-D float array (3 separable box passes)."""
    r = max(1, int(r / 1.7))
    out = a.astype(np.float64)
    for _ in range(3):
        for ax in (0, 1):
            pad = [(0, 0), (0, 0)]; pad[ax] = (r + 1, r)
            c = np.cumsum(np.pad(out, pad, mode="edge"), axis=ax)
            n = out.shape[ax]
            hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax)
            lo = np.take(c, np.arange(0, n), axis=ax)
            out = (hi - lo) / (2 * r + 1)
    return out.astype(np.float32)


def smooth_fill(img, keep, radius):
    """normalized-convolution fill: blur of kept pixels / blur of the keep mask."""
    k = keep.astype(np.float32)
    num = np.stack([blur(img[..., c] * k, radius) for c in range(3)], -1)
    den = blur(k, radius)
    return num / np.maximum(den, 1e-4)[..., None]


def label(mask):
    """4-connected components (small images)."""
    H, W = mask.shape; lab = np.zeros((H, W), np.int32); n = 0
    for y in range(H):
        for x in range(W):
            if mask[y, x] and not lab[y, x]:
                n += 1; st = [(y, x)]; lab[y, x] = n
                while st:
                    cy, cx = st.pop()
                    for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                        if 0 <= ny < H and 0 <= nx < W and mask[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; st.append((ny, nx))
    return lab, n


# ---------------------------------------------------------------------------------------------- face decals
def face_layers(cid, S, sheet_rgb):
    x0, x1, y0, y1 = S["face"]
    crop = Image.fromarray(sheet_rgb.astype(np.uint8)).crop((x0, y0, x1, y1))
    W, H = (x1 - x0) * FUP, (y1 - y0) * FUP
    f = np.asarray(crop.resize((W, H), Image.LANCZOS)).astype(np.float32)
    skin_ref = hexrgb(S["skin"])
    # local skin estimate (iterate: exclude anything far from skin)
    med = np.median(f.reshape(-1, 3), axis=0)
    keep = np.linalg.norm(f - med, axis=2) < 45
    local = smooth_fill(f, keep, 6 * FUP)
    for _ in range(3):
        d = np.linalg.norm(f - local, axis=2)
        feat = np.asarray(Image.fromarray(((d > 16) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(4 * FUP + 1))) > 0
        keep = (d < 22) & ~feat
        local = smooth_fill(f, keep, 6 * FUP)
    d = np.linalg.norm(f - local, axis=2)
    # darker-than-skin features weigh more (ink); soft ramp for anti-aliased print edges
    dark = np.maximum(local.mean(2) - f.mean(2), 0)
    score = np.maximum(d, dark * 1.4)
    alpha = np.clip((score - 20) / 30, 0, 1)
    if S.get("robot"):
        return f, local, alpha, {}
    # components
    hard = alpha > 0.5
    small = np.asarray(Image.fromarray((hard[::2, ::2] * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))) > 0
    lab, n = label(small)   # labelled on an eroded mask so thin bridges (brow touching fringe) separate
    lab = np.asarray(Image.fromarray(lab.astype(np.int32)).resize((W, H), Image.NEAREST))
    for _ in range(3):      # grow labels back over the full feature mask
        grown = np.asarray(Image.fromarray(lab.astype(np.int32)).filter(ImageFilter.MaxFilter(3)))
        lab = np.where((lab == 0) & hard, grown, lab)
    x0f, y0f = S["face"][0], S["face"][2]
    for bi, (bx0, bx1, by0, by1) in enumerate(S.get("brows", [])):   # manual brow boxes (sheet px)
        n += 1
        X0, X1, Y0, Y1 = [int(round(v)) for v in ((bx0 - x0f) * FUP, (bx1 - x0f) * FUP, (by0 - y0f) * FUP, (by1 - y0f) * FUP)]
        sl = (slice(max(0, Y0), Y1), slice(max(0, X0), X1))
        lab = lab.copy(); lab[sl] = np.where(alpha[sl] > 0.3, n, 0)
    comps = []
    for i in range(1, n + 1):
        ys, xs = np.nonzero(lab == i)
        if len(ys) < 6 * FUP * FUP:
            continue
        bd = 2 * FUP
        if i > n - len(S.get("brows", [])):
            pass
        elif xs.min() < bd or xs.max() > W - bd or ys.max() > H - bd or (ys.min() < bd and xs.max() - xs.min() > W * 0.45):
            continue   # touches the face-rect border: hair fringe / chin shading, not print
        comps.append(dict(manual_brow=i > n - len(S.get("brows", [])), i=i, x0=xs.min(), x1=xs.max(), y0=ys.min(), y1=ys.max(), cx=xs.mean(), cy=ys.mean(), n=len(ys)))
    roles = classify(cid, comps, W, H)
    kept = [c["i"] for c in comps if roles[c["i"]] != "drop"]
    fm = np.isin(lab, kept)
    fm = np.asarray(Image.fromarray((fm * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9))) > 0
    alpha = alpha * fm
    return f, local, alpha, dict(lab=lab, comps=comps, roles=roles)


def classify(cid, comps, W, H):
    """assign each printed component a role: brow / eye / mouth / static."""
    roles = {}
    ov = FACE_OVERRIDE.get(cid, {})
    mouth_c = None
    cands = [c for c in comps if c["cy"] > H * ov.get("mouth_min", 0.55) and abs(c["cx"] - W / 2) < W * 0.22
             and (c["x1"] - c["x0"]) < W * ov.get("mouth_maxw", 0.45)]
    if cands:
        mouth_c = max(cands, key=lambda c: c["n"])
    eyes = [c for c in comps if H * ov.get("eye_min", 0.15) < c["cy"] < H * ov.get("eye_max", 0.6)
            and (c["x1"] - c["x0"]) < W * 0.2 and (c["y1"] - c["y0"]) > H * 0.07 and c is not mouth_c]
    eyes = sorted(eyes, key=lambda c: -c["n"])[:2]
    ey = np.mean([c["cy"] for c in eyes]) if eyes else H * 0.4
    for c in comps:
        if c is mouth_c:
            roles[c["i"]] = "mouth"
        elif any(c is e for e in eyes):
            roles[c["i"]] = "eye"
        elif c["i"] > max(cc["i"] for cc in comps) - 0 and False:
            pass
        elif c.get("manual_brow") or not ov.get("no_brows") and c["cy"] < ey - H * 0.06 and (c["x1"] - c["x0"]) > W * 0.08 and (c["y1"] - c["y0"]) < H * 0.16 \
                and abs(c["cx"] - W / 2) > W * 0.08:
            roles[c["i"]] = "brow"
        elif mouth_c is not None and c["n"] < mouth_c["n"] * 0.35 and abs(c["cy"] - mouth_c["cy"]) < H * 0.12:
            roles[c["i"]] = "drop"     # lip shading next to the mouth: would stay put while the mouth changes
        else:
            roles[c["i"]] = "static"
    return roles


FACE_OVERRIDE = {
    "GRANDMA": {"no_brows": True},
    "GRANDPA": {"mouth_min": 0.6},
    "CHEF": {"mouth_min": 0.7},
    "MR_WU": {"mouth_min": 0.6},
}


def sprite(f, alpha, lab, ids, pad=4):
    m = np.isin(lab, ids)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * pad + 1))) > 0
    a = alpha * m
    rgba = np.dstack([f, a * 255]).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def paste(canvas, spr, dx=0, dy=0, angle=0.0, centre=None, flipv=False, scale=1.0):
    s = spr
    if flipv or angle or scale != 1.0:
        bb = s.getbbox()
        if not bb:
            return
        piece = s.crop(bb)
        if flipv:
            piece = piece.transpose(Image.FLIP_TOP_BOTTOM)
        if scale != 1.0:
            piece = piece.resize((max(1, int(piece.width * scale)), max(1, int(piece.height * scale))), Image.LANCZOS)
        if angle:
            piece = piece.rotate(angle, resample=Image.BICUBIC, expand=True)
        cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        layer.paste(piece, (int(cx - piece.width / 2 + dx), int(cy - piece.height / 2 + dy)))
        canvas.alpha_composite(layer)
    else:
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        layer.paste(s, (int(dx), int(dy)))
        canvas.alpha_composite(layer)


def ink_of(f, alpha, lab, ids):
    m = np.isin(lab, ids) & (alpha > 0.8)
    if m.sum() < 5:
        return (30, 22, 18)
    px = f[m]; lum = px.mean(1)
    sel = px[lum <= np.percentile(lum, 40)]
    return tuple(int(v) for v in sel.mean(0))


def paint_mouth(canvas, kind, box, ink, stroke, lip=None):
    """paint a mouth variant inside box=(x0,y0,x1,y1) (the default mouth's bbox), print style."""
    d = ImageDraw.Draw(canvas)
    x0, y0, x1, y1 = box; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2; mw = max(x1 - x0, 1)
    ink = tuple(ink) + (255,)
    dark = (40, 18, 16, 255); tongue = (205, 82, 88, 255); teeth = (252, 250, 246, 255)
    s = int(max(3, stroke))
    if kind in ("grin", "open", "talk"):
        w, h = {"grin": (mw * 1.05, mw * 0.46), "open": (mw * 0.52, mw * 0.5), "talk": (mw * 0.62, mw * 0.36)}[kind]
        top = cy - h * 0.3 if kind == "grin" else cy - h / 2
        shape = Image.new("L", canvas.size, 0); sd = ImageDraw.Draw(shape)
        if kind == "grin":
            sd.chord([cx - w / 2, top - h, cx + w / 2, top + h], 0, 180, fill=255)
        else:
            sd.ellipse([cx - w / 2, top, cx + w / 2, top + h], fill=255)
        fill = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); fd = ImageDraw.Draw(fill)
        fd.rectangle([cx - w, top - h, cx + w, top + 2 * h], fill=dark)
        fd.ellipse([cx - w * 0.3, top + h * 0.55, cx + w * 0.3, top + h * 1.4], fill=tongue)
        if kind != "open":
            fd.rectangle([cx - w, top - h, cx + w, top + h * (0.28 if kind == "grin" else 0.3)], fill=teeth)
        fill.putalpha(shape)
        canvas.alpha_composite(fill)
        ol = Image.new("RGBA", canvas.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ol)
        if kind == "grin":
            od.chord([cx - w / 2, top - h, cx + w / 2, top + h], 0, 180, outline=ink, width=s)
        else:
            od.ellipse([cx - w / 2, top, cx + w / 2, top + h], outline=ink, width=s)
        canvas.alpha_composite(ol)
    elif kind == "shock":
        w, h = mw * 0.34, mw * 0.46
        d.ellipse([cx - w / 2, cy - h / 2 + h * 0.1, cx + w / 2, cy + h / 2 + h * 0.1], fill=dark, outline=ink, width=s)
    elif kind == "flat":
        d.line([cx - mw * 0.3, cy, cx + mw * 0.3, cy], fill=ink, width=s)
        for ex in (cx - mw * 0.3, cx + mw * 0.3):
            d.ellipse([ex - s / 2, cy - s / 2, ex + s / 2, cy + s / 2], fill=ink)


def build_faces(cid, S, f, local, alpha, info, outdir):
    lab, comps, roles = info["lab"], info["comps"], info["roles"]
    W, H = f.shape[1], f.shape[0]
    ids = lambda r: [c["i"] for c in comps if roles[c["i"]] == r]
    by_i = {c["i"]: c for c in comps}
    static = sprite(f, alpha, lab, ids("static"))
    eyes = sprite(f, alpha, lab, ids("eye"))
    brows = [(by_i[i], sprite(f, alpha, lab, [i])) for i in ids("brow")]
    mouth_ids = ids("mouth")
    mouth = sprite(f, alpha, lab, mouth_ids) if mouth_ids else None
    if mouth_ids:
        mc = by_i[mouth_ids[0]]; mbox = (mc["x0"], mc["y0"], mc["x1"], mc["y1"])
        stroke = max(3, mc["n"] / max(1, (mc["x1"] - mc["x0"])) * 0.9)
    else:
        mbox = (W * 0.38, H * 0.7, W * 0.62, H * 0.8); stroke = 2.5 * FUP
    ink = ink_of(f, alpha, lab, mouth_ids or ids("eye"))
    print('  mouth', mbox, 'stroke', round(stroke, 1), 'ink', ink, 'roles', {r: len(ids(r)) for r in ('eye', 'brow', 'mouth', 'static')})
    default_mouth = S.get("default_mouth", "smile")   # what the sheet's printed mouth is
    mh = mbox[3] - mbox[1]
    for e in EXPRS:
        for talk in (False, True):
            cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            paste(cv, static)
            # eyes
            if e == "shock":
                for c in [by_i[i] for i in ids("eye")]:
                    paste(cv, sprite(f, alpha, lab, [c["i"]]), scale=1.18)
            else:
                paste(cv, eyes)
            # brows
            for c, spr in brows:
                left = c["cx"] < W / 2
                sg = 1 if left else -1
                if e in ("grin", "open", "shock"):
                    paste(cv, spr, dy=-H * 0.04)
                elif e in ("worried", "sad"):
                    paste(cv, spr, dy=-H * 0.02, angle=13 * sg)
                elif e in ("angry", "frown"):
                    paste(cv, spr, dy=H * 0.015, angle=-13 * sg)
                elif e == "smirk":
                    paste(cv, spr, dy=-H * 0.035 if left else H * 0.01, angle=0 if left else -8 * sg)
                else:
                    paste(cv, spr)
            # mouth
            kind = e
            if talk:
                kind = "talk" if e not in ("shock", "grin") else ("open" if e == "grin" else "shock")
            if mouth is not None and kind in ("smile", "smirk", "frown", "sad", "worried", "angry"):
                base_is_smile = default_mouth in ("smile", "smirk")
                want_smile = kind in ("smile", "smirk")
                flip = base_is_smile != want_smile
                if kind == "smirk":
                    paste(cv, mouth, dx=(mbox[2] - mbox[0]) * 0.12, dy=-mh * 0.1, angle=9, flipv=flip)
                elif kind == "worried":
                    paste(cv, mouth, flipv=flip, scale=0.7, dy=mh * 0.4)
                elif kind in ("frown", "sad", "angry"):
                    paste(cv, mouth, flipv=flip, scale=0.85, dy=mh * 0.5 if flip else 0)
                else:
                    paste(cv, mouth, flipv=flip)
            else:
                paint_mouth(cv, kind, mbox, ink, stroke)
            cv.save(os.path.join(outdir, f"face_{e}{'_talk' if talk else ''}.png"))


# ---------------------------------------------------------------------------------------------- body
def prep(cid, debug=False):
    S = SPECS[cid]
    outdir = os.path.join(ROOT, "characters", cid, "tex"); os.makedirs(outdir, exist_ok=True)
    rgb = np.asarray(Image.open(SHEETS[S["sheet"]]).convert("RGB")).astype(np.float32)
    mask = sheet_mask(rgb)
    cx0, cy0, cw, ch = S["crop"]
    sub = rgb[cy0:cy0 + ch, cx0:cx0 + cw].copy(); m = mask[cy0:cy0 + ch, cx0:cx0 + cw].copy()
    # keep only this figure: zero mask outside the union of its part rects (neighbours / held props)
    keep = np.zeros_like(m)
    def addrect(r, pad=6):
        x0, x1, y0, y1 = r
        keep[max(0, y0 - cy0 - pad):max(0, y1 - cy0 + pad), max(0, x0 - cx0 - pad):max(0, x1 - cx0 + pad)] = 1
    for key in ("head", "torso", "legs", "handL", "handR", "base"):
        if key in S:
            addrect(S[key])
    for key in ("armL", "armR"):
        if key in S:
            tx, ty, bx, by, w = S[key]
            addrect((int(min(tx, bx) - w / 2), int(max(tx, bx) + w / 2), ty, by))
    # hair zone: whole width above the neck
    hx = S.get("hair_x", (cx0, cx0 + cw))
    keep[:max(0, S["neck"] - cy0), max(0, hx[0] - cx0):max(0, hx[1] - cx0)] = 1
    for (ex0, ex1, ey0, ey1) in S.get("hair_exclude", []):   # held props poking into the head zone
        keep[max(0, ey0 - cy0):max(0, ey1 - cy0), max(0, ex0 - cx0):max(0, ex1 - cx0)] = 0
    m *= keep
    # clean the printed face -> smooth skin
    f, local, falpha, info = face_layers(cid, S, rgb)
    fx0, fx1, fy0, fy1 = S["face"]
    skin_small = np.asarray(Image.fromarray(local.clip(0, 255).astype(np.uint8)).resize((fx1 - fx0, fy1 - fy0), Image.LANCZOS)).astype(np.float32)
    a_small = np.asarray(Image.fromarray((falpha * 255).astype(np.uint8)).resize((fx1 - fx0, fy1 - fy0), Image.BILINEAR)).astype(np.float32) / 255
    a_small = np.asarray(Image.fromarray((a_small * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))).astype(np.float32) / 255
    if S.get("robot"):
        # screen: paint out the eyes with the screen's own dark glass
        a_small = np.clip(a_small * 1.0, 0, 1)
        dark = np.median(sub[fy0 - cy0:fy1 - cy0, fx0 - cx0:fx1 - cx0].reshape(-1, 3), axis=0)
        reg = sub[fy0 - cy0:fy1 - cy0, fx0 - cx0:fx1 - cx0]
        lum = reg.mean(2, keepdims=True)
        bright = np.clip((lum - 70) / 40, 0, 1)
        bright = np.asarray(Image.fromarray((bright[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))).astype(np.float32)[..., None] / 255
        # keep the rim of the screen intact
        inner = np.zeros(bright.shape); inner[6:-6, 6:-6] = 1
        bright *= inner
        reg[:] = reg * (1 - bright) + dark * bright
    else:
        reg = sub[fy0 - cy0:fy1 - cy0, fx0 - cx0:fx1 - cx0]
        aa = a_small[..., None]
        # only repaint inside the head's skin (keep hair fringe pixels that intrude)
        reg[:] = reg * (1 - aa) + skin_small * aa
    if S.get("robot"):
        # the sheet robot holds a tray across its chest: rebuild those rows from the rows above / below
        tx0, tx1, ty0, ty1 = S["torso"]
        r0, r1 = 528 - cy0, 584 - cy0
        top = sub[r0 - 2, tx0 - cx0:tx1 - cx0].copy(); bot = sub[r1 + 2, tx0 - cx0:tx1 - cx0].copy()
        for r in range(r0, r1):
            t = (r - r0) / (r1 - r0)
            sub[r, tx0 - cx0:tx1 - cx0] = top * (1 - t) + bot * t
    # colours
    def med(r, exclude_face=False):
        x0, x1, y0, y1 = r
        reg = sub[y0 - cy0:y1 - cy0, x0 - cx0:x1 - cx0]; mm = m[y0 - cy0:y1 - cy0, x0 - cx0:x1 - cx0] > 0.9
        if mm.sum() < 10:
            return None
        return [float(v) / 255 for v in np.median(reg[mm], axis=0)]
    cols = {}
    for key in ("torso", "legs", "handL", "handR", "head", "base"):
        if key in S:
            cols[key] = med(S[key])
    for key in ("armL", "armR"):
        if key in S:
            tx, ty, bx, by, w = S[key]
            cols[key] = med((int((tx + bx) / 2 - w / 3), int((tx + bx) / 2 + w / 3), ty + 10, by - 10))
    if "shoe" in S:
        sy, sx0, sx1 = S["shoe"]; cols["shoe"] = med((sx0, sx1, sy + 4, S["ground"] - 2))
    # hair mask: inside the head zone, not skin, not the printed face
    hz = np.zeros_like(m)
    hz[:max(0, S["neck"] - cy0), :] = m[:max(0, S["neck"] - cy0), :]
    skin = hexrgb(S["skin"])
    hx0, hx1, hy0, hy1 = S["head"]
    headsk = sub[max(hy0, fy0) - cy0:hy1 - cy0, hx0 - cx0:hx1 - cx0]
    skin_med = np.median(headsk.reshape(-1, 3), axis=0)
    dsk = np.linalg.norm(sub - skin_med, axis=2)
    nonskin = dsk > S.get("skin_tol", 48)
    hair = (hz > 0.5) & nonskin
    hair[fy0 - cy0:fy1 - cy0, fx0 - cx0:fx1 - cx0] = False
    if S.get("robot"):
        hair[:] = False
    hm = Image.fromarray((hair * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    hm.save(os.path.join(outdir, "hair.png"))
    hair_px = sub[np.asarray(hm) > 0]
    cols["hair"] = [float(v) / 255 for v in np.median(hair_px, axis=0)] if len(hair_px) > 20 else [float(v) / 255 for v in hexrgb(S["hair"])]
    cols["skin"] = [float(v) / 255 for v in skin_med]
    json.dump(cols, open(os.path.join(outdir, "colors.json"), "w"), indent=1)
    # body texture: 2x, bleed colours outward, alpha = mask
    big = np.asarray(Image.fromarray(sub.clip(0, 255).astype(np.uint8)).resize((cw * UP, ch * UP), Image.LANCZOS)).astype(np.float32)
    big = np.asarray(Image.fromarray(big.astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2))).astype(np.float32)
    mb = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((cw * UP, ch * UP), Image.BILINEAR)).astype(np.float32) / 255
    mb_core = np.asarray(Image.fromarray((mb * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))).astype(np.float32) / 255
    col, w = bleed(big, mb_core, iters=10)
    # alpha: full inside the mask and in a padded band (bled colours) so small silhouette misses stay on-model
    a = np.clip(np.maximum(mb, w), 0, 1)
    Image.fromarray(np.dstack([col, a * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(os.path.join(outdir, "body.png"))
    # hair-only texture (sides of the extruded hair re-sample it; non-hair -> transparent -> flat hair colour)
    hb = np.asarray(hm.resize((cw * UP, ch * UP), Image.BILINEAR)).astype(np.float32) / 255
    hb = np.asarray(Image.fromarray((hb * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(5))).astype(np.float32) / 255
    hcol, _ = bleed(big, hb, iters=4)
    Image.fromarray(np.dstack([hcol, hb * 255]).clip(0, 255).astype(np.uint8), "RGBA").save(os.path.join(outdir, "hairtex.png"))
    if not S.get("robot"):
        build_faces(cid, S, f, local, falpha, info, outdir)
    if debug:
        dbg(cid, S, sub, m, hair, info, f, falpha, outdir)
    print(cid, "ok", {k: (None if v is None else [round(x, 2) for x in v]) for k, v in cols.items()})


def dbg(cid, S, sub, m, hair, info, f, falpha, outdir):
    cx0, cy0, cw, ch = S["crop"]
    im = Image.fromarray(sub.clip(0, 255).astype(np.uint8)).convert("RGBA")
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    hz = np.zeros((ch, cw, 4), np.uint8); hz[hair] = (255, 0, 255, 110); ov.alpha_composite(Image.fromarray(hz, "RGBA"))
    def R(r, c):
        x0, x1, y0, y1 = r; d.rectangle([x0 - cx0, y0 - cy0, x1 - cx0, y1 - cy0], outline=c, width=1)
    for key, c in (("head", (255, 255, 0, 255)), ("face", (0, 255, 0, 255)), ("torso", (255, 0, 0, 255)), ("legs", (0, 128, 255, 255)),
                   ("handL", (255, 128, 0, 255)), ("handR", (255, 128, 0, 255)), ("base", (0, 255, 255, 255)), ("screen", (0, 255, 0, 255))):
        if key in S:
            R(S[key], c)
    for key in ("armL", "armR"):
        if key in S:
            tx, ty, bx, by, w = S[key]
            d.polygon([(tx - w / 2 - cx0, ty - cy0), (tx + w / 2 - cx0, ty - cy0), (bx + w / 2 - cx0, by - cy0), (bx - w / 2 - cx0, by - cy0)], outline=(0, 255, 0, 255))
    if "shoe" in S:
        d.line([(S["shoe"][1] - cx0, S["shoe"][0] - cy0), (S["shoe"][2] - cx0, S["shoe"][0] - cy0)], fill=(255, 255, 255, 255))
    im.alpha_composite(ov)
    im = im.resize((cw * 2, ch * 2), Image.NEAREST)
    im.save(os.path.join(outdir, "_debug_parts.png"))
    if info:
        lab, comps, roles = info["lab"], info["comps"], info["roles"]
        fc = Image.fromarray(f.clip(0, 255).astype(np.uint8)).convert("RGBA")
        dd = ImageDraw.Draw(fc)
        colr = {"eye": (0, 200, 255), "brow": (0, 255, 0), "mouth": (255, 0, 0), "static": (255, 0, 255), "drop": (90, 90, 90)}
        for c in comps:
            dd.rectangle([c["x0"], c["y0"], c["x1"], c["y1"]], outline=colr[roles[c["i"]]], width=3)
        fc.save(os.path.join(outdir, "_debug_face.png"))


if __name__ == "__main__":
    ids = [a for a in sys.argv[1:] if not a.startswith("--")] or list(SPECS)
    for cid in ids:
        prep(cid, debug="--debug" in sys.argv)
