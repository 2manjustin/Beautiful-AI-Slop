"""render_episode.py EP --preview    540x960: finished pictures where they exist, else test pictures, else single drafts held still, else a card -> build/EP/preview.mp4
   render_episode.py EP --final      1080x1920, only finished pictures, everything checked before and after -> build/EP/final/{EP}.mp4, {EP}_phone.mp4 (under 30 MB), {EP}.srt
Both add the camera moves, headline, counters and captions from config/EP.json. Every shot is kept: only what changed is made again. --no-audio skips the sound of a preview.
A final needs the user's yes to the opening and the cuts first: qa_check.py EP --approve "his words". drafts: a folder with ID.png or ID.jpg, given with --drafts FOLDER."""
import glob, multiprocessing, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib")
import manifest as M, rules as R; from manifest import J, dump, sha
BT = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
def ff(*a):
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, a)], capture_output=True, text=True)
    if p.returncode: raise SystemExit("STOP: ffmpeg: " + p.stderr[-800:])
def probe(p, *q): return subprocess.run(["ffprobe", "-v", "error", *q, "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
def pictures(c, final_only=False, drafts=None):
    """the picture file of every frame of this shot -> (files, kind). A final needs exactly its frames and a passed check"""
    N = c["frames"]; row = lambda d: [f"{d}/{f:04d}.png" for f in range(1, N + 1)]; full = lambda d: all(map(os.path.exists, row(d))); f = c["pictures"].get("final")
    if f and full(f):
        k = os.path.dirname(f) + "/check.json"
        if c.get("hold"): return (None, "ON HOLD: " + c["hold"]) if final_only else (row(f), "ON HOLD")      # "hold": "reason" in the settings file keeps a shot out of the final
        if not os.path.exists(k) or J(k).get("ok"): return row(f), "final"
    if final_only: return None, "MISSING"
    best = max((d for g in c["pictures"].get("tests", []) for d in glob.glob(g, recursive=True) if full(d)), key=lambda d: os.path.getmtime(f"{d}/0001.png"), default=None)
    if best: return row(best), "test"
    for e in ("png", "jpg"):
        if drafts and os.path.exists(f"{drafts}/{c['id']}.{e}"): return [f"{drafts}/{c['id']}.{e}"] * N, "draft, held"
    return None, "CARD"
def frame(j):
    """one picture with camera move, counters, headline and captions, as raw colours. Layers are drawn at full size and only shrunk for a preview, so both look the same"""
    src, t, t0, move, D, size = j; import text_layers as T, camera; from PIL import Image
    im = Image.open(src).convert("RGB") if src else Image.new("RGB", (R.W, R.H), (70, 62, 58)); S = (R.W, R.H)
    if src and im.size != S:
        if size == S: raise SystemExit(f"STOP: {src} is {im.size[0]}x{im.size[1]}, a final needs 1080x1920")
        w, h = im.size; k = min(w / 9, h / 16); x, y = (w - 9 * k) / 2, (h - 16 * k) / 2; im = im.resize(size, Image.BICUBIC, box=(x, y, x + 9 * k, y + 16 * k))
    elif im.size != size: im = im.resize(size, Image.BILINEAR)
    im = camera.apply(camera.tone(im, D.get("cool")), move, t - t0); L = [T.graphic(g) for g in D["graphics"] if g["t0"] <= t < g["t1"]] + [q[:3] for q in T.huds(D["hud"], t, D["headline"])]
    if D["headline"] and t < R.HEADLINE_TO: L.append(T.headline(D["headline"]))
    L += [T.pop(*T.caption(q), t - q["t0"]) for q in D["captions"] if q["t0"] <= t < q["t1"]]
    if L and size != S:
        q = Image.new("RGBA", S); [q.alpha_composite(l, (max(0, x), max(0, y))) for l, x, y in L]; q = q.resize(size, Image.BOX); im.paste(q, (0, 0), q)
    else: [im.paste(l, (x, y), l) for l, x, y in L]
    return im.tobytes()
def encode(ex, jobs, size, out, final):
    """pictures go straight from memory into the encoder; at most 24 wait in memory"""
    import tempfile
    with tempfile.TemporaryFile() as log:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", f"{size[0]}x{size[1]}", "-framerate", str(R.FPS), "-i", "pipe:0", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", *(["-preset", "medium", "-crf", "14"] if final else ["-preset", "veryfast", "-crf", "23"]), *BT, "-f", "matroska", out], stdin=subprocess.PIPE, stderr=log)
        try:
            for k in range(0, len(jobs), 24):
                for b in ex.map(frame, jobs[k:k + 24], chunksize=2): p.stdin.write(b)
            p.stdin.close()
        except BrokenPipeError: pass
        except BaseException: p.kill(); p.wait(); raise
        if p.wait(): log.seek(0); raise SystemExit("STOP: ffmpeg: " + log.read().decode("utf-8", "replace")[-800:])
