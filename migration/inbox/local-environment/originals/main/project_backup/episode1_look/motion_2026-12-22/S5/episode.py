"""Puts Episode 1 together. Pictures, voices and music are separate inputs: a changed voice file (same name) is heard in the next run, nothing is rendered again.
  python episode.py add c5 <folder of raw frames> [track.json]    note where a clip's rendered frames are (0001.png or 00001.png ...)
  python episode.py make          grade, panels, captions and check of every new clip, <clip>.mp4 with its own piece of the sound, and a new full cut. Clips that are not there yet stand as their approved still"""
import sys, os, json, re, glob, shutil, subprocess, hashlib, time
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); os.chdir(H); sys.path[:0] = [H]
E = "episode"; OUT = "C:/Users/justi/OneDrive/Desktop/AI slop for claude/samples/ep1_clips"; os.makedirs(E, exist_ok=True); os.makedirs(OUT, exist_ok=True); LIST = f"{E}/clips.json"
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
CROPPED = {"face cut off: GRANDPA": "c4a"}
RULED = ("skin too hot", "face too bright", "dark face", "too bright", "too dark")
def soften(src, dst, n, k, lift=0):
    """highlights only, the same on every frame: the brightest tones come down by k of 255, hue kept, nothing below 190 changes. lift: middle tones up by about half of it, highlights stay"""
    import numpy as np; from PIL import Image
    for f in range(1, n + 1): v = np.asarray(Image.open(src[f]).convert("RGB")).astype(np.float32); m = v.max(2, keepdims=True); w = m / 255; g = m + lift * w ** 1.3 * np.clip(1 - (w / .94) ** 8, 0, 1); u = np.clip((m - 190) / 65, 0, 1); Image.fromarray(np.uint8(np.clip(v * (g - k * u * u * (3 - 2 * u)) / np.maximum(m, 1) + .5, 0, 255))).save(f"{dst}/{f:04d}.png", compress_level=1)
