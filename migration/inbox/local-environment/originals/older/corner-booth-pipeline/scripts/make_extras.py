"""Posting extras for Corner Booth to Yale: SRT subtitles, cover thumbnails, posting kit.

    python scripts/make_extras.py --parts 1 2 3 4 [--no-srt] [--no-thumbs] [--no-kit]

* output/part{N}.srt         - absolute episode times from render_episode.build_timeline
                               (same segment/VO_LEAD logic as the renderer), 2-6 words per cue.
                               If render_episode can't be imported (it is being edited), the
                               segment timing is replicated locally: duration = max(time_range,
                               vo_duration + 0.35), VO starts 0.15 s in. Time-based, so the
                               renderer's fps (24 or 30) doesn't matter.
                               Parts whose VO jsons are missing / older than config/STORY_READY /
                               don't match the config text are flagged: re-run after VO regen.
* output/part{N}_thumb_vertical.png (1080x1920) / _thumb_horizontal.png (1280x720)
                             - frame picked automatically from CLEAN material of that part:
                               generated clip takes (fresh ones preferred), the part's keyframes
                               (assets/keyframes/*.png via config/keyframes.json used_by), and
                               reference footage. assets/clips/_old_story/ is ignored. A part is
                               skipped only if nothing usable exists. Hook = episode title.
* output/posting_kit.md      - titles, descriptions, hashtags, pinned comments, cover files.
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (ASSETS, CONFIG, FFMPEG, FFPROBE, FONTS, OUTPUT, PALETTE, ROOT, VOICEOVER,  # noqa: E402
                    clip_sources, load_episode, parse_range, probe_duration)

try:  # the renderer is edited concurrently by another agent: never let it break extras
    import render_episode as RE  # noqa: E402  (main() is guarded)
    _RE_ERR = None
except Exception as e:  # noqa: BLE001
    RE, _RE_ERR = None, f"{type(e).__name__}: {e}"

CYAN, GOLD, WHITE, PANEL, NAVY = (PALETTE[k] for k in ("hud_cyan", "gold", "white", "hud_panel", "navy"))

VO_LEAD = getattr(RE, "VO_LEAD", 0.15)
VO_TAIL = getattr(RE, "VO_TAIL", 0.35)
FAKE_WPS = getattr(RE, "FAKE_WPS", 2.6)
REF_VIDEO = (ASSETS / "reference" / "clip1_reference.mp4").resolve()
REF_CLEAN_END = getattr(RE, "REF_CLEAN_END", 6.70)
KEYFRAMES = ASSETS / "keyframes"
STORY_READY = CONFIG / "STORY_READY"
IGNORE_DIRS = {"_old_story"}
GRADES_LOCAL = {  # copy of render_episode.GRADES (used if the import fails)
    "full": ("curves=all='0/0.022 0.25/0.236 0.5/0.5 0.75/0.765 1/0.985',"
             "colorbalance=rs=0.03:bs=-0.035:rm=0.025:bm=-0.025:rh=0.015:bh=-0.02,"
             "vibrance=intensity=0.06"),
    "ref": ("curves=all='0/0.01 0.25/0.244 0.5/0.5 0.75/0.757 1/0.993',"
            "colorbalance=rs=0.015:bs=-0.018:rm=0.012:bm=-0.012"),
}


def log(msg):
    print(f"[extras] {msg}", flush=True)


# =========================================================================== config helpers
def series_info() -> tuple[str, int]:
    try:
        data = json.loads((CONFIG / "episodes.json").read_text(encoding="utf-8"))
        return data.get("series", "Corner Booth to Yale"), len(data["episodes"])
    except Exception:  # noqa: BLE001
        return "Corner Booth to Yale", 4


def hook_for(ep: dict, part: int) -> str:
    """Thumbnail hook = episode title up to any colon ("Boss Wave: Friday Rush" -> BOSS WAVE)."""
    title = (ep.get("title") or "").split(":")[0].strip()
    return title.upper() if title else f"PART {part}"


def final_quest(ep: dict) -> float:
    q = 0.0
    for c in ep["clips"]:
        q = c.get("hud", {}).get("quest_percent", q)
    return float(q)


def vo_problems(ep: dict) -> list[str]:
    """Clip ids whose VO json is missing, older than config/STORY_READY, or whose text no
    longer matches the config voiceover (=> the SRT must be regenerated later)."""
    ready = STORY_READY.stat().st_mtime if STORY_READY.exists() else 0
    norm = lambda s: " ".join(str(s).split()).lower()  # noqa: E731
    bad = []
    for c in ep["clips"]:
        js = VOICEOVER / f"{c['id']}.json"
        if not js.exists():
            bad.append(f"{c['id']}(missing)")
            continue
        try:
            text = json.loads(js.read_text(encoding="utf-8")).get("text", "")
        except Exception:  # noqa: BLE001
            bad.append(f"{c['id']}(unreadable)")
            continue
        if js.stat().st_mtime < ready:
            bad.append(f"{c['id']}(older than STORY_READY)")
        elif text and norm(text) != norm(c.get("voiceover", "")):
            bad.append(f"{c['id']}(text mismatch)")
    return bad


# =========================================================================== timeline (fallback)
def _load_vo_local(clip: dict):
    """Mirror of render_episode.load_vo: (vo_duration, words relative to VO start)."""
    cid = clip["id"]
    mp3, js = VOICEOVER / f"{cid}.mp3", VOICEOVER / f"{cid}.json"
    data = None
    if js.exists():
        try:
            data = json.loads(js.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            data = None
    if data and data.get("words"):
        dur = float(data.get("duration") or 0) or (probe_duration(mp3) if mp3.exists() else 0)
        return dur, [{"text": w["text"], "start": float(w["start"]), "end": float(w["end"])}
                     for w in data["words"]]
    toks = clip.get("voiceover", "").split()
    dur = probe_duration(mp3) if mp3.exists() else len(toks) / FAKE_WPS
    slot = dur / max(1, len(toks))
    return dur, [{"text": t, "start": i * slot, "end": i * slot + slot * 0.9} for i, t in enumerate(toks)]


def build_timeline_local(ep: dict) -> list:
    segs, t = [], 0.0
    for clip in ep["clips"]:
        a, b = parse_range(clip["time_range"])
        vo_dur, words = _load_vo_local(clip)
        dur = max(b - a, vo_dur + VO_TAIL)
        base = t + VO_LEAD
        segs.append(SimpleNamespace(clip=clip, start=t, end=t + dur, words=[
            {"text": w["text"], "start": base + w["start"], "end": base + w["end"]} for w in words]))
        t += dur
    return segs


def timeline(ep: dict) -> list:
    if RE is not None:
        try:
            return RE.build_timeline(ep)
        except Exception as e:  # noqa: BLE001
            log(f"render_episode.build_timeline failed ({type(e).__name__}: {e}); using local timing")
    return build_timeline_local(ep)


def take_list(clip: dict) -> list:
    """[(path, t_in, length, grade)] like render_episode.take_list, minus ignored folders."""
    takes = None
    if RE is not None:
        try:
            takes = RE.take_list(clip)
        except Exception as e:  # noqa: BLE001
            log(f"{clip['id']}: render_episode.take_list failed ({e}); using local")
    if takes is None:
        takes = []
        src = clip.get("source")
        if src:
            p = (ROOT / src["path"]).resolve()
            try:
                full = probe_duration(p)
                a, b = (src.get("trim") or [0.0, full])[:2]
                b = min(b, full, REF_CLEAN_END if p == REF_VIDEO else full)
                takes = [(p, a, b - a, "ref" if p == REF_VIDEO else "full")]
            except Exception:  # noqa: BLE001
                pass
        else:
            for p in clip_sources(clip["id"]):
                try:
                    d = probe_duration(p)
                    if d > 0.3:
                        takes.append((p, 0.0, d, "full"))
                except Exception:  # noqa: BLE001
                    pass
    return [t for t in takes if not IGNORE_DIRS & set(Path(t[0]).parts) and Path(t[0]).exists()]


# =========================================================================== SRT
def srt_ts(t: float) -> str:
    ms = max(0, int(round(t * 1000)))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def cue_groups(words: list) -> list[list]:
    """Split one segment's words into readable 2-6 word cues."""
    words = [w for w in words if w["text"].strip()]
    phrases, cur = [], []
    for w in words:
        if cur:
            prev = cur[-1]
            if prev["text"].rstrip()[-1:] in ".?!,;:…—" or w["start"] - prev["end"] > 0.45:
                phrases.append(cur)
                cur = []
        cur.append(w)
    if cur:
        phrases.append(cur)
    groups = []
    for ph in phrases:  # balanced split of long phrases, <=6 words each
        n = math.ceil(len(ph) / 6)
        b = [int(round(i * len(ph) / n)) for i in range(n + 1)]
        groups.extend(ph[b[i]:b[i + 1]] for i in range(n))
    # merge 1-word cues into a neighbour (prefer the previous one) when it stays <=6 words
    out = []
    for g in groups:
        if out and (len(g) == 1 or len(out[-1]) == 1) and len(out[-1]) + len(g) <= 6:
            out[-1] = out[-1] + g
        else:
            out.append(g)
    return out


