"""look.py [SHOT ...] [--draw N] [--size PCT] [--fresh] [--jobs N]     run it in the episode's scene folder (or set FILM_SCENES)
Checks every shot for staging mistakes (check.py), draws N pictures of each (default 3, 0 = only check) and lays them out in look/sheet.jpg with the mistakes written underneath.
A picture whose scene is unchanged is not drawn again. The words it writes are also in look/report.json. Accept a mistake you want: FINE = {"h3": ["Leo cropped"]} in shots.py; props the viewer must see: SHOW = {"d1": ["duck"]}."""
import argparse, json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.environ.get("FILM_SCENES") or os.getcwd())


def moments(n, k): return sorted({max(1, min(n, round(n * (i + .5) / k))) for i in range(k)}) if k else []


def worker():
    """one Blender that stays open: takes shot names from standard input, answers one line per shot"""
    sys.path[:0] = [ROOT, HERE]; os.chdir(ROOT); ar = json.loads(sys.argv[2]); sys.argv = ["shots.py"]; say = os.fdopen(os.dup(1), "w"); os.dup2(os.open(os.devnull, os.O_WRONLY), 1)      # Blender's own chatter goes nowhere
    import traceback, bpy, check, plan, shots as SH, fastkit; fastkit.on(); FPS = getattr(plan, "FPS", 24)
    from PIL import Image
    import numpy as np
    memo = {}; print(json.dumps(dict(ready=1)), file=say, flush=True)
    for n in iter(lambda: sys.stdin.readline().strip(), ""):
        T = time.time(); r = dict(shot=n)
        try:
            s = SH.Shot(SH.KIND.get(n, "room")); before = {o.name for o in bpy.data.objects}; N, s.off, s.b = plan.info(n)[:3]; s.len = N / FPS; SH.ALL[n](s); r["built"] = round(time.time() - T, 1); s.at(0); T = time.time(); F = moments(N, ar["draw"])
            if ar["draw"]:
                import bpy as B; B.context.scene.render.threads_mode = "FIXED"; B.context.scene.render.threads = ar["threads"]
            for o in bpy.data.objects:      # the rays follow what would be drawn
                if o.type in check.MESH and o.hide_viewport != o.hide_render: o.hide_viewport = o.hide_render
            w = check.Watch(s, before, getattr(SH, "SHOW", {}).get(n, ())); box = {}; look = sorted(set(range(1, N + 1, max(1, N // 9))) | set(F))
            for f in look: s.at((f - 1) / FPS); _sync(bpy, check); box[f] = w.look((f - 1) / FPS)
            A = w.faults(); r["checked"] = round(time.time() - T, 1); T = time.time(); r["pics"] = []; dark = []; drawn = 0
            for f in F:
                s.at((f - 1) / FPS); p = f"{ROOT}/look/{n}_{f:04d}.png"; q = p[:-4] + ".json"; h = check.fingerprint(s.sc, memo) + f"_{ar['size']}"
                if ar["fresh"] or not (os.path.exists(p) and os.path.exists(q) and json.load(open(q))["scene"] == h):
                    s.render("look_" + n, [f], ar["size"]); os.replace(f"{SH.HERE if hasattr(SH, 'HERE') else ROOT}/frames/look_{n}/k{f:04d}.png", p); json.dump(dict(scene=h), open(q, "w")); drawn += 1
                r["pics"].append(p); a = np.asarray(Image.open(p).convert("L"), np.float32); H, W = a.shape
                for who, b in box[f].items():
                    x0, y0, x1, y1 = [int(max(0, min(1, v)) * z) for v, z in zip(b, (W, H, W, H))]; c = a[y0:y1, x0:x1]
                    if c.size > 60: dark.append((float(np.percentile(c, 70)), w.person(who)))
            for who in sorted({x[1] for x in dark}):
                v = [x[0] for x in dark if x[1] == who]
                if sum(v) / len(v) < 95: A.append((f"{who} dark", f"{who}'s face is too dark ({round(sum(v) / len(v))} of 255; 120 or more is normal)"))
            mid = [float(np.median(np.asarray(Image.open(p).convert("L")))) for p in r["pics"]]
            if mid and sum(mid) / len(mid) < 50: A.append(("dark", f"the picture is dark (middle brightness {round(sum(mid) / len(mid))} of 255; the restaurant normally has 60 to 90)"))
            fine = getattr(SH, "FINE", {}).get(n, ()); r.update(faults=[x[1] for x in A if x[0] not in fine], keys=[x[0] for x in A if x[0] not in fine], fine=[x[0] for x in A if x[0] in fine], drawn=drawn, drawing=round(time.time() - T, 1), frames=N)
        except Exception: r.update(faults=["does not run: " + traceback.format_exc().strip().splitlines()[-1]], keys=["broken"], error=traceback.format_exc()[-1500:], pics=[], drawn=0)
        print(json.dumps(r), file=say, flush=True)


def _sync(bpy, check):
    d = False
    for o in bpy.data.objects:
        if o.type in check.MESH and o.hide_viewport != o.hide_render: o.hide_viewport = o.hide_render; d = True
    if d: bpy.context.view_layer.update()


def sheet(R, path):
    import textwrap
    from PIL import Image, ImageDraw, ImageFont
    k = max([len(r["pics"]) for r in R] + [1]); W, H, G = 198, 352, 8; cols = max(1, 1800 // (k * W + G)); font = next((f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/arial.ttf") if os.path.exists(f)), None); F = ImageFont.truetype(font, 15) if font else ImageFont.load_default()
    T = [[f"{r['shot']}: " + ("nothing found" if not r["faults"] else "")] + [l for x in r["faults"] for l in textwrap.wrap("- " + x, k * W // 8)] for r in R]; rows = [range(i, min(i + cols, len(R))) for i in range(0, len(R), cols)]; hs = [H + 8 + 18 * max(len(T[i]) for i in q) + G for q in rows]
    im = Image.new("RGB", (cols * (k * W + G), sum(hs)), "#15171c"); d = ImageDraw.Draw(im); y = 0
    for q, h in zip(rows, hs):
        for c, i in enumerate(q):
            x = c * (k * W + G)
            for j, p in enumerate(R[i]["pics"]): im.paste(Image.open(p).convert("RGB").resize((W, H)), (x + j * W, y))
            for j, l in enumerate(T[i]): d.text((x + 4, y + H + 4 + 18 * j), l, font=F, fill="#7fe08a" if not R[i]["faults"] else "#ffb454" if j else "#ffffff")
        y += h
    im.save(path, quality=88)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("shots", nargs="*"); a.add_argument("--draw", type=int, default=3); a.add_argument("--size", type=int, default=60); a.add_argument("--fresh", action="store_true"); a.add_argument("--jobs", type=int, default=0); a = a.parse_args(); T = time.time()
    os.makedirs(ROOT + "/look", exist_ok=True); cpu = os.cpu_count() or 4; import ast
    names = a.shots or [l.split(":")[0] for l in subprocess.run([sys.executable, "plan.py"], cwd=ROOT, capture_output=True, text=True).stdout.split()]
    jobs = min(a.jobs or max(1, min(4, cpu)), len(names)); ar = json.dumps(dict(draw=a.draw, size=a.size, fresh=a.fresh, threads=max(1, round(cpu / jobs)))); todo = list(names); R = {}
    import threading
    def run():
        p = None
        while todo:
            try: n = todo.pop(0)
            except IndexError: break
            if p is None or p.poll() is not None:
                err = open(f"{ROOT}/look/errors_{threading.get_ident()}.txt", "w+"); p = subprocess.Popen([sys.executable, "-W", "ignore", os.path.abspath(__file__), "--worker", ar], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True, cwd=ROOT); p.stdout.readline()
            try: p.stdin.write(n + "\n"); p.stdin.flush(); l = p.stdout.readline()
            except BrokenPipeError: l = ""
            if not l: err.seek(0); p.wait(); R[n] = dict(shot=n, faults=["Blender stopped: " + (err.read().strip().splitlines() or ["no message"])[-1][:200]], keys=["broken"], pics=[], drawn=0); p = None
            else: R[n] = json.loads(l)
            r = R[n]; print(f"{n:4s} built {r.get('built', 0):4} s, checked {r.get('checked', 0):4} s, drew {r['drawn']} of {len(r['pics'])} in {r.get('drawing', 0)} s  " + ("ok" if not r["faults"] else "\n       - " + "\n       - ".join(r["faults"])), flush=True)
        if p: p.stdin.close(); p.wait()
        if p: err.close(); os.path.getsize(err.name) or os.remove(err.name)
    Q = [threading.Thread(target=run) for _ in range(jobs)]; [q.start() for q in Q]; [q.join() for q in Q]
    L = [R[n] for n in names]; old = {}
    if os.path.exists(ROOT + "/look/report.json"): old = json.load(open(ROOT + "/look/report.json"))
    old.update({r["shot"]: r for r in L}); json.dump(old, open(ROOT + "/look/report.json", "w"), indent=1)
    if a.draw: sheet(L, ROOT + "/look/sheet.jpg")
    print(f"{len(L)} shots, {sum(bool(r['faults']) for r in L)} with something to look at, {sum(r['drawn'] for r in L)} pictures drawn, {time.time() - T:.0f} s" + ("; look/sheet.jpg" if a.draw else "")); return any("broken" in r["keys"] for r in L)


if __name__ == "__main__": worker() if sys.argv[1:2] == ["--worker"] else sys.exit(main())