def make(E, final, drafts=None):
    import camera; t0 = time.time(); O = f"{E.build}/{'final' if final else 'preview'}"; os.makedirs(O, exist_ok=True); moves = camera.plan(E); full = dict(captions=E.captions(), hud=E.hud(), graphics=E.graphics(), headline=R.clean(E.d.get("headline", ""))); me = sha(*[open(f"{H}/{p}", encoding="utf-8").read() for p in ("render_episode.py", "lib/rules.py", "lib/text_layers.py", "lib/camera.py")]); size = (R.W, R.H) if final else (540, 960); S = []
    if E.fps != R.FPS: raise SystemExit(f"STOP: {E.fps} pictures a second in the settings file, the rule is {R.FPS}")
    for c in E.shots:
        P, kind = pictures(c, final, drafts); S.append((c, P, kind)); m = moves[c["id"]]
        print(f"  {c['id']:4} {c['start']:6.2f} s {c['frames']:4} frames  {kind:12} push {m['push']:.0%}" + (f" snap {m['snap']}" if m["snap"] else "") + (f" shake {m['shake']}" if m["shake"] else ""))
    bad = [f"{c['id']} ({k})" for c, P, k in S if final and not P]
    if bad: raise SystemExit("STOP, not finished yet: " + ", ".join(bad))
    made = 0
    with ProcessPoolExecutor(os.cpu_count() or 2, mp_context=multiprocessing.get_context("spawn")) as ex:      # spawn: a forked helper would keep the encoder's input open and it would never finish
        for c, P, kind in S:
            a, N = c["start"], c["frames"]; z = a + c["length"]; near = lambda L: [q for q in L if q["t1"] > a and q["t0"] < z]; D = dict(full, captions=near(full["captions"]), hud=near(full["hud"]), graphics=near(full["graphics"])); D["headline"] = D["headline"] if a < R.HEADLINE_TO else ""; D["cool"] = camera.cool(P[0]) if P and c.get("room") == "school" and c.get("tone") is not False else None; v = f"{O}/{c['id']}.mkv"; key = sha(me, kind, N, a, P and [(p, os.path.getmtime(p)) for p in P], D, moves[c["id"]])
            if os.path.exists(v) and os.path.exists(v + ".json") and J(v + ".json") == key: continue
            made += 1; encode(ex, [(P[f] if P else None, a + f / E.fps, a, moves[c["id"]], D, size) for f in range(N)], size, v + ".part", final); os.replace(v + ".part", v); dump(v + ".json", key)
    open(O + "/join.txt", "w").write("".join(f"file '{c['id']}.mkv'\n" for c in E.shots)); out = f"{O}/{E.name}.mp4" if final else f"{E.build}/preview.mp4"
    A = [] if "--no-audio" in sys.argv else ["-i", f"{E.build}/audio/mix.wav", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"]
    ff("-f", "concat", "-safe", 0, "-i", O + "/join.txt", *A, "-c:v", "copy", "-t", f"{E.length:.4f}", "-movflags", "+faststart", out + ".part.mp4"); os.replace(out + ".part.mp4", out)
    ms = lambda t: (lambda k: f"{k // 3600000:02d}:{k // 60000 % 60:02d}:{k // 1000 % 60:02d},{k % 1000:03d}")(round(t * 1000)); open(f"{O}/{E.name}.srt", "w", encoding="utf-8").write("".join(f"{i}\n{ms(q['t0'])} --> {ms(q['t1'])}\n{q['text']}\n\n" for i, q in enumerate(full["captions"], 1)))
    if final: ff("-i", out, "-c:v", "libx264", "-preset", "medium", "-b:v", "2600k", "-maxrate", "3500k", "-bufsize", "7000k", "-pix_fmt", "yuv420p", *BT, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{O}/{E.name}_phone.mp4")
    n = probe(out, "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,nb_read_frames"); print(f"{'final' if final else 'preview'}: {n} | {made} of {len(S)} shots made new | {time.time() - t0:.0f} s -> {out}")
    if not n.endswith(f",{E.frames}"): raise SystemExit(f"STOP: {E.frames} frames expected")
if __name__ == "__main__":
    A = sys.argv[1:]; drafts = A.pop(A.index("--drafts") + 1) if "--drafts" in A else None; a = [x for x in A if not x.startswith("--")]; final = "--final" in A
    if len(a) != 1 or final == ("--preview" in A) or final and ("--no-audio" in A or drafts): sys.exit(__doc__)
    if "--no-audio" not in A and subprocess.run([sys.executable, "-X", "utf8", H + "/build_audio.py", a[0]]).returncode: sys.exit(1)
    E = M.Episode(a[0]); check = lambda *o: subprocess.run([sys.executable, "-X", "utf8", H + "/qa_check.py", a[0], *o]).returncode
    if final and check("--before-final"): sys.exit("STOP: the check found something, nothing rendered")
    make(E, final, drafts); sys.exit(check("--file", f"{E.build}/final/{a[0]}.mp4") if final else check("--file", f"{E.build}/preview.mp4", "--preview") and 0)