def make_srt(part: int) -> Path:
    ep = load_episode(part)
    segs = timeline(ep)
    cues = []
    for seg in segs:
        for g in cue_groups(seg.words):
            cues.append({"t0": g[0]["start"] - 0.06, "end": g[-1]["end"], "seg_end": seg.end,
                         "text": " ".join(w["text"].strip() for w in g)})
    for i, c in enumerate(cues):
        t1 = min(c["end"] + 0.4, c["seg_end"])
        if i + 1 < len(cues):
            nxt = cues[i + 1]["t0"]
            t1 = nxt if nxt - c["end"] < 0.7 else min(t1, nxt)
        c["t1"] = max(t1, c["t0"] + 0.4)
    lines = []
    for i, c in enumerate(cues, 1):
        lines += [str(i), f"{srt_ts(c['t0'])} --> {srt_ts(c['t1'])}", c["text"], ""]
    out = OUTPUT / f"part{part}.srt"
    out.write_text("\n".join(lines), encoding="utf-8")
    log(f"wrote {out.name} ({len(cues)} cues, episode {segs[-1].end:.2f}s)")
    bad = vo_problems(ep)
    if bad:
        log(f"part{part}: STALE VO -> re-run SRT after VO regeneration: {', '.join(bad)}")
    return out


# =========================================================================== frame picker
STILL_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def probe_wh(path) -> tuple[int, int]:
    out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                          "stream=width,height", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def read_frames(path, t_in, length, fps=None, vf_extra="", at=None, scale_w=None):
    """Decode frames as RGB uint8 arrays. Either sampled at `fps` over [t_in, t_in+length]
    or a single frame at time `at`."""
    w, h = probe_wh(path)
    if scale_w:
        w, h = scale_w, int(round(h * scale_w / w / 2)) * 2
        vf_extra = f"scale={w}:{h}" + ("," + vf_extra if vf_extra else "")
    if Path(path).suffix.lower() in STILL_EXT:  # keyframe still: one frame, no seeking
        cmd = [FFMPEG, "-v", "error", "-i", str(path), "-frames:v", "1"]
    elif at is not None:
        cmd = [FFMPEG, "-v", "error", "-ss", f"{at:.3f}", "-i", str(path), "-frames:v", "1"]
    else:
        cmd = [FFMPEG, "-v", "error", "-ss", f"{t_in:.3f}", "-t", f"{length:.3f}", "-i", str(path)]
        vf_extra = f"fps={fps}" + ("," + vf_extra if vf_extra else "")
    vf = (vf_extra + "," if vf_extra else "") + "format=rgb24"
    raw = subprocess.run(cmd + ["-vf", vf, "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def lap_var(gray: np.ndarray) -> float:
    g = gray.astype(np.float32)
    lap = (-4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:])
    return float(lap.var())


def face_score(rgb: np.ndarray) -> float:
    """Face-visibility heuristic for the stylized character: the largest connected blob of
    bright peach skin (the wood paneling is darker/more orange) that contains small dark
    features (eyes/brows/mouth). The back of the head or a raised hand scores low."""
    h, w = rgb.shape[:2]
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    y = 0.299 * r + 0.587 * g + 0.114 * b
    cb = 128 - 0.1687 * r - 0.3313 * g + 0.5 * b
    cr = 128 + 0.5 * r - 0.4187 * g - 0.0813 * b
    skin = (y > 140) & (cb > 92) & (cb < 128) & (cr > 132) & (cr < 168)
    cs = max(4, w // 40)                                    # grid cell size
    gh, gw = h // cs, w // cs
    dens = skin[:gh * cs, :gw * cs].reshape(gh, cs, gw, cs).mean(axis=(1, 3))
    dense = dens > 0.45
    seen = np.zeros_like(dense)
    best = (0, None)
    for sy, sx in zip(*np.nonzero(dense)):                  # flood-fill components
        if seen[sy, sx]:
            continue
        stack, comp = [(sy, sx)], []
        seen[sy, sx] = True
        while stack:
            cy, cx = stack.pop()
            comp.append((cy, cx))
            for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                if 0 <= ny < gh and 0 <= nx < gw and dense[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    stack.append((ny, nx))
        if len(comp) > best[0]:
            best = (len(comp), comp)
    if not best[1]:
        return 0.0, (0.4, 0.3, 0.6, 0.5)
    ys, xs = zip(*best[1])
    y0, y1, x0, x1 = min(ys) * cs, (max(ys) + 1) * cs, min(xs) * cs, (max(xs) + 1) * cs
    area = best[0] / (gh * gw)
    box = y[y0:y1, x0:x1]
    dark = float((box < 70).mean())                         # eyes/brows/mouth inside the blob
    feat = 1.0 if 0.01 <= dark <= 0.10 else 0.25
    aspect = (x1 - x0) / max(1, y1 - y0)
    shape = 1.0 if 0.6 <= aspect <= 1.7 else 0.5           # head-ish, not an arm/sleeve
    upper = 1.0 if (y0 + y1) / 2 < h * 0.65 else 0.5        # faces sit in the upper part
    return min(area / 0.035, 1.0) * feat * shape * upper, (x0 / w, y0 / h, x1 / w, y1 / h)


FACE_WORDS = ("close-up", "expression", "smiles", "smiling", "face", "grin", "eyes")


# Source priority bonus: fresh new-story takes > keyframe stills > older/fallback takes > reference.
SOURCE_BONUS = {"fresh": 0.25, "keyframe": 0.15, "take": 0.0, "ref": -0.05}


def part_keyframes(ep: dict) -> list[tuple[str, dict, Path]]:
    """(name, owning clip, png) for keyframes used by this part's clips (keyframes.json used_by,
    plus clip init/alt_inits that name a keyframe). Only existing files."""
    clips = {c["id"]: c for c in ep["clips"]}
    try:
        kfs = json.loads((CONFIG / "keyframes.json").read_text(encoding="utf-8"))["keyframes"]
    except Exception as e:  # noqa: BLE001
        log(f"keyframes.json unreadable ({e})")
        kfs = []
    users = {k["name"]: [u for u in k.get("used_by", []) if u in clips] for k in kfs}
    for c in ep["clips"]:
        for name in [c.get("init")] + list(c.get("alt_inits") or []):
            if isinstance(name, str) and name in users and c["id"] not in users[name]:
                users[name].append(c["id"])
    out = []
    for name, ids in users.items():
        png = KEYFRAMES / f"{name}.png"
        if ids and png.exists():
            out.append((name, clips[ids[0]], png))
    return out


def _score_frames(frames, base: dict, t0: float, step: float, out: list):
    lum = frames.mean(axis=(1, 2, 3))
    med = float(np.median(lum))
    for i, fr in enumerate(frames):
        gray = fr.mean(axis=2)
        nb = [lum[j] for j in (i - 1, i + 1) if 0 <= j < len(frames)]
        jump = max([abs(lum[i] - v) for v in nb] or [0.0])
        face, fbox = face_score(fr)
        out.append(dict(base, fbox=fbox, t=t0 + i * step,
                        sharp=math.log1p(lap_var(gray)),
                        mid=float(((gray > 45) & (gray < 210)).mean()), face=face,
                        flash=max(0.0, lum[i] / max(med, 1) - 1.15) * 4 + max(0.0, jump - 12) / 20))


def pick_frame(part: int):
    """Score candidate frames over the part's clean takes and keyframe stills; return the best
    (None if nothing usable exists)."""
    ep = load_episode(part)
    ready = STORY_READY.stat().st_mtime if STORY_READY.exists() else 0
    cands = []
    for clip in ep["clips"]:
        hud = clip.get("hud", {})
        a, b = parse_range(clip["time_range"])
        seg_len = b - a
        for path, t_in, length, grade in take_list(clip):
            path = Path(path)
            if grade == "ref" or path.resolve() == REF_VIDEO:
                kind = "ref"
            elif "fallback" not in {p.lower() for p in path.parts} and path.stat().st_mtime >= ready:
                kind = "fresh"
            else:
                kind = "take"
            lo, hi = 0.35, length - 0.35          # skip head/tail: cut flashes live there
            if hud.get("alert_banner"):           # banner moment: map seg time -> take time
                hi = min(hi, float(hud.get("alert_at", 0.5)) * length / max(seg_len, length) - 0.3)
            if hi - lo < 0.3:
                continue
            try:
                frames = read_frames(path, t_in + lo, hi - lo, fps=6, scale_w=480)
            except Exception as e:  # noqa: BLE001
                log(f"part{part}: {path.name} unreadable ({e}); skipped")
                continue
            if len(frames):
                _score_frames(frames, {"clip": clip, "path": path, "grade": grade, "kind": kind},
                              t_in + lo, 1 / 6.0, cands)
    for name, clip, png in part_keyframes(ep):
        try:
            frames = read_frames(png, 0, 0, scale_w=480)
        except Exception as e:  # noqa: BLE001
            log(f"part{part}: keyframe {png.name} unreadable ({e}); skipped")
            continue
        if len(frames):
            _score_frames(frames[:1], {"clip": clip, "path": png, "grade": "full", "kind": "keyframe"},
                          0.0, 0.0, cands)
    if not cands:
        return None
    smax = max(c["sharp"] for c in cands)
    smin = min(c["sharp"] for c in cands)
    for c in cands:
        sn = (c["sharp"] - smin) / max(smax - smin, 1e-6)
        prompt = c["clip"].get("video_prompt", "").lower()
        prior = 0.12 if any(k in prompt for k in FACE_WORDS) else 0.0   # shot is about the face
        c["score"] = (0.3 * sn + 0.2 * c["mid"] + 0.5 * c["face"] + prior - c["flash"]
                      + SOURCE_BONUS[c["kind"]])
    best = max(cands, key=lambda c: c["score"])
    kinds = {k: sum(c["kind"] == k for c in cands) for k in SOURCE_BONUS}
    log(f"part{part}: {len(cands)} candidates {kinds}; best {best['clip']['id']} [{best['kind']}] "
        f"{best['path'].name} t={best['t']:.2f}s score={best['score']:.3f} (sharp={best['sharp']:.2f} "
        f"mid={best['mid']:.2f} face={best['face']:.2f} flash={best['flash']:.2f})")
    return best


# =========================================================================== thumbnail drawing
def font(kind, size):
    return ImageFont.truetype(FONTS[kind], int(size))


def cover(img: Image.Image, W, H, focus_x=0.5) -> Image.Image:
    s = max(W / img.width, H / img.height)
    im = img.resize((max(W, round(img.width * s)), max(H, round(img.height * s))), Image.LANCZOS)
    x = int(min(max(im.width * focus_x - W / 2, 0), im.width - W))
    y = (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


def gradient(W, H, stops, horizontal=False) -> Image.Image:
    """Black alpha gradient; stops = [(pos 0..1, alpha 0..255)] along y (or x)."""
    n = W if horizontal else H
    pos = np.linspace(0, 1, n)
    a = np.interp(pos, [p for p, _ in stops], [v for _, v in stops]).astype(np.uint8)
    a = np.tile(a[None, :], (H, 1)) if horizontal else np.tile(a[:, None], (1, W))
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    layer.putalpha(Image.fromarray(a))
    return layer


def fit_lines(text, kind, max_w, max_size, max_lines=2):
    """Largest font size where `text` wraps into <= max_lines lines that fit max_w."""
    words = text.split()
    for size in range(max_size, 20, -4):
        f = font(kind, size)
        for n in range(1, max_lines + 1):
            # balanced split into n lines (try every break position for n==2)
            options = [[" ".join(words)]] if n == 1 else [
                [" ".join(words[:k]), " ".join(words[k:])] for k in range(1, len(words))]
            ok = [o for o in options if all(f.getlength(l) <= max_w for l in o)]
            if ok:
                return f, min(ok, key=lambda o: max(f.getlength(l) for l in o))
    return font(kind, 24), [text]


def draw_shadowed_text(base: Image.Image, xy, text, fnt, fill, stroke, anchor="la"):
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + stroke * 0.6, xy[1] + stroke * 0.9), text, font=fnt,
                            fill=(0, 0, 0, 200), stroke_width=stroke, stroke_fill=(0, 0, 0, 200), anchor=anchor)
    base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(stroke * 0.8)))
    ImageDraw.Draw(base).text(xy, text, font=fnt, fill=fill, stroke_width=stroke,
                              stroke_fill=(8, 10, 18), anchor=anchor)