def ruling(i, d, o, s, fps, why):
    """coordinator's ruling in BRIEF_EP1.md: where the approved still fails one of these checks itself, the limit is the still's own value + .02 (dark: - .02), on every frame. Nothing else is loosened"""
    import finish_kit as K, studio_post as PO; m = s["mood"] if s["mood"] in K.MOODF else PO.MOOD.get(s["mood"], "any"); m = m if m in K.MOODF else "any"; tr = f"{d}/track.json"; tr = tr if os.path.exists(tr) else None
    r = K.check(f"{d}/done", track=tr, mood=m, fps=fps, subs=o["subs"], panels=o["panels"]); q0 = K.check([f"../approved_stills/{i[1:]}.png"], track=PO.still_track(tr, 1) if tr else None, mood=m, workers=1)["problems"]; own = {q["what"]: q["value"] for q in q0}
    if tr and i in ("c3b", "c6", "c8"): own = {q["what"]: q["value"] for q in K.check([f"../approved_stills/{i[1:]}.png"], track=PO.still_track(tr, 80 if i == "c3b" else s["still"]), mood=m, workers=1)["problems"]}
    log, left = [], []      # frame 1 is still in the whip-pan: the still matches frame 80 best, so its face box
    for w in dict.fromkeys(q["what"] for q in r["problems"] if q["what"].startswith(RULED)):
        dark = "dark" in w; v = [q["value"] for q in r["problems"] if q["what"] == w]; x = min(v) if dark else max(v); lim = None if w not in own else own[w] - .02 if dark else own[w] + .02; ok = lim is not None and (x >= lim if dark else x <= lim); log.append(dict(check=w, worst=round(float(x), 4), still=own.get(w), limit=lim, frames=len(v), ok=bool(ok))); ok or left.append(w)
    for w, i_ in CROPPED.items():      # coordinator: only people whom the approved still itself crops, only after the reviewer found the crop equal on all frames
        v = [q["value"] for q in r["problems"] if q["what"] == w]
        if v and i == i_ and w in own: log.append(dict(check=w, worst=round(float(max(v)), 4), still=own[w], limit="reviewer: crop no worse than the still on all frames", frames=len(v), ok=True)); left = [x for x in left if x != w]
    HEAD = {"c8": {"GRANDPA": (1, 73, .29)}, "c6": {"GIRL": (1, 252, .064), "GRANDMA": (1, 252, .0434)}}      # coordinator's decisions of 22 Dec, 02:1x (REVIEW_LOG.md): frames and largest crop allowed, not covered by the stills
    for n, (f0, f1, most) in HEAD.get(i, {}).items():
        w = f"face cut off: {n}"; Q = [(int(q["frame"]), q["value"]) for q in r["problems"] if q["what"] == w]
        hair = True
        if i == "c6":      # the face box is larger than the head: the decision (tip of Mei's left pigtail out on f140-252 only, at most 67 px; Mei's head and Grandma's hair 18 px inside) is tested on the hair itself, measured in the scene on every frame
            J = json.load(open(f"{E}/c6_hair.json")); X = {int(k): x for k, x in J["px"].items()}; hair = J["code"] in json.load(open(LIST))["c6"]["raw"] and len(X) == s["frames"] and all(x["grandma_right"] >= 18 and x["mei_head_left"] >= 18 and x["mei_tail_left"] >= (-67 if f >= 140 else 0) for f, x in X.items())
        if Q: ok = hair and all(f0 <= f <= f1 and v <= most for f, v in Q); log.append(dict(check=w, worst=round(float(max(v for _, v in Q)), 4), still=own.get(w), limit=f"coordinator: f{f0}-{f1}, at most {most}", frames=f"{min(f for f, _ in Q)}-{max(f for f, _ in Q)}", ok=bool(ok))); left = [x for x in left if x != w or not ok]
    b_ = "skin, paper or table burnt (above 245)"
    if any(b_ in f for f in why) and b_ in own:      # coordinator (end of BRIEF_EP1.md): where the still fails it too, the limit is the still's share x 1.25, measured on every frame without captions and panels
        PO.finish(f"{d}/raw", f"{d}/bare", [], s["mood"], [], fps); B = K.check(f"{d}/bare", track=tr, mood=m, fps=fps); v = [q["value"] for q in B["problems"] if q["what"] == b_]; x = max(v, default=0); log.append(dict(check=b_, worst=round(float(x), 4), still=round(float(own[b_]), 4), limit=round(1.25 * own[b_], 4), frames=len(os.listdir(f"{d}/bare")), above=sum(q > 1.25 * own[b_] for q in v), ok=bool(x <= 1.25 * own[b_]))); shutil.rmtree(f"{d}/bare", ignore_errors=True)
    keep = []
    for f in why:
        name = re.sub(r" \(\d+ frames\)$", "", f)
        if name.startswith("below the user's quality floor: "): bad = [w for w in name.split(": ", 1)[1].split(", ") if not (w.startswith(RULED) and any(l["check"] == w and l["ok"] for l in log))]; bad and keep.append("below the user's quality floor: " + ", ".join(bad))
        elif not any(l["check"] == name and l["ok"] for l in log): keep.append(f)
    return keep, log


