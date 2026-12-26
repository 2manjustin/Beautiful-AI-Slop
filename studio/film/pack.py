"""pack.py: exported shots -> one bundle file for the film PC, and bundles -> place files for Roblox Studio. Nothing goes online.

  pack.py add WORK SHOT..          packs WORK/shots/ID/{scene.json, blob.bin, key.png} into a new WORK/bundles/N.zip. What an earlier bundle has is not packed again
  pack.py addnew WORK              the same for every exported shot that is new or changed
  pack.py split WORK/bundles/N.zip cuts it into pieces of 24 MB for copying; pack.py unpack joins them
  pack.py unpack WORK              on the PC: unfolds the newest version of every shot
  pack.py place WORK OLD.rbxlx ID KEY.png SCENE.json     takes over a shot that was packed by the older tools (one place per shot)
A mesh or picture that several shots share is stored, copied and loaded once. run_film.py builds the place files itself."""
import base64, glob, hashlib, json, os, re, sys, zipfile
import numpy as np
import state
CUT = 180000      # letters in one text value of a place file


def b64(raw):
    import zstandard
    return base64.b64encode(zstandard.ZstdCompressor(level=9, threads=3).compress(raw))


def items(d):
    """one exported shot -> (small scene.json, {name: raw bytes}). Same bytes as the older pack_place.py"""
    J = state.load(d + "/scene.json"); B = state.raw(d + "/blob.bin"); out = {}
    A = lambda r, t: np.frombuffer(B, t, r[1] // np.dtype(t).itemsize, r[0])
    lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); C = {}
    for p in J["parts"]:      # the middle colour of each part, for the colour matching
        if "img" not in p: continue
        k = p["img"]
        if k not in C:
            i = J["images"][k]["data"]; a = np.frombuffer(B[i[0]:i[0] + i[1]], np.uint8).reshape(-1, 4)[:, :3] / 255.; m = a.sum(1) > .15; C[k] = np.median(lin(a[m]), 0).tolist() if m.any() else None
        p["alb"] = C[k]
    slim = json.dumps(J); F = [bytearray() for _ in range(J["frames"])]
    for k, p in enumerate(J["parts"]):
        out[f"m{k}"] = b"".join(A(p.pop(q), t).tobytes() for q, t in (("v", "<f4"), ("n", "<f4"), ("uv", "<f4"), ("t", "<u2")))
        if "df" in p:
            S = [q and (A(q[0], "<f4"), A(q[1], "<f4")) for q in p["df"]]; sc = float(max([np.abs(q[0]).max() for q in S if q], default=0)) / 32000 or 1.; p["dscale"] = sc; p["dframes"] = [int(bool(q)) for q in p.pop("df")]
            for f, q in enumerate(S):
                if q: F[f] += np.array([k], "<u4").tobytes() + np.round(q[0] / sc).astype("<i2").tobytes() + np.round(q[1] * 127).astype("i1").tobytes(); F[f] += b"\0" * (-len(F[f]) % 4)
        if "cf" in p: out[f"c{k}"] = A(p.pop("cf"), "<f4").tobytes(); p["mov"] = 1
    for k, i in enumerate(J["images"]): r = i.pop("data"); out[f"i{k}"] = B[r[0]:r[0] + r[1]]
    out["cam"] = A(J.pop("cam"), "<f4").tobytes()
    for f, b in enumerate(F):
        if b: out[f"f{f}"] = bytes(b)
    J["deform"] = [len(b) for b in F]; out["scene"] = json.dumps(J).encode(); return slim, out


class Store:
    """all bundles of a film folder"""
    def __init__(self, W):
        self.W = W; self.zips = [zipfile.ZipFile(f) for f in sorted(glob.glob(W + "/bundles/*.zip"))]; self.at = {}; self.shots = {}
        for z in self.zips:
            for i in z.infolist():
                q = i.filename.split("/")
                if q[0] == "blobs": self.at[q[1]] = (z, i.filename, i.file_size)
                else: self.shots.setdefault(q[1], {})[q[2]] = (z, i.filename)
    def get(self, h): z, n, _ = self.at[h]; return z.read(n)
    def size(self, hs): return sum(self.at[h][2] for h in set(hs))
    def close(self): [z.close() for z in self.zips]


def bundle(W, shots):
    """shots = {id: (scene.json text, {name: base64 text}, key picture bytes)}"""
    S = Store(W); os.makedirs(W + "/bundles", exist_ok=True); n = 1 + max([int(re.match(r"\d+", os.path.basename(f))[0]) for f in glob.glob(W + "/bundles/*.zip")], default=0); f = f"{W}/bundles/{n:03d}.zip"; have = set(S.at); S.close(); new = 0; al = 0
    with zipfile.ZipFile(f + ".part", "w") as z:
        for s, (scene, parts, key) in shots.items():
            refs = {}
            for name, t in parts.items():
                h = "b" + hashlib.sha256(t).hexdigest()[:20]; refs[name] = h; al += len(t)
                if h not in have: have.add(h); z.writestr("blobs/" + h, t); new += len(t)
            for name, t in (("scene.json", scene), ("refs.json", json.dumps(refs)), ("key.png", key)): z.writestr(f"shots/{s}/{name}", t)
    os.replace(f + ".part", f); print(f"BUNDLE {f}: {len(shots)} shots, {new / 1e6:.1f} MB instead of {al / 1e6:.1f} MB", flush=True); return f