def draw_chip(base, x, y, text, fnt, fg, bg, pad=(22, 12), outline=None, ow=4, radius=10, anchor="l"):
    d = ImageDraw.Draw(base)
    l, t, r, b = d.textbbox((0, 0), text, font=fnt)
    w, h = r - l + pad[0] * 2, b - t + pad[1] * 2
    x -= {"c": w // 2, "r": w}.get(anchor, 0)
    d.rounded_rectangle((x, y, x + w, y + h), radius, fill=bg, outline=outline, width=ow if outline else 0)
    d.text((x + pad[0] - l, y + pad[1] - t), text, font=fnt, fill=fg)
    return x, y, w, h


def quest_chip(base, x, y, pct, scale, anchor="l"):
    """Small cyan HUD-style quest chip with a progress bar."""
    f = font("hud", 30 * scale)
    try:
        f.set_variation_by_name("Bold")
    except Exception:  # noqa: BLE001
        pass
    text = f"GET INTO YALE — {int(round(pct))}%"
    d = ImageDraw.Draw(base)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    px, py = int(20 * scale), int(12 * scale)
    bar_h, gap = int(8 * scale), int(9 * scale)
    w, h = r - l + 2 * px, b - t + 2 * py + bar_h + gap
    x -= {"c": w // 2, "r": w}.get(anchor, 0)
    glow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle((x, y, x + w, y + h), int(8 * scale), outline=CYAN + (220,),
                                           width=int(6 * scale))
    base.alpha_composite(glow.filter(ImageFilter.GaussianBlur(7 * scale)))
    d.rounded_rectangle((x, y, x + w, y + h), int(8 * scale), fill=PANEL + (225,), outline=CYAN,
                        width=max(2, int(3 * scale)))
    d.text((x + px - l, y + py - t), text, font=f, fill=CYAN)
    by = y + py + (b - t) + gap
    d.rounded_rectangle((x + px, by, x + w - px, by + bar_h), bar_h // 2, fill=(30, 70, 90))
    fill_w = int((w - 2 * px) * max(0.04, pct / 100))
    d.rounded_rectangle((x + px, by, x + px + fill_w, by + bar_h), bar_h // 2, fill=CYAN)
    return w, h


def hook_block(base, lines, fnt, x, y, stroke, anchor_x="l", line_gap=0.95):
    """Hook lines: last line gold, others white. Returns bottom y."""
    asc, desc = fnt.getmetrics()
    lh = int((asc + desc) * line_gap)
    for i, line in enumerate(lines):
        col = GOLD if i == len(lines) - 1 else WHITE
        anchor = {"c": "ma", "r": "ra"}.get(anchor_x, "la")
        draw_shadowed_text(base, (x, y + i * lh), line, fnt, col, stroke, anchor=anchor)
    return y + len(lines) * lh


def title_block(W, part, hook, pct, hook_w, hook_max, chip_fs, stroke, qscale, align, x, gaps):
    """Render chip + hook + quest chip on a transparent layer; returns the layer cropped to
    its content (with padding for glow/shadow) and the y offset of the content top."""
    pad = 40
    layer = Image.new("RGBA", (W, 2000), (0, 0, 0, 0))
    _, _, _, ch = draw_chip(layer, x, pad, f"PART {part}", font("caption", chip_fs), (12, 14, 24), GOLD,
                            pad=(int(chip_fs * 0.5), int(chip_fs * 0.2)), outline=WHITE,
                            ow=max(3, chip_fs // 12), radius=chip_fs // 4, anchor=align)
    fnt, lines = fit_lines(hook, "impact", hook_w, hook_max)
    bottom = hook_block(layer, lines, fnt, x, pad + ch + gaps[0], stroke, anchor_x=align)
    _, qh = quest_chip(layer, x, bottom + gaps[1], pct, qscale, anchor=align)
    return layer.crop((0, 0, W, bottom + gaps[1] + qh + pad)), pad


def grade_vf(grade):
    grades = getattr(RE, "GRADES", None) or GRADES_LOCAL
    return grades.get(grade, grades["full"]) + ",eq=contrast=1.04:saturation=1.12"


def make_thumbs(part: int, best) -> list[Path]:
    frame = read_frames(best["path"], 0, 0, at=best["t"], vf_extra=grade_vf(best["grade"]))[0]
    src = Image.fromarray(frame)
    ep = load_episode(part)
    pct = final_quest(ep)                                  # quest chip = part's final quest %
    hook = hook_for(ep, part)
    fx0, fy0, fx1, fy1 = best["fbox"]                      # face skin box, normalized
    face_cx = (fx0 + fx1) / 2
    outs = []

    # ---- vertical 1080x1920: crop centred on the face; title block goes in the larger free
    # band above the face skin (may overlap hair) or below the chin (kept above the Shorts UI
    # zone at the bottom).
    W, H = 1080, 1920
    im = cover(src, W, H, face_cx).filter(ImageFilter.UnsharpMask(3, 90, 2)).convert("RGBA")
    top_band = (130, int(fy0 * H) - 10)
    bot_band = (int(fy1 * H) + 30, int(H * 0.76))
    band = max(top_band, bot_band, key=lambda b: b[1] - b[0])
    for hook_max in range(230, 100, -15):
        blk, pad = title_block(W, part, hook, pct, W - 150, hook_max, 60, 13, 1.45, "c", W // 2, (26, 34))
        if blk.height - 2 * pad <= band[1] - band[0]:
            break
    y = band[0] - pad if band is top_band else max(band[0] - pad, band[1] - blk.height + pad)
    y0n, y1n = (y + pad) / H, (y + blk.height - pad) / H
    im.alpha_composite(gradient(W, H, sorted([(0, 0), (max(0.0, y0n - 0.1), 0), (y0n, 165), (y1n, 165),
                                              (min(1.0, y1n + 0.1), 0), (0.8, 0), (1, 110)])))
    im.alpha_composite(blk, (0, y))
    p = OUTPUT / f"part{part}_thumb_vertical.png"
    im.convert("RGB").save(p, optimize=True)
    outs.append(p)

    # ---- horizontal 1280x720: text stack on the side away from the face
    W, H = 1280, 720
    im = cover(src, W, H).filter(ImageFilter.UnsharpMask(2, 70, 2)).convert("RGBA")
    right = face_cx < 0.5
    stops = [(0, 225), (0.42, 160), (0.62, 0), (1, 0)]
    if right:
        stops = sorted((1 - p_, a) for p_, a in stops)
    im.alpha_composite(gradient(W, H, stops, horizontal=True))
    align, x = ("r", W - 56) if right else ("l", 56)
    blk, pad = title_block(W, part, hook, pct, 560, 150, 42, 10, 1.0, align, x, (18, 24))
    im.alpha_composite(blk, (0, max(-pad + 30, (H - blk.height) // 2)))
    p = OUTPUT / f"part{part}_thumb_horizontal.png"
    im.convert("RGB").save(p, optimize=True)
    outs.append(p)
    log(f"wrote {', '.join(o.name for o in outs)} (face box {best['fbox']})")
    return outs


# =========================================================================== posting kit
# Copy written against the config VO. Placeholders: {part} {total} {title} {quest} {next}
# (next episode's config title). `facts` = VO phrases the copy relies on; make_kit warns if the
# config VO stops containing one (=> the copy needs a rewrite).
KIT = {
    1: {
        "title": "{title}: homework vs. our family restaurant | Part {part}/{total}",
        "desc": "3:30 PM: calc homework in our restaurant's corner booth. Then the door chimes: "
                "table four wants menus, table six wants tea, and Friday at six is coming.",
        "tags": "#yale #studywithme #familyrestaurant #chineserestaurant #collegeadmissions "
                "#gamified #shorts",
        "pin": "Main quest: {quest}%. Calc set: 40%. And six o'clock just walked through the door... "
               "Part {npart}/{total} ({next}) is next. Where do YOU do homework?",
        "facts": ["three-thirty", "table four", "table six", "friday at six", "forty percent",
                  "boss wave"],
    },
    2: {
        "title": "{title} at my family's restaurant | Part {part}/{total}",
        "desc": "Friday, 6:05. Every table full, 12 open orders, my books stuck at the booth. "
                "A 10-second gap = problem #7 solved on the kitchen counter. Then a party of twelve.",
        "tags": "#yale #fridayrush #restaurantlife #chineserestaurant #studymotivation "
                "#collegeadmissions #shorts",
        "pin": "Problem #7: solved. Table nine: still waiting on their dumplings. Essay due in "
               "9 days... Part {npart}/{total} ({next}) is next.",
        "facts": ["six-oh-five", "twelve open orders", "problem seven", "ten seconds",
                  "party of twelve", "table nine", "nine days"],
    },
    3: {
        "title": "{title}: writing my Yale essay at 11 PM | Part {part}/{total}",
        "desc": "11 PM, doors locked, stamina at zero, a blank 650-word essay. Then Mom slid over "
                "dumplings and Dad said: write about this. Submitted Jan 1, 11:58 PM.",
        "tags": "#yale #collegeessay #commonapp #personalstatement #latenightstudy "
                "#familyrestaurant #collegeadmissions #shorts",
        "pin": "Application submitted. Quest progress: {quest}%. Now we wait... "
               "Part {npart}/{total} is {next}. Drop your guess: in or out?",
        "facts": ["eleven pm", "six hundred fifty words", "plate of dumplings", "write about this",
                  "january first", "eleven fifty-eight"],
    },
    4: {
        "title": "{title}: opening my Yale decision mid-rush | Part {part}/{total}",
        "desc": "March. Decisions drop at 7 PM on a Friday, mid-rush. Mom took my tray, Dad left "
                "the wok on, and the whole restaurant crowded around the booth.",
        "tags": "#yale #decisionday #collegedecision #collegeadmissions #familyreaction "
                "#chineserestaurant #shorts",
        "pin": "QUEST COMPLETE. From a corner booth to New Haven, and table nine finally got "
               "their dumplings. Thanks for following all {total} parts. What should the next quest be?",
        "facts": ["march", "seven pm", "tray right out of my hands", "turn off the wok",
                  "congratulations", "table nine", "new haven"],
    },
}


def kit_entry(n: int, total: int) -> dict:
    ep = load_episode(n)
    try:
        nxt = load_episode(n + 1).get("title", "") if n < total else ""
    except Exception:  # noqa: BLE001
        nxt = ""
    vals = {"part": n, "total": total, "npart": n + 1, "title": ep.get("title", ""),
            "quest": int(round(final_quest(ep))), "next": nxt}
    k = {key: (v.format(**vals) if isinstance(v, str) else v) for key, v in KIT[n].items()}
    assert len(k["title"]) < 70, (len(k["title"]), k["title"])
    ntags = len(k["tags"].split())
    assert 5 <= ntags <= 8, (ntags, k["tags"])
    vo = " ".join(c.get("voiceover", "") for c in ep["clips"]).lower()
    for f in k["facts"]:
        if f not in vo:
            log(f"part{n}: kit copy references '{f}' but the config VO no longer says it -> review KIT[{n}]")
    return k


def make_kit(parts) -> Path:
    series, total = series_info()
    out = [f"# {series} - Posting Kit", "",
           f"A {total}-part series. Post in order; every title carries \"Part N/{total}\".", ""]
    ready = STORY_READY.stat().st_mtime if STORY_READY.exists() else 0
    for n in parts:
        k = kit_entry(n, total)
        ep = load_episode(n)
        thumbs = [f"part{n}_thumb_vertical.png", f"part{n}_thumb_horizontal.png"]
        have = [t for t in thumbs if (OUTPUT / t).exists() and (OUTPUT / t).stat().st_mtime >= ready]
        bad = vo_problems(ep)
        srt = f"`output/part{n}.srt`" + (
            f" - **PROVISIONAL**: VO not final for {len(bad)} clip(s); re-run "
            "`make_extras.py --no-thumbs` after VO regeneration" if bad else "")
        out += [f"## Part {n}/{total} - {ep.get('title', '')}", "",
                f"**Title** ({len(k['title'])} chars): {k['title']}", "",
                f"**Description:** {k['desc']}", "",
                f"**Hashtags:** {k['tags']}", "",
                f"**Pinned comment:** {k['pin']}", "",
                f"**Cover hook:** {hook_for(ep, n)} (quest chip {int(round(final_quest(ep)))}%)", "",
                f"**Subtitles:** {srt}", "",
                "**Cover thumbnails:** " + (", ".join(f"`output/{t}`" for t in have) if have
                                             else "_not generated yet for the new story (run make_extras.py "
                                                  "without --no-thumbs once clips/keyframes exist)_"),
                ""]
    p = OUTPUT / "posting_kit.md"
    p.write_text("\n".join(out), encoding="utf-8")
    log(f"wrote {p.name}")
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--parts", type=int, nargs="+", default=[1, 2, 3, 4])
    ap.add_argument("--no-srt", action="store_true")
    ap.add_argument("--no-thumbs", action="store_true")
    ap.add_argument("--no-kit", action="store_true")
    a = ap.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    if RE is None:
        log(f"render_episode import failed ({_RE_ERR}); using local timeline/take logic")
    stale = {}
    for n in a.parts:
        if not a.no_srt:
            make_srt(n)
            if vo_problems(load_episode(n)):
                stale[n] = True
        if not a.no_thumbs:
            best = pick_frame(n)
            if best is None:
                log(f"part{n}: no usable clips or keyframes yet; skipping thumbnails")
                continue
            make_thumbs(n, best)
    if not a.no_kit:
        make_kit(a.parts)
    if stale:
        log(f"SRT for part(s) {sorted(stale)} used non-final VO -> re-run after VO regeneration: "
            f"python scripts/make_extras.py --parts {' '.join(map(str, sorted(stale)))} --no-thumbs")


if __name__ == "__main__":
    main()