def main():
    import msvcrt; global LOCK; LOCK = open(f"{E}/run.lock", "w")      # one run at a time: a second one waits
    while True:
        try: msvcrt.locking(LOCK.fileno(), msvcrt.LK_NBLCK, 1); break
        except OSError: time.sleep(2)
    have = json.load(open(LIST)) if os.path.exists(LIST) else {}
    if sys.argv[1] == "add": have[sys.argv[2]] = dict(raw=os.path.abspath(sys.argv[3]).replace("\\", "/"), track=os.path.abspath(sys.argv[4]).replace("\\", "/") if len(sys.argv) > 4 else None); json.dump(have, open(LIST, "w"), indent=1); print("noted", sys.argv[2]); return
    subprocess.run([sys.executable, "-X", "utf8", "studio.py", "check", "stories/booth_four.json"], check=True, stdout=subprocess.DEVNULL); subprocess.run([sys.executable, "-X", "utf8", "overlay.py", "stories/booth_four_studio", "../approved_stills", "final_approved"], check=True, stdout=subprocess.DEVNULL)
    import studio_post as PO, studio_plan as SP; P = json.load(open("stories/booth_four_studio/plan.json", encoding="utf-8")); S = json.load(open("stories/booth_four.json", encoding="utf-8")); O = json.load(open("stories/booth_four_studio/overlay.json", encoding="utf-8")); v, V = next(iter(P["videos"].items())); fps = P["fps"]; at = dict(map(tuple, V["order"])); by = {s["id"]: s for s in P["shots"]}
    wav = "../S7/ep1_full_mix.wav"; L = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav], capture_output=True, text=True).stdout); assert abs(L - V["length"]) < .03, ("S7's mix has another length", L, V["length"]); print("sound: S7/ep1_full_mix.wav of", time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(wav)))); PO.srt(PO.subtitle_parts(V, True), f"{E}/episode1.srt"); segs = []; state = {}
    for i, t in V["order"]:
        s = by[i]; n = s["frames"]; c = have.get(i); d = f"{E}/{i}"; o = O[i]; m = f"{E}/{i}.mkv"
        F = {int(re.sub(r"\D", "", os.path.basename(p))): p for p in glob.glob(c["raw"] + "/*.png")} if c else {}; full = c and all(f in F for f in range(1, n + 1))
        if c and not full: print(f"{i}: only {len(F)} of {n} frames, its approved still is used")
        key = hashlib.sha1(json.dumps([o, n, s["mood"], [os.path.getmtime(F[f]) for f in range(1, n + 1)] if full else i, open("finish_kit.py", encoding="utf-8").read(), "r4", *(["f"] if i in ("c3b", "c6", "c8") else []), *([c["soft"]] if c and c.get("soft") else []), *([c["look"]] if c and c.get("look") else []), *([c["lift"]] if c and c.get("lift") else [])], sort_keys=True).encode()).hexdigest(); mem = f"{E}/{i}.key"
        if not (os.path.exists(mem) and open(mem).read() == key and os.path.exists(m)):
            if full:
                r = f"{d}/raw"; shutil.rmtree(d, ignore_errors=True); os.makedirs(r); soften(F, r, n, c["soft"], c.get("lift", 0)) if c.get("soft") else [os.link(F[f], f"{r}/{f:04d}.png") for f in range(1, n + 1)]; c.get("track") and shutil.copyfile(c["track"], f"{d}/track.json")
                PO.finish(r, f"{d}/done", o["panels"], c.get("look") or s["mood"], o["subs"], fps); why, say = PO.gate(f"{d}/done", P["size"], s["mood"], o["subs"], o["panels"], fps, 1); why, log = ruling(i, d, o, s, fps, why) if why else (why, []); json.dump(dict(fails=why, remarks=say, ruling=log), open(f"{d}/gate.json", "w"), indent=1); src = ["-framerate", fps, "-i", f"{d}/done/%05d.png"]
            else: src = ["-loop", 1, "-framerate", fps, "-i", f"final_approved/{i[1:]}.png"]
            ff(*src, "-frames:v", n, "-c:v", "libx264", "-crf", 14, "-preset", "medium", "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", m); open(mem, "w").write(key)
        segs.append(m); g = json.load(open(f"{d}/gate.json")) if full else None; state[i] = "still" if not full else "ok" if not g["fails"] else "CHECK: " + "; ".join(g["fails"])
        if g and g.get("ruling"): [print("  ruling", i, l) for l in g["ruling"]]
        if g and g["remarks"]: print("  remark", i, "; ".join(g["remarks"]))
        if full: ff("-i", m, "-ss", f"{t:.4f}", "-t", f"{n / fps:.4f}", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", f"{OUT}/clip_{i[1:]}.mp4")
    open(f"{E}/join.txt", "w").write("".join(f"file '{H}/{m}'\n" for m in segs)); left = [i for i, x in state.items() if x == "still"]; name = "episode1_full.mp4" if not left else "episode1_cut_so_far.mp4"
    ff("-f", "concat", "-safe", 0, "-i", f"{E}/join.txt", "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{V['length']:.4f}", "-movflags", "+faststart", f"{OUT}/{name}")
    [print(f"{i:4} {x}") for i, x in state.items()]; print("cut:", f"{OUT}/{name}", "| still pictures:", " ".join(left) or "none")
if __name__ == "__main__": main()
