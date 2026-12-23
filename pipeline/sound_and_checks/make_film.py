"""make_film.py : puts pictures, sound, captions and boxes together. EP is a number, for example 5.

make_film.py EP --preview    540x960: finished pictures where they exist, else the newest test, else a card -> film/preview.mp4
make_film.py EP --final      full size, only finished pictures. All checks run before and after -> film/epNN.mp4, _phone.mp4, .srt
  --accept-not-checked       makes the final although some checks could not run. A FAIL always stops it.
  --no-audio                 a preview without sound"""
import multiprocessing, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import captions, common
from common import Stop, paths
from episode import Episode
from PIL import Image, ImageDraw

COLOR = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


def ff(*a):
    p = subprocess.run([paths.ffmpeg(), "-v", "error", "-nostdin", "-y", *map(str, a)], capture_output=True, text=True)
    if p.returncode:
        raise Stop("ffmpeg: " + p.stderr[-800:])


def full(folder, n):
    return all((Path(folder) / f"{f:04d}.png").is_file() for f in range(1, n + 1))


def newest_test(E, c):
    best = None
    for pattern in E.tests(c):
        for d in Path(pattern.anchor).glob(pattern.relative_to(pattern.anchor).as_posix()):
            if full(d, c["frames"]):
                age = (d / "0001.png").stat().st_mtime
                best = max(best or (0, d), (age, d), key=lambda x: x[0])
    return best and best[1]


def picture(job):
    """one finished film picture as raw bytes"""
    src, name, t, C, hud, graphics, size = job
    if src:
        im = Image.open(src).convert("RGB")
        im = im if im.size == size else im.resize(size, Image.LANCZOS)
    else:
        im = Image.new("RGB", size, (70, 62, 58))
        ImageDraw.Draw(im).text((size[0] / 2, size[1] / 2), name, fill=(230, 220, 200), font=common.drawing().font(80), anchor="mm")
    im = common.drawing().overlay(im, t, (), hud)
    for g in graphics:
        if g["t0"] <= t < g["t1"]:
            L = Image.open(g["file"]).convert("RGBA")
            w = round(size[0] * g["w"])
            L = L.resize((w, round(L.height * w / L.width)), Image.LANCZOS)
            im.paste(L, (round(g["xy"][0] * size[0] - w / 2), round(g["xy"][1] * size[1] - L.height / 2)), L)
    return captions.draw(im, t, C).tobytes()


def shot_film(E, c, folder, items, size, out, final, pool):
    """film of one shot without sound; kept when nothing changed"""
    n, (C, hud, graphics) = c["frames"], items
    files = [folder / f"{f:04d}.png" if folder else None for f in range(1, n + 1)]
    marks = [(str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in files if p]
    code = [common.file_sha(p) for p in (Path(__file__), Path(captions.__file__), common.LIB / "finish_kit.py")]
    added = [(g["file"], os.path.getmtime(g["file"])) for g in graphics]
    key = common.sha(code, marks, added, items, size, n, E.fps, c["start"], final)
    mark = out.with_suffix(".json")
    if out.exists() and mark.exists() and common.load(mark) == key:
        return False
    quality = ["-preset", "medium", "-crf", "14"] if final else ["-preset", "ultrafast", "-crf", "26"]
    part = out.with_name(out.stem + ".part.mkv")
    p = subprocess.Popen([paths.ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(E.fps),
                          "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-threads", "3",
                          *quality, *COLOR, str(part)], stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    jobs = [(src and str(src), c["id"], c["start"] + (f + .01) / E.fps, C, hud, graphics, size) for f, src in enumerate(files)]
    try:
        for i in range(0, n, 24):      # one second at a time, so the memory stays small
            for raw in pool.map(picture, jobs[i:i + 24]):
                p.stdin.write(raw)
    except OSError:
        pass
    _, error = p.communicate()
    if p.returncode:
        raise Stop(f"the film of shot {c['id']} failed: {error.decode(errors='replace')[-400:]}")
    os.replace(part, out)
    common.save(mark, key)
    return True


def srt(C):
    def clock(t):
        k = round(t * 1000)
        return f"{k // 3600000:02d}:{k // 60000 % 60:02d}:{k // 1000 % 60:02d},{k % 1000:03d}"
    return "".join(f"{i}\n{clock(q['t0'])} --> {clock(q['t1'])}\n{q['text']}\n\n" for i, q in enumerate(C, 1))


def make(E, final, sound=True):
    began, folder = time.time(), E.folder / "film"
    parts = folder / ("final" if final else "preview")
    parts.mkdir(parents=True, exist_ok=True)
    size = E.size if final else (E.size[0] // 2, E.size[1] // 2)
    C, hud, graphics, made = captions.make(E), E.hud(), E.graphics(), 0
    # "spawn": on Linux a forked helper would hold ffmpeg's input open and the film would never end
    with ProcessPoolExecutor(3, mp_context=multiprocessing.get_context("spawn")) as pool:
        for c in E.shots:
            src = E.pictures(c) if full(E.pictures(c), c["frames"]) else None
            if not src and final:
                raise Stop(f"shot {c['id']} is not finished")
            kind = "finished" if src else "test"
            src = src or newest_test(E, c)
            a, b = c["start"], c["start"] + c["length"]
            items = [[q for q in Q if q["t1"] > a + .02 and q["t0"] < b - .02] for Q in (C, hud, graphics)]
            made += shot_film(E, c, src, items, size, parts / f"{c['id']}.mkv", final, pool)
            print(f"  {c['id']:6} {c['start']:6.2f} s  {kind if src else 'card':9}" + " / ".join(q["text"] for q in items[0]))
    (parts / "join.txt").write_text("".join(f"file '{c['id']}.mkv'\n" for c in E.shots), encoding="utf-8")
    out = folder / (f"{E.name}.mp4" if final else "preview.mp4")
    wav = ["-i", E.folder / "audio" / "mix.wav", "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"] if sound else []
    part = out.with_name(out.stem + ".part.mp4")
    ff("-f", "concat", "-safe", 0, "-i", parts / "join.txt", *wav, "-c:v", "copy", "-t", f"{E.length:.4f}", "-movflags", "+faststart", part)
    os.replace(part, out)
    out.with_suffix(".srt").write_text(srt(C), encoding="utf-8")
    if final:
        ff("-i", out, "-c:v", "libx264", "-threads", 3, "-preset", "medium", "-b:v", "2600k", "-maxrate", "3500k", "-bufsize", "7000k", "-pix_fmt",
           "yuv420p", *COLOR, "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", folder / f"{E.name}_phone.mp4")
    print(f"{'final' if final else 'preview'}: {made} of {len(E.shots)} shots made new, {time.time() - began:.0f} s -> {out}")
    return out


def run(a):
    names = [x for x in a if not x.startswith("--")]
    final = "--final" in a
    if len(names) != 1 or final == ("--preview" in a):
        raise Stop("write for example: make_film.py 5 --preview")
    if final and "--no-audio" in a:
        raise Stop("a final always has sound")
    import build_audio, check
    E = Episode(names[0])
    sound = "--no-audio" not in a
    if sound:
        E = build_audio.ensure(E, False)
        build_audio.mix(E)
    if not final:
        make(E, False, sound)
        return 0
    accept = "--accept-not-checked" in a
    code = check.report(names[0], film=False)
    if code == 1 or code == 2 and not accept:
        raise Stop("nothing was made. Repair what FAILED" + (", or look at NOT CHECKED yourself and add --accept-not-checked" if code == 2 else ""))
    make(E, True)
    return check.report(names[0])


if __name__ == "__main__":
    common.main(run)
