"""EP = series/episode, for example my-series/ep05
   render_episode.py EP --preview    540x960 in seconds: finished frames where they exist, else the newest test, else a card -> build/SERIES/EP/preview.mp4
   render_episode.py EP --final      1080x1920, only finished frames, everything checked before and after -> build/SERIES/EP/final/{EP}.mp4, {EP}_phone.mp4 (under 30 MB), {EP}.srt
Both take sound, HUD and captions from projects/SERIES/episodes/EP/config.json. Every shot is kept: only what changed is made again. --no-audio skips the sound (picture timing only)."""
import glob, multiprocessing, os, shutil, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib")
import machine, manifest as M; from manifest import ROOT, J, dump, sha
machine.activate()
BT = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]
def ff(*a):
    p = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-y", *map(str, a)], capture_output=True, text=True)
    if p.returncode: raise SystemExit("STOP: ffmpeg: " + p.stderr[-800:])
def probe(p, *q): return subprocess.run(["ffprobe", "-v", "error", *q, "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip()
def pictures(c, final_only):
    """folder with 0001.png.. for this shot -> (folder, kind). A final needs exactly its frames and a passed check"""
    N = c["frames"]; full = lambda d, n=N: all(os.path.exists(f"{d}/{f:04d}.png") for f in range(1, n + 1)); f = c["pictures"].get("final"); extra = lambda d: os.path.exists(f"{d}/{N + 1:04d}.png")
    if f and full(f):
        k = os.path.dirname(f) + "/check.json"
        if c.get("hold"): return (None, "ON HOLD: " + c["hold"]) if final_only else (f, "ON HOLD")      # "hold": "reason" in the settings file keeps a shot out of the final
        if not os.path.exists(k) or J(k).get("ok"): return f, "final" + (" (longer, cut)" if extra(f) else "")
    if final_only: return None, "MISSING"
    best = None
    for g in c["pictures"].get("tests", []):
        for d in glob.glob(g, recursive=True):
            if full(d) and (best is None or os.path.getmtime(f"{d}/0001.png") > best[0]): best = (os.path.getmtime(f"{d}/0001.png"), d.replace("\\", "/"))
    snap = f"{c['_build']}/snap/{c['id']}"      # own copy: a builder may replace his test while we read it
    if best:
        tag = f"{best[1]}|{best[0]}|{N}"
        if not os.path.exists(snap + "/from.json") or J(snap + "/from.json") != tag:
            try: shutil.rmtree(snap + ".new", ignore_errors=True); os.makedirs(snap + ".new"); [shutil.copy2(f"{best[1]}/{f:04d}.png", snap + ".new") for f in range(1, N + 1)]; dump(snap + ".new/from.json", tag); shutil.rmtree(snap, ignore_errors=True); os.replace(snap + ".new", snap)
            except OSError: pass
    return (snap, "test") if full(snap) else (None, "CARD")
def local(items, c, L): return [dict(q, t0=q["t0"] - c["start"], t1=q["t1"] - c["start"]) for q in items if q["t1"] > c["start"] + .02 and q["t0"] < c["start"] + L - .02]
@lru_cache(64)
def words_layer(text, W, Ht, size, color, w, y, x, plate):
    """caption picture and its place (left, top); one size for preview and final. Drawn once, then used for every frame that shows it"""
    import finish_kit as K; keep = K.SAFE["sub_width"], K.SAFE["sub_base"]; K.SAFE["sub_width"] = w; h = round(Ht * size)
    try: L, y0 = K.sub_layer.__wrapped__(text, W, h, color, None)
    finally: K.SAFE["sub_width"] = keep[0]
    if plate:      # "plate": .6 = dark plate behind the words, for captions that stand on other writing
        from PIL import Image, ImageDraw; b = L.getchannel("A").point(lambda v: 255 * (v > 200)).getbbox(); m = round(h * .0115); P = Image.new("RGBA", L.size, (0, 0, 0, 0)); ImageDraw.Draw(P).rounded_rectangle((max(0, b[0] - m), max(0, b[1] - m), min(L.width - 1, b[2] + m), min(L.height - 1, b[3] + m)), m, fill=(22, 14, 10, round(255 * plate))); L = Image.alpha_composite(P, L)
    return L, round((x - .5) * W), round(Ht * y) + y0 - round(h * keep[1])
def caption_layer(q, W, Ht): return words_layer(q["text"], W, Ht, q["size"], q["color"], q["w"], q["y"], q.get("x", .5), q.get("plate"))
@lru_cache(16)
def picture_layer(file, w): from PIL import Image; im = Image.open(file).convert("RGBA"); return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
def graphic_layer(g, W, Ht): im = picture_layer(g["file"], round(W * g["w"])); return im, round(g["xy"][0] * W - im.width / 2), round(g["xy"][1] * Ht - im.height / 2)
def frame(j):
    """one finished picture with HUD and captions, as raw colours for the encoder"""
    src, t, subs, hud = j; import finish_kit as K; from PIL import Image; im = Image.open(src).convert("RGB")
    if im.size != (1080, 1920): raise SystemExit(f"STOP: {src} is {im.size[0]}x{im.size[1]}, a final needs 1080x1920")
    im = K.overlay(im, t, (), hud)
    for q in subs:
        if q["t0"] <= t < q["t1"]: L, x, y = (graphic_layer if "file" in q else caption_layer)(q, *im.size); im.paste(L, (x, y), L)
    return im.tobytes()
def encode(ex, jobs, fps, out):
    """pictures go straight from memory into the encoder: no temporary PNG files. At most 24 pictures wait in memory (150 MB)"""
    import tempfile
    with tempfile.TemporaryFile() as log:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-video_size", "1080x1920", "-framerate", str(fps), "-i", "pipe:0", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "3", "-preset", "medium", "-crf", "14", *BT, out], stdin=subprocess.PIPE, stderr=log)
        try:
            for k in range(0, len(jobs), 24):
                for b in ex.map(frame, jobs[k:k + 24], chunksize=2): p.stdin.write(b)
            p.stdin.close()
        except BrokenPipeError: pass
        except BaseException: p.kill(); p.wait(); raise
        if p.wait(): log.seek(0); raise SystemExit("STOP: ffmpeg: " + log.read().decode("utf-8", "replace")[-800:])
def make(E, final):
    t0 = time.time(); O = f"{E.build}/{'final' if final else 'preview'}"; os.makedirs(O, exist_ok=True); subs, hud, gr = E.captions(), E.hud(), E.graphics(); S = []; bad = []; lost = sorted({g["file"] for g in gr if not os.path.exists(g["file"])}); me = sha(open(__file__, encoding="utf-8").read(), open(H + "/lib/finish_kit.py", encoding="utf-8").read())
    if lost and final: raise SystemExit("STOP: these graphics are missing: " + ", ".join(lost))
    if lost: print("  NOTE: left out of the preview, file missing: " + ", ".join(lost)); gr = [g for g in gr if g["file"] not in lost]
    for c in E.shots:
        d, kind = pictures(c, final); N = c["frames"]; s, h = local(gr, c, c["length"]) + local(subs, c, c["length"]), local(hud, c, c["length"]); S.append((c, d, kind, s, h))
        if final and not d: bad.append(c["id"])
        print(f"  {c['id']:4} {c['start']:6.2f} s {N:4} frames  {kind:20} " + " / ".join(q.get("text", "[picture]") for q in s) + ("  | " + " > ".join(p["title"] for p in h) if h else ""))
    if bad: raise SystemExit("STOP, not finished yet: " + " ".join(bad) + "\n" + "\n".join(f"  {c['id']}: {kind}, looked in {c['pictures'].get('final') or '(no folder in the settings file)'}" for c, d, kind, _, _ in S if not d))
    made = 0; pool = None
    for c, d, kind, s, h in S:
        N = c["frames"]; v = f"{O}/{c['id']}.mkv"; key = sha(me, d, kind, N, d and [os.path.getmtime(f"{d}/{f:04d}.png") for f in range(1, N + 1)], s, h)
        if os.path.exists(v) and os.path.exists(v + ".json") and J(v + ".json") == key: continue
        made += 1; w = f"{O}/{c['id']}"; shutil.rmtree(w, ignore_errors=True); os.makedirs(w)
        if final:
            pool = pool or ProcessPoolExecutor(3, multiprocessing.get_context("spawn")); encode(pool, [(f"{d}/{f:04d}.png", (f - 1) / E.fps, s, h) for f in range(1, N + 1)], E.fps, v + ".part.mkv")
        else:
            import finish_kit as K; from PIL import Image, ImageDraw; W, Ht = 540, 960; I = []; F = []; last = "[v0]"
            if d: I += ["-framerate", E.fps, "-start_number", 1, "-i", d + "/%04d.png"]
            else: im = Image.new("RGB", (W, Ht), (70, 62, 58)); ImageDraw.Draw(im).text((W / 2, Ht / 2), c["id"], fill=(230, 220, 200), font=K.font(80), anchor="mm"); im.save(w + "/card.png"); I += ["-loop", 1, "-framerate", E.fps, "-i", w + "/card.png"]
            F.append(f"[0:v]scale={W}:{Ht}:flags=bilinear,setsar=1[v0]"); layers = []
            for p in h:
                if p.get("flash"): e = K._edge(W, Ht); im = Image.new("RGBA", (W, Ht), K._rgb(p["color"]) + (0,)); im.putalpha(e.point(lambda x: int(x * .21))); layers.append((im, 0, 0, p))
                L, g = K.panel_at(p, p["t0"] + .3, W, Ht); x, y = K._spot(p, L, g, W, Ht); layers.append((L, round(x), round(y), p))
            for q in s: L, x, y = (graphic_layer if "file" in q else caption_layer)(q, W, Ht); layers.append((L, x, y, q))
            for n, (L, x, y, q) in enumerate(layers, 1): L.save(f"{w}/l{n}.png"); I += ["-i", f"{w}/l{n}.png"]; F.append(f"{last}[{n}:v]overlay={x}:{y}:enable='between(t,{max(0, q['t0']):.3f},{q['t1'] - .001:.3f})'[v{n}]"); last = f"[v{n}]"
            ff(*I, "-filter_complex_threads", 3, "-filter_complex", ";".join(F) + f";{last}format=yuv420p[o]", "-map", "[o]", "-frames:v", N, "-r", E.fps, "-c:v", "libx264", "-threads", 3, "-preset", "ultrafast", "-crf", 26, v + ".part.mkv")
        os.replace(v + ".part.mkv", v); dump(v + ".json", key); shutil.rmtree(w, ignore_errors=True)
    if pool: pool.shutdown()
    open(O + "/join.txt", "w").write("".join(f"file '{c['id']}.mkv'\n" for c in E.shots)); out = f"{O}/{E.name}.mp4" if final else f"{E.build}/preview.mp4"; wav = f"{E.build}/audio/mix.wav"; snd = "--no-audio" not in sys.argv
    A = ["-i", wav, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k" if final else "128k"] if snd else []
    ff("-f", "concat", "-safe", 0, "-i", O + "/join.txt", *A, "-c:v", "copy", "-t", f"{E.length:.4f}", "-movflags", "+faststart", out + ".part.mp4"); os.replace(out + ".part.mp4", out)
    ms = lambda t: (lambda k: f"{k // 3600000:02d}:{k // 60000 % 60:02d}:{k // 1000 % 60:02d},{k % 1000:03d}")(round(t * 1000)); open(f"{O}/{E.name}.srt", "w", encoding="utf-8").write("".join(f"{i}\n{ms(q['t0'])} --> {ms(q['t1'])}\n{q['text']}\n\n" for i, q in enumerate(subs, 1)))
    if final: ff("-i", out, "-c:v", "libx264", "-threads", 3, "-preset", "medium", "-b:v", "2600k", "-maxrate", "3500k", "-bufsize", "7000k", "-pix_fmt", "yuv420p", *BT, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", f"{O}/{E.name}_phone.part.mp4"); os.replace(f"{O}/{E.name}_phone.part.mp4", f"{O}/{E.name}_phone.mp4")
    n = probe(out, "-count_frames", "-select_streams", "v", "-show_entries", "stream=width,height,nb_read_frames"); print(f"{'final' if final else 'preview'}: {n} | {made} of {len(S)} shots made new | {time.time() - t0:.0f} s -> {out}")
    if not n.endswith(f",{E.frames}"): raise SystemExit(f"STOP: {E.frames} frames expected")
if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; final = "--final" in sys.argv
    if len(a) != 1 or final == ("--preview" in sys.argv): sys.exit(__doc__)
    if final and "--no-audio" in sys.argv: sys.exit("STOP: a final always has sound; --no-audio is only for a preview")
    import check_config
    if check_config.report(a[0], final): sys.exit("STOP: the settings file has faults, nothing made")
    if final: machine.pause_warning(machine.locate(a[0])[0])
    if "--no-audio" not in sys.argv and subprocess.run([sys.executable, "-X", "utf8", H + "/build_audio.py", a[0]]).returncode: sys.exit(1)
    E = M.Episode(a[0])
    if final and subprocess.run([sys.executable, "-X", "utf8", H + "/qa_check.py", a[0], "--before-final"]).returncode: sys.exit("STOP: the check found something, nothing rendered")
    make(E, final)
    if final: sys.exit(subprocess.run([sys.executable, "-X", "utf8", H + "/qa_check.py", a[0], "--file", f"{E.build}/final/{E.name}.mp4"]).returncode)