def add(W, ids):
    out = {}
    for s in ids:
        d = f"{W}/shots/{s}"; J = state.load(d + "/scene.json"); k = d + "/key.png"
        if not os.path.exists(k): sys.exit(f"STOP: {s} has no light reference picture {k}")
        if J.get("key") and J["key"] != hashlib.sha256(state.raw(k)).hexdigest()[:16]: sys.exit(f"STOP: the light reference picture of {s} does not belong to this export. Export the shot again")
        slim, p = items(d); out[s] = (slim, {n: b64(b) for n, b in p.items()}, state.raw(k))
    return bundle(W, out)


def addnew(W):
    """every exported shot that is not in a bundle as it is now"""
    f = W + "/bundles/packed.json"; old = state.read(f); now = {}
    for p in sorted(glob.glob(W + "/shots/*/blob.bin")): d = os.path.dirname(p) + "/"; now[os.path.basename(d[:-1])] = state.sha(d + "scene.json", p, d + "key.png")
    new = [s for s, h in now.items() if old.get(s) != h]
    if new: add(W, new); state.save(f, {**old, **now})
    else: print("nothing new to pack")


def unpack(W):
    for p in sorted(glob.glob(W + "/bundles/*.zip.p00")):
        o = p[:-4]
        if not os.path.exists(o):
            with open(o + ".part", "wb") as f:
                for q in sorted(glob.glob(o + ".p*")):
                    if re.search(r"\.p\d\d$", q): f.write(state.raw(q))
            bad = zipfile.ZipFile(o + ".part").testzip()
            if bad: sys.exit(f"STOP: {o} arrived damaged ({bad}). Copy its pieces again")
            os.replace(o + ".part", o)
    S = Store(W); fresh = []
    for s, fs in S.shots.items():
        refs = json.loads(fs["refs.json"][0].read(fs["refs.json"][1])); lost = [h for h in set(refs.values()) if h not in S.at]
        if lost: sys.exit(f"STOP: shot {s} needs {len(lost)} blocks of an earlier bundle that is not in {W}/bundles")
        for n, (z, name) in fs.items():
            b = z.read(name); o = f"{W}/shots/{s}/{n}"
            if os.path.exists(o) and state.raw(o) == b: continue
            os.makedirs(os.path.dirname(o), exist_ok=True); open(o + ".part", "wb").write(b); os.replace(o + ".part", o); fresh.append(s)
    S.close(); print("UNPACKED", len(S.shots), "shots, new or changed:", " ".join(dict.fromkeys(fresh)) or "none", flush=True)


def reel(W, ids, place):
    """a place file with several shots, every block once"""
    S = Store(W); need = {}; text = lambda n, v, r: f'<Item class="StringValue" referent="{r}"><Properties><string name="Name">{n}</string><string name="Value">{v}</string></Properties></Item>'; esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")
    os.makedirs(os.path.dirname(place), exist_ok=True); head = lambda c, r, n: f'<Item class="{c}" referent="{r}"><Properties><string name="Name">{n}</string></Properties>'
    with open(place + ".part", "w", encoding="utf-8") as f:
        f.write('<roblox version="4">\n<Item class="Workspace" referent="W"><Properties><string name="Name">Workspace</string><bool name="StreamingEnabled">false</bool></Properties></Item>\n<Item class="Lighting" referent="L"><Properties><string name="Name">Lighting</string><token name="Technology">4</token><token name="LightingStyle">0</token><bool name="PrioritizeLightingQuality">true</bool></Properties></Item>\n' + head("ServerStorage", "SS", "ServerStorage") + head("Folder", "SHOTS", "Shots"))
        for s in ids:
            r = state.load(f"{W}/shots/{s}/refs.json"); t = json.dumps(r, separators=(",", ":")); need.update(dict.fromkeys(r.values()))
            if len(t) >= 200000: sys.exit(f"STOP: shot {s} has too many blocks for one text value")
            f.write(text(s, esc(t), "S_" + s))
        f.write("</Item>" + head("Folder", "BLOBS", "Blobs"))
        for h in need:
            t = S.get(h).decode(); f.write(head("Folder", h, h) + "".join(text(f"{i // CUT:04d}", t[i:i + CUT], f"{h}_{i}") for i in range(0, len(t), CUT)) + "</Item>")
        f.write("</Item></Item>\n</roblox>")
    S.close(); os.replace(place + ".part", place); print("PLACE", os.path.basename(place), " ".join(ids), f"{os.path.getsize(place) / 1e6:.0f} MB", flush=True); return place


def old_place(W, place, s, key, scene):
    """a shot packed by pack_place.py of Episodes 8 to 11"""
    x = open(place, encoding="utf-8").read(); parts = {}
    for m in re.finditer(r'<Item class="Folder" referent="([a-z]+\d*)"><Properties><string name="Name">\1</string></Properties>(.*?)</Item></Item>', x, re.S):
        parts[m[1]] = "".join(re.findall(r'<string name="Value">([^<]*)</string>', m[2])).encode()
    if "scene" not in parts: sys.exit(f"STOP: {place} is not a packed shot")
    return bundle(W, {s: (open(scene, encoding="utf-8").read(), parts, state.raw(key))})


def main(a):
    if len(a) < 2: sys.exit(__doc__)
    if a[0] == "add" and len(a) > 2: add(a[1], a[2:])
    elif a[0] == "addnew": addnew(a[1])
    elif a[0] == "unpack": unpack(a[1])
    elif a[0] == "place" and len(a) == 6: old_place(a[1], a[2], a[3], a[4], a[5])
    elif a[0] == "split":
        b = state.raw(a[1])
        for k, i in enumerate(range(0, len(b), 24000000)): open(f"{a[1]}.p{k:02d}", "wb").write(b[i:i + 24000000])
        print("PIECES", k + 1)
    else: sys.exit(__doc__)


if __name__ == "__main__": main(sys.argv[1:])
