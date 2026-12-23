"""studio.py - a script in, a video out.
  python studio.py check  story.json      mistakes, story checklist, voices and the shot list (seconds, nothing is rendered)
  python studio.py stills story.json      one picture per shot, for approval  -> stills.jpg
  python studio.py draft  story.json      small, rough moving version with sound, marked DRAFT -> draft.mp4
  python studio.py final  story.json      full quality -> <story name>.mp4   (one more video per opening)
Options: --shots s01_02,s02_01 (only these)   --redo s01_02 (make again)   --fresh (rebuild shots made with older kit files)   --only pc|mac   --quick (stills at draft quality)   --out folder
Stop and start again at any time: finished frames are kept, and only shots whose content changed are rendered again."""
import argparse, glob, hashlib, json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path.insert(0, H); sys.path.insert(0, H + "/studio_farm")
import studio_plan as SP, studio_post as PO, studio_voices as VO
MODES = {"stills": dict(res=.5, spp=32, move=32, step=0), "draft": dict(res=.25, spp=12, move=12, step=2), "final": dict(res=1, spp=32, move=48, step=1)}      # final = the approved settings (still camera: layers at 32; moving camera: whole frames at 48); the worker refuses less
SKIP = ("finish_kit.py", "sound_kit.py", "sync_kit.py")      # do not change what is rendered


# building is processor work: it takes one of the shared places of cpu.sh when that file is there, so the computer stays usable
CPU = next(([b, f"{os.path.dirname(H)}/cpu.sh"] for b in ("C:/Program Files/Git/bin/bash.exe",) if os.path.exists(b) and os.path.exists(f"{os.path.dirname(H)}/cpu.sh")), [])

def kit_hash():
    """fingerprint of everything that shapes a picture: kit, room, cast"""
    h = hashlib.sha1()
    for p in sorted([p for p in glob.glob(f"{H}/*_kit.py") if os.path.basename(p) not in SKIP] + [f"{H}/{n}" for n in ("studio_stub.py", "studio_build.py", "shots.py")] + [p for k in ("set_*", "places_*", "props_*") for p in glob.glob(f"{H}/{k}.py") if not p.endswith("_kit.py")] + glob.glob(f"{H}/skill/scripts/*.py")): h.update(open(p, "rb").read() if os.path.exists(p) else b"")
    return h.hexdigest()[:10]


def kit_info():
    k = kit_hash(); p = f"{H}/cache_kit/{k}.json"; os.makedirs(f"{H}/cache_kit", exist_ok=True)
    if not os.path.exists(p):
        r = subprocess.run([sys.executable, f"{H}/studio_build.py", "info", p], capture_output=True, text=True, errors="replace")
        if not os.path.exists(p): sys.exit("The kit itself does not start:\n" + (r.stdout + r.stderr)[-2500:])
    d = json.load(open(p)); d["moods"] = list(dict.fromkeys(d["moods"] + ["rush", "closed"])); return k, d


def table(P):
    print(f"\n{P['title'] or 'Untitled'}: {len(P['videos']['']['order'])} shots, {P['length']:.2f} seconds, {P['size'][0]}x{P['size'][1]}"); by = {s["id"]: s for s in P["shots"]}; seen = set()
    for v, V in P["videos"].items():
        if v: print(f" opening {v} ({V['length']:.2f} s), its own shots:")
        for i, t in V["order"]:
            s = by[i]
            if i in seen: continue
            seen.add(i); print(f"  {i:<10}{t:6.1f}s  {s['frames'] / P['fps']:4.1f}s  " + ("card: " + str(s["card"]).replace("\n", " / ") if "card" in s else f"{s['kind']:<14}{', '.join(s['subjects']):<22} " + (f"[{s['move']}] " if s["move"] != "none" else "") + " ".join(f"{l['who']}{' (voice-over)' if l.get('offscreen') else ''}: {l['text']}" for l in s["lines"])[:80]))


