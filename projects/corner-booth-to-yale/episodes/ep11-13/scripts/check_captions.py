"""check_captions.py EP [--on PICTURE.png] [--sheet OUT.jpg]   the caption rules, checked before anything is rendered (needs the voices of EP, no graphics card)
FAULT when a caption is on screen under 0.7 s; shows a later sentence more than 0.6 s before it is spoken; shows a hidden word (open_loop.hidden) before open_loop.hidden_until, also in HUD boxes; holds
anything but English letters; or sits under the app's buttons. --sheet draws every caption and box (on a grey card, or on your picture) so you can look at them. Ends with 1 when there is a fault."""
import os, re, sys
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H + "/lib", H]
import manifest as M; from manifest import ROOT, J, plain
import finish_kit as K; from render_episode import caption_layer
from PIL import Image
MIN, EARLY = .7, .6

def main(ep, on=None, sheet=None):
    E = M.Episode(ep); W, Ht = E.d["size"]; bad = []; tiles = []
    fault = lambda what, info: bad.append(f"{what}: {info}")
    if E.missing: fault("no voice yet, its captions cannot be checked", " ".join(E.missing))
    Z = {k: v for k, v in J(ROOT + "/templates/safe_zones.json").items() if k != "_"}
    hit = lambda b, z: min(b[2], z[2]) - max(b[0], z[0]) > .002 and min(b[3], z[3]) - max(b[1], z[1]) > .002
    loop = E.d.get("open_loop") or {}; hidden = [plain(h) for h in loop.get("hidden", [])]; until = E.t(loop["hidden_until"]) if loop.get("hidden_until") is not None else E.length
    back = (Image.open(on).convert("RGB").resize((W, Ht)) if on else Image.new("RGB", (W, Ht), (70, 62, 58)))
    pos = {}      # how many words of each line are already used by earlier captions
    for q in E.captions():
        S = M.tokens(E.lines[q["line"]]["text"]); T = E.lines[q["line"]]["words"]; a = pos.get(q["line"], 0); n = len(M.tokens(q["text"])); pos[q["line"]] = a + n; long = q["t1"] - q["t0"]
        print(f"  {q['t0']:6.2f}-{q['t1']:6.2f}  {long:4.2f} s  {q['who']:8} {q['text']}")
        if long < MIN - 5e-3: fault("too short", f"{long:.2f} s: {q['text']}")
        for k in range(a + 1, a + n):
            if S[k - 1].rstrip("'’”\"")[-1:] in (".", "?", "!") and T[k][1] - q["t0"] > EARLY + .05: fault("sentence shown before it is spoken", f"'{S[k]}' is said {T[k][1] - q['t0']:.2f} s after it appears: {q['text']}")
        if re.search(r"[^\x00-\u024f\u2010-\u2027]", q["text"]): fault("caption is not English", q["text"])
        if q["t0"] < until - .05 and any(h and h in plain(q["text"]) for h in hidden): fault("punchline shown early", f"{q['text']} at {q['t0']:.2f} s, allowed from {until:.2f} s")
        L, x, y = caption_layer(q, W, Ht); b = L.getchannel("A").point(lambda v: 255 if v > 200 else 0).getbbox(); b = ((x + b[0]) / W, (y + b[1]) / Ht, (x + b[2]) / W, (y + b[3]) / Ht)
        for k, v in Z.items():
            if hit(b, v): fault(f"under the app's {k}", q["text"])
        im = back.copy(); im.paste(L, (x, y), L); mid = (q["t0"] + q["t1"]) / 2; tiles.append(K.overlay(im, mid, (), E.hud()))
    for p in E.hud():
        words = " ".join([p.get("title", ""), *([p["lines"]] if isinstance(p.get("lines"), str) else p.get("lines", []))]); print(f"  {p['t0']:6.2f}-{p['t1']:6.2f}  box      {words}")
        if p["t0"] < until - .05 and any(h and h in plain(words) for h in hidden): fault("punchline shown early in a box", f"{words} at {p['t0']:.2f} s, allowed from {until:.2f} s")
        L, g = K.panel_at(p, p["t0"] + .3, W, Ht); x, y = K._spot(p, L, g, W, Ht); b = ((x + g) / W, (y + g) / Ht, (x + L.width - g) / W, (y + L.height - g) / Ht)
        for k, v in Z.items():
            if hit(b, v): fault(f"box under the app's {k}", words)
        tiles.append(K.overlay(back.copy(), min(p["t0"] + .3, p["t1"] - .21), (), [p]))
    if sheet and tiles:
        w, h, n = 270, 480, 6; s = Image.new("RGB", (n * w, -(-len(tiles) // n) * h), (20, 20, 20)); [s.paste(t.resize((w, h), Image.LANCZOS), (i % n * w, i // n * h)) for i, t in enumerate(tiles)]; s.save(sheet, quality=88); print("sheet ->", sheet)
    [print("  FAULT ", b) for b in bad]; print(f"CAPTIONS {ep}: {'FAULTS: ' + str(len(bad)) if bad else 'OK'}"); return 1 if bad else 0

if __name__ == "__main__":
    a = sys.argv[1:]; opt = lambda k: a[a.index(k) + 1] if k in a else None
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    sys.exit(main(a[0], opt("--on"), opt("--sheet")))