def main():
    ap = argparse.ArgumentParser(usage=__doc__); ap.add_argument("mode", choices=("check", *MODES)); ap.add_argument("story"); ap.add_argument("--shots"); ap.add_argument("--redo"); ap.add_argument("--fresh", action="store_true"); ap.add_argument("--try-pitch", action="store_true"); ap.add_argument("--full", action="store_true"); ap.add_argument("--quick", action="store_true"); ap.add_argument("--only", choices=("pc", "mac")); ap.add_argument("--out"); a = ap.parse_args()
    if a.try_pitch and a.mode != "final": os.environ["STUDIO_TRY_PITCH"] = "1"      # to hear a pitch the user has not approved yet; never in a final
    for s in (sys.stdout, sys.stderr): s.reconfigure(encoding="utf-8", errors="replace")
    base = os.path.dirname(os.path.abspath(a.story)); name = os.path.splitext(os.path.basename(a.story))[0]; kh, kit = kit_info(); D = None; rows = []
    def read(takes=None):
        nonlocal D, rows
        S, notes = SP.check(SP.load(a.story), base, kit); D = os.path.abspath(a.out or os.path.join(base, S.get("folder") or name + "_studio")).replace("\\", "/"); os.makedirs(f"{D}/shots", exist_ok=True); S["_poses"] = kit["poses"]; S["_gest"] = kit["gestures"]
        if takes is None: takes = json.load(open(f"{D}/takes.json")) if os.path.exists(f"{D}/takes.json") else {}
        n, rows = VO.attach(S, base, name, f"{D}/voices", SP.guess_len); P = SP.plan(S, takes); return S, notes + n + P["notes"], P, takes
    sd = lambda s: f"{D}/shots/{s['key']}"; built = lambda s: os.path.exists(f"{sd(s)}/built.json"); rd = lambda s: json.load(open(f"{sd(s)}/built.json")); old = lambda s: built(s) and rd(s).get("kit") != kh
    try:
        S, notes, P, takes = read(); ids = [s["id"] for s in P["shots"] if "key" in s and "card" not in s]; pick = {o: [x.strip() for x in v.split(",")] for o, v in (("shots", a.shots), ("redo", a.redo)) if v}
        bad = [f'--{o}: there is no shot "{x}".{SP.near(x, ids)}' for o, v in pick.items() for x in v if x not in ids]
        if bad: raise SP.Problems(bad)
        again = {*pick.get("redo", []), *(s["id"] for s in P["shots"] if a.fresh and "card" not in s and old(s))}
        if again and a.mode != "check":      # a new take gets its own folder; the old one stays
            for i in again: takes[i] = takes.get(i, 1) + 1
            json.dump(takes, open(f"{D}/takes.json", "w")); S, notes, P, takes = read(takes)
    except SP.Problems as e:
        q = e.args[0]; print(f"\n{len(q)} thing{'s' * (len(q) != 1)} to fix in {os.path.basename(a.story)}:"); [print("  -", x) for x in q]; sys.exit(2)
    json.dump(P, open(f"{D}/plan.json", "w"), indent=1); V = P["videos"]; table(P); VO.report(rows, {k: v for q in reversed(list(V.values())) for k, v in q["room"].items()})
    if a.mode in ("check", "stills"):
        for v in V: print(f"\nstory checklist{f' (opening {v})' if v else ''}; suggestions only, nothing is changed:"); [print(f"  [{k:<4}] {t}") for k, t in SP.rules(S, P, v)]
    if notes: print("\nnotes:"); [print("  -", x) for x in dict.fromkeys(notes)]
    if a.mode == "check":      # what lies on top of every shot's still: overlay.py puts it on pictures made elsewhere
        w, h = P["size"]; fps = P["fps"]; pt = {v: PO.subtitle_parts(q, h > w) if S.get("subtitles", True) else [] for v, q in V.items()}; at = {i: (v, t) for v in reversed(list(V)) for i, t in V[v]["order"]}; os.makedirs(D, exist_ok=True)
        json.dump({s["id"]: dict(t=(s["still"] - 1) / fps, subs=PO.shot_subs(pt[at[s["id"]][0]], at[s["id"]][1], s["frames"] / fps, s.get("sub_y")), panels=[dict({k: x for k, x in p.items() if k not in ("at", "for", "time")}, t0=p.get("at", 0), t1=p["at"] + p["for"] if "for" in p and "at" in p else p.get("for", s["frames"] / fps + 1), pos=p.get("pos", "top")) for p in s.get("hud", [])]) for s in P["shots"] if "card" not in s and s["id"] in at}, open(f"{D}/overlay.json", "w"), indent=1)
        print("\nNo mistakes found."); return
    M = dict(MODES[a.mode]); tag = a.mode
    if a.quick and a.mode == "stills": M.update(res=.25, spp=12, move=12); tag = "quick"
    if a.full and a.mode == "stills": M.update(res=1); tag = "stills_full"
    want = [*pick.get("shots", []), *(pick.get("redo", []) if a.mode == "stills" else [])] or None; A = [s for s in P["shots"] if "card" not in s]; R = [s for s in A if not want or s["id"] in want]; t0 = time.time(); outd = [s["id"] for s in R if old(s)]
    if outd: print(f"note: {len(outd)} shots were made with older kit files ({', '.join(outd[:12])}). Add --fresh to make them again with the present look.")
    need = [s for s in R if not built(s)]; print(f"\n{len(R) - len(need)} of {len(R)} shots are already built, building {len(need)}", flush=True); print("quality check:", PO.checker_name())
    def mk(s, go=2):
        os.makedirs(sd(s), exist_ok=True); j = f"{sd(s)}/shot.json"; json.dump({**s, "kit": kh}, open(j, "w"), indent=1); r = subprocess.run([*CPU, sys.executable, f"{H}/studio_build.py", "shot", j, sd(s)], capture_output=True, text=True, errors="replace"); t = r.stdout + r.stderr; open(f"{sd(s)}/build.log", "w", encoding="utf-8").write(t)
        if built(s): print("\n".join(l for l in t.splitlines() if l.startswith("STUDIO")), flush=True)
        elif go > 1: mk(s, go - 1)
        else: print(f"FAILED to build {s['id']}: {t.strip().splitlines()[-1] if t.strip() else 'no output'}  (everything in {sd(s)}/build.log)", flush=True)
    if need: mk(need[0])      # the first one fills the texture caches, so the others do not write the same files at once
    with ThreadPoolExecutor(3) as ex: list(ex.map(mk, need[1:]))
    import farm; w, h = P["size"]; fps = P["fps"]; res = [int(w * M["res"]) // 2 * 2, int(h * M["res"]) // 2 * 2]; use = dict(pc=("PC",), mac=("Mac",)).get(a.only, ("PC", "Mac")); bad = {s["id"]: "could not be built" for s in R if not built(s)}; done = lambda s: f"{sd(s)}/{tag}_done"
    parts = {v: PO.subtitle_parts(q, h > w) if S.get("subtitles", True) else [] for v, q in V.items()}; at = {i: (v, t) for v in reversed(list(V)) for i, t in V[v]["order"]}; subs = lambda s: PO.shot_subs(parts[at[s["id"]][0]], at[s["id"]][1], s["frames"] / fps, s.get("sub_y"))
    def hud(s): return [dict({k: v for k, v in p.items() if k not in ("at", "for", "time")}, t0=p.get("at", 0), t1=p["at"] + p["for"] if "for" in p and "at" in p else p.get("for", s["frames"] / fps + 1), pos=p.get("pos", "top")) for p in s.get("hud", [])]
    def frames(s): return [s["still"]] if not M["step"] else list(range(1, s["frames"] + 1, M["step"]))
    def make(shots, retry=1):
        """render, finish, check. Returns {id: reasons} of the refused ones"""
        J = [dict(shot=sd(s), name=s["key"], label=s["id"], out=tag, frames=frames(s), res=res, spp=M["spp" if rd(s)["camera"] == "still" else "move"] * retry, camera=rd(s)["camera"]) for s in shots]; left = {j["label"] for j in farm.run(J, f"{D}/tmp", 3 if a.mode == "stills" else 1, use)}; bad.update({i: "rendering did not finish" for i in left}); ok = [s for s in shots if s["id"] not in left]; t = time.time(); no = {}
        for s in ok:
            d = done(s); q = f"{d}/check.json"; fp = PO.fingerprint(subs(s), hud(s), s["mood"], frames(s), res); had = json.load(open(q)) if os.path.exists(q) else {}
            if had.get("finish") != fp:
                for f in glob.glob(f"{d}/*.png"): os.remove(f)      # finished copies only; the rendered frames stay
                PO.finish(f"{sd(s)}/{tag}", d, hud(s), s["mood"], subs(s), fps); why, say = PO.gate(d, res, s["mood"], subs(s), hud(s), fps, M["step"] or 1); okd = [w for w in why if w.startswith(("face cut off", "face covered")) and any(w.startswith(x) for x in s.get("accept", []))]; why = [w for w in why if w not in okd]; say += [f"meant by the story: {w}" for w in okd]; had = dict(fails=why, remarks=say, finish=fp, spp=M["spp"] * retry)
                for i, f in enumerate(frames(s), 1):      # 1, 2, 3 ... for ffmpeg
                    if os.path.exists(f"{d}/{i:04d}.png"): os.remove(f"{d}/{i:04d}.png")
                    os.link(f"{d}/{f:05d}.png", f"{d}/{i:04d}.png")
                json.dump(had, open(q, "w"), indent=1)
            if had["fails"]: no[s["id"]] = had["fails"]; print(f"{'REFUSED by the' if a.mode == 'final' else 'would be refused in a final:'} quality check: {s['id']}: " + "; ".join(had["fails"][:4]), flush=True)
            if had["remarks"]: print(f"  remark {s['id']}: " + "; ".join(had["remarks"][:4]))
        print(f"finishing and checking {time.time() - t:.0f}s", flush=True); return no
    ok = [s for s in R if built(s)]; no = make(ok)
    if no and a.mode == "final":
        again = [s for s in ok if s["id"] in no]; print(f"rendering {len(again)} refused shots once more with twice the samples")
        for s in again:
            for x in (tag, tag + "_done"):
                k = 1; p = f"{sd(s)}/{x}"
                while os.path.exists(f"{p}_refused{k}"): k += 1
                os.rename(p, f"{p}_refused{k}")
        no = make(again, 2)
    if a.mode == "final": bad.update({i: "refused by the quality check: " + "; ".join(v[:3]) for i, v in no.items()})
    if a.mode == "stills":
        os.makedirs(f"{D}/stills", exist_ok=True); it = []
        for s in P["shots"]:
            p = f"{D}/stills/{s['id']}.png"
            if "card" in s: PO.card(s["card"], res, p)
            elif os.path.exists(f"{done(s)}/0001.png"): open(p, "wb").write(open(f"{done(s)}/0001.png", "rb").read())
            else: continue
            it.append((p, f"{s['id']}  {at[s['id']][1]:.1f}s  {s['frames'] / fps:.1f}s  {s.get('kind', 'card').replace('_', ' ')}", "  ".join(f"{l['who']}{' VO' if l.get('offscreen') else ''}: {l['text']}" for l in s["lines"]) or s.get("adds") or "", "; ".join(no.get(s["id"], []))))
        if it: o = f"{D}/{'stills' if tag == 'stills' else 'stills_quick'}.jpg"; PO.sheet(it, o, f"{P['title'] or name}: stills for approval" + (" (QUICK, not final quality)" if a.quick else ""), P["size"]); print(f"\napproval sheet: {o}")
    elif not bad:
        fine = lambda s: built(s) and os.path.exists(f"{done(s)}/check.json") and (a.mode == "draft" or not json.load(open(f"{done(s)}/check.json"))["fails"]); by = {s["id"]: s for s in P["shots"]}
        for v, q in V.items():
            O = [by[i] for i, _ in q["order"]]
            if not all("card" in s or fine(s) for s in O): print(f"\nthese shots are done; run again without --shots to join the whole video{' ' + v if v else ''}"); continue
            clips = []; os.makedirs(f"{D}/cards", exist_ok=True)
            for s in O:
                if "card" in s: p = f"{D}/cards/{s['id']}.png"; PO.card(s["card"], P["size"], p); clips.append((p, s["frames"], fps))
                else: clips.append((f"{done(s)}/%04d.png", s["frames"], fps / M["step"]))
            n = (name if a.mode == "final" else "draft") + (f"_opening_{v}" if v else ""); PO.srt(parts[v], f"{D}/{n}.srt"); wav, how = PO.sound(S, P, q, base, f"{D}/{n}.wav"); print("sound:", how); PO.video(clips, wav, f"{D}/{n}.mp4", P["size"] if a.mode == "final" else res, fps, q["length"], a.mode == "draft"); print(f"\nvideo{' (DRAFT quality)' if a.mode == 'draft' else ''}: {D}/{n}.mp4")
    if bad: print("\nNOT finished, so no video was made:" if a.mode != "stills" else "\nNOT finished:"); [print(f"  - {i}: {v}") for i, v in sorted(bad.items())]; print("Run the same command again to try these once more."); sys.exit(1)
    print(f"all done in {time.time() - t0:.0f}s")


if __name__ == "__main__": main()
