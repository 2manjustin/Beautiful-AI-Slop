#!/usr/bin/env python
"""Compositor for "Corner Booth to Yale".

Builds the episode timeline from config/partN.json, decodes the generated takes
through ffmpeg rawvideo pipes, grades/frames them, composites the code-rendered
game HUD + word-synced captions in numpy/Pillow, mixes VO/SFX/music with an
ffmpeg filter_complex and pipes everything to an H.264 encoder.

Usage:
    python scripts/render_episode.py --part 1 [--format horizontal|vertical|both] [--preview]
Output:
    output/part{N}_{format}.mp4
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import queue
import random
import re
import subprocess
import sys
import threading
import time
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (  # noqa: E402
    FFMPEG, FFPROBE, FONTS, FORMATS, FPS, OUTPUT, PALETTE, REFERENCE, ROOT, SFX, VOICEOVER,
    clip_sources, load_episode, parse_range, probe_duration,
)

REF_VIDEO = REFERENCE / "clip1_reference.mp4"
REF_CLEAN_END = 6.70      # the reference bakes in its own quest panel from ~6.75 s
VO_LEAD = 0.15            # VO starts this far into its segment
VO_TAIL = 0.35            # segment >= vo_duration + this
MIN_SPEED = 0.75          # slowest allowed slowdown before ping-pong
FAKE_WPS = 2.6            # words/sec for synthesized timings
MIN_PART_SEC = 1.5        # never cut between takes faster than this
END_FADE_FRAMES = 10      # video dips to black over the last frames
END_AUDIO_FADE = 1.2      # mix fades out over the last seconds
DEBUG = bool(os.environ.get("RENDER_DEBUG"))  # log placement alternatives

# Mix levels (audio QA): music bed static gain, extra ducking under VO and under music
# stings; per-effect SFX gains (sources are peak-normalised, -10..-18 LUFS; VO is ~-19.5).
BED_DB = -6.0
BED_DUCK_DB = -7.0
BED_STING_DUCK_DB = -10.0
SFX_DB = {
    "whoosh.wav": -13, "xp_pop.wav": -7, "backpack_thud.wav": -6, "laptop_startup.wav": -9,
    "inspiring_chime.wav": -10, "page_flip.wav": -8, "door_chime.wav": -10,
    "cash_register_ding.wav": -8, "level_up_cut_short.wav": -10, "boss_wave_music.wav": -5,
    "quest_complete_fanfare.wav": -6, "crowd_cheer.wav": -8, "heartbeat.wav": -5,
    "low_stamina_beep.wav": -10, "keyboard_typing.wav": -11, "mouse_click.wav": -8,
}
SFX_DEFAULT_DB = -8
MUSIC_STINGS = {"boss_wave_music.wav", "quest_complete_fanfare.wav"}

CYAN = PALETTE["hud_cyan"]
CYAN_DIM = PALETTE["hud_cyan_dim"]
PANEL = PALETTE["hud_panel"]
GOLD = PALETTE["gold"]
GREEN = PALETTE["stamina_green"]
RED = PALETTE["warn_red"]
WHITE = PALETTE["white"]
NAVY = PALETTE["navy"]


def log(msg: str) -> None:
    print(f"[render] {msg}", flush=True)


def warn(msg: str) -> None:
    print(f"[render][WARN] {msg}", file=sys.stderr, flush=True)


# --------------------------------------------------------------------------- easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_io(x):
    x = clamp(x)
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_in(x):
    x = clamp(x)
    return x ** 3


def ease_out_back(x, s=2.2):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def hash01(*vals) -> float:
    h = hashlib.md5(("|".join(map(str, vals))).encode()).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF


# --------------------------------------------------------------------------- timeline
@dataclass
class Part:
    kind: str                 # "take" | "kenburns"
    path: Path
    t_in: float
    length: float
    n_frames: int
    grade: str = "full"       # "full" | "ref"
    kb: dict | None = None
    label: str = ""
    an: dict | None = None    # take analysis (see analyze_take)
    focus_expr: str | None = None  # vertical crop centre (fraction of iw) as an ffmpeg expr of t


@dataclass
class Segment:
    clip: dict
    index: int
    f0: int
    nf: int
    vo_mp3: Path | None
    vo_dur: float
    words: list               # [{"text", "start", "end"}] absolute seconds
    parts: list = field(default_factory=list)

    @property
    def start(self):
        return self.f0 / FPS

    @property
    def dur(self):
        return self.nf / FPS

    @property
    def end(self):
        return (self.f0 + self.nf) / FPS


def load_vo(clip: dict):
    cid = clip["id"]
    mp3 = VOICEOVER / f"{cid}.mp3"
    js = VOICEOVER / f"{cid}.json"
    data = None
    if js.exists():
        try:
            data = json.loads(js.read_text(encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            warn(f"{cid}: bad VO json ({e})")
    if data and data.get("words"):
        dur = float(data.get("duration") or 0) or (probe_duration(mp3) if mp3.exists() else 0)
        words = [{"text": w["text"], "start": float(w["start"]), "end": float(w["end"])}
                 for w in data["words"]]
        return (mp3 if mp3.exists() else None), dur, words
    # synthesize timings from the manifest text
    toks = clip.get("voiceover", "").split()
    if mp3.exists():
        dur = probe_duration(mp3)
        warn(f"{cid}: VO json missing; spreading words evenly over mp3")
    else:
        dur = len(toks) / FAKE_WPS
        warn(f"{cid}: VO missing; using fake timings + silence")
    slot = dur / max(1, len(toks))
    words = [{"text": t, "start": i * slot, "end": i * slot + slot * 0.9} for i, t in enumerate(toks)]
    return (mp3 if mp3.exists() else None), dur, words


def take_list(clip: dict):
    """[(path, t_in, length, grade)] for a clip."""
    src = clip.get("source")
    if src:
        p = (ROOT / src["path"]).resolve()
        try:
            full = probe_duration(p)
        except Exception as e:  # noqa: BLE001
            warn(f"{clip['id']}: source {p} unreadable ({e})")
            return []
        a, b = (src.get("trim") or [0.0, full])[:2]
        b = min(b, full)
        if p == REF_VIDEO.resolve() and b > REF_CLEAN_END:
            log(f"{clip['id']}: clamping reference trim end {b:.2f}->{REF_CLEAN_END} (baked-in HUD after that)")
            b = REF_CLEAN_END
        return [(p, a, b - a, "ref" if p == REF_VIDEO.resolve() else "full")]
    takes = []
    for p in clip_sources(clip["id"]):
        try:
            d = probe_duration(p)
            if d > 0.3:
                takes.append((p, 0.0, d, "full"))
        except Exception as e:  # noqa: BLE001
            warn(f"{clip['id']}: take {p.name} unreadable ({e}); skipped")
    return takes


def kb_params(cid: str) -> dict:
    rng = random.Random(int(hashlib.md5(cid.encode()).hexdigest()[:8], 16))
    return {
        "cx": rng.uniform(0.32, 0.68), "cy": rng.uniform(0.38, 0.55),
        "z0": rng.uniform(1.0, 1.08), "dz": rng.uniform(0.12, 0.22),
        "dx": rng.uniform(-0.05, 0.05), "dy": rng.uniform(-0.03, 0.03),
        "t_off": rng.uniform(0.0, 3.0),
    }


def build_timeline(ep: dict) -> list[Segment]:
    segs = []
    t = 0.0
    f_cursor = 0
    for i, clip in enumerate(ep["clips"]):
        a, b = parse_range(clip["time_range"])
        mp3, vo_dur, words = load_vo(clip)
        dur = max(b - a, vo_dur + VO_TAIL)
        t += dur
        f_end = int(round(t * FPS))
        seg = Segment(clip, i, f_cursor, f_end - f_cursor, mp3, vo_dur, [])
        base = seg.start + VO_LEAD
        seg.words = [{"text": w["text"], "start": base + w["start"], "end": base + w["end"]} for w in words]
        takes = take_list(clip)
        if not takes:
            warn(f"{clip['id']}: no takes yet -> Ken Burns fallback on reference")
            seg.parts = [Part("kenburns", REF_VIDEO, 0.0, REF_CLEAN_END, seg.nf, "ref",
                              kb_params(clip["id"]), f"{clip['id']}:kenburns")]
        else:
            n = max(1, min(len(takes), seg.nf // int(MIN_PART_SEC * FPS)))
            bounds = [int(round(j * seg.nf / n)) for j in range(n + 1)]
            for j in range(n):
                p, tin, ln, gr = takes[j]
                seg.parts.append(Part("take", p, tin, ln, bounds[j + 1] - bounds[j], gr,
                                      None, f"{clip['id']}:{p.name}"))
        segs.append(seg)
        f_cursor = f_end
    return segs


# --------------------------------------------------------------------------- shot analysis
# Low-res colour analysis of every take so the HUD/captions can dodge the hero prop
# (the navy pennant) and the character's face, and the vertical crop can follow the head.
AN_W, AN_H = 256, 144     # analysis resolution (16:9 source, before framing)
CELL = 4                  # mask cells are CELL x CELL analysis pixels -> 64 x 36 grid


def _chan(a):
    return (a[..., 0].astype(np.int16), a[..., 1].astype(np.int16), a[..., 2].astype(np.int16))


def navy_mask(a: np.ndarray) -> np.ndarray:
    """Pixels of the navy wall pennant: dark, blue-dominant, but not the royal-blue jacket
    (whose green channel sits well above red)."""
    r, g, b = _chan(a)
    mx = np.maximum(np.maximum(r, g), b)
    return (b - r >= 10) & (b - g >= 10) & (g - r <= 9) & (mx < 135) & (b >= 38)


def skin_mask(a: np.ndarray) -> np.ndarray:
    r, g, b = _chan(a)
    return ((r > 150) & (r - g > 14) & (r - g < 72) & (g - b > 14) & (g - b < 75)
            & ((r - b) * 100 < 52 * r))


def hair_mask(a: np.ndarray) -> np.ndarray:
    r, g, b = _chan(a)
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    return (mx < 72) & (mx - mn < 26) & (b <= r + 4)


def _cells(m: np.ndarray, frac=0.4) -> np.ndarray:
    h, w = m.shape
    c = m[:h // CELL * CELL, :w // CELL * CELL].reshape(h // CELL, CELL, w // CELL, CELL).mean((1, 3))
    return c > frac


def _shift_or(m: np.ndarray, k: int, down: bool) -> np.ndarray:
    """OR of m shifted 1..k rows (down=True: looks at cells above)."""
    out = np.zeros_like(m)
    for s in range(1, k + 1):
        if down:
            out[s:] |= m[:-s]
        else:
            out[:-s] |= m[s:]
    return out


def head_cells(a: np.ndarray):
    """(face, head) cell masks: skin with dark hair just above it (face), plus that hair (head)."""
    hair, skin = _cells(hair_mask(a), 0.45), _cells(skin_mask(a), 0.4)
    k = max(2, hair.shape[0] // 4)
    face = skin & _shift_or(hair, k, down=True)
    head = face | (hair & _shift_or(face, k, down=False))
    # drop specks: keep cells with at least 2 head neighbours
    n = np.zeros(head.shape, np.int8)
    p = np.pad(head, 1)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dy or dx:
                n += p[1 + dy:1 + dy + head.shape[0], 1 + dx:1 + dx + head.shape[1]]
    head &= n >= 2
    return head & skin, head


def navy_cells(a: np.ndarray) -> np.ndarray:
    return _cells(navy_mask(a), 0.35)


def _grow_head(h: np.ndarray) -> np.ndarray:
    """Pad the detected head: hair tufts above (2 cells), a cell to each side and below."""
    out = h | _shift_or(h, 1, down=True) | _shift_or(h, 2, down=False)
    out[:, 1:] |= out[:, :-1].copy()
    out[:, :-1] |= out[:, 1:].copy()
    return out


def part_timing(p: Part, n_out: int):
    """(speed, frames available before ping-pong, seconds to decode) for a take."""
    D = n_out / FPS
    L = p.length
    if L >= D:
        return 1.0, n_out, min(L, D + 0.5)
    v = max(MIN_SPEED, L / D)
    return v, max(1, int(math.floor(L / v * FPS + 1e-6))), L


def probe_wh(path: Path):
    try:
        out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=width,height", "-of", "csv=p=0", str(path)],
                             capture_output=True, text=True).stdout.strip().split(",")
        return int(out[0]), int(out[1])
    except Exception:  # noqa: BLE001
        return 1280, 720


def analyze_take(p: Part, n_out: int) -> dict | None:
    """Decode the take at analysis resolution with the exact timing PartProvider uses and
    return per-decoded-frame face / head / pennant cell masks plus hard-cut shot boundaries."""
    if p.kind != "take":
        return None
    v, n_avail, tlen = part_timing(p, n_out)
    chain = f"setpts=(PTS-STARTPTS)/{v:.5f},fps={FPS},scale={AN_W}:{AN_H}:flags=area,format=rgb24"
    r = subprocess.run([FFMPEG, "-v", "error", "-nostdin", "-ss", f"{p.t_in:.3f}", "-t", f"{tlen:.3f}",
                        "-i", str(p.path), "-an", "-sn", "-vf", chain, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    fsz = AN_W * AN_H * 3
    n = len(r.stdout) // fsz
    if n == 0:
        return None
    fr = np.frombuffer(r.stdout[:n * fsz], np.uint8).reshape(n, AN_H, AN_W, 3)
    fh = [head_cells(f) for f in fr]
    face = np.stack([x[0] for x in fh])
    head = np.stack([_grow_head(x[1]) for x in fh])
    navy = np.stack([navy_cells(f) for f in fr])
    small = fr.reshape(n, AN_H // 8, 8, AN_W // 8, 8, 3).astype(np.float32).mean((2, 4, 5))
    d = np.abs(np.diff(small, axis=0)).mean((1, 2)) if n > 1 else np.zeros(0)
    med = float(np.median(d)) if len(d) else 0.0
    cuts = [i + 1 for i, x in enumerate(d) if x > max(12.0, 4 * med)]
    bounds = [0] + cuts + [n]
    shots = [(a, b) for a, b in zip(bounds[:-1], bounds[1:]) if b > a]
    shot_of = np.zeros(n, np.int32)
    for si, (a, b) in enumerate(shots):
        shot_of[a:b] = si
    sw, sh = probe_wh(p.path)
    idx = [min(j, n - 1) for j in frame_map(n_avail, n_out)]
    return {"face": face, "head": head, "navy": navy, "shots": shots, "shot_of": shot_of, "n": n,
            "aspect": sw / sh, "idx": idx, "v": v}


def focus_track(an: dict, base: float):
    """Vertical crop centre per decoded frame. The head is kept at least 12% of the crop
    width from either edge; inside that range the crop slides to show as much of the pennant
    as possible (ties -> the configured vertical_focus_x). Smoothed within a shot, cut on cuts."""
    cw = min(1.0, (9 / 16) / an["aspect"])
    head, n = an["head"], an["n"]
    G = head.shape[2]
    m = 0.12 * cw
    prof = np.zeros((n, G))   # pennant column profile per shot (wall height only)
    for a, b in an["shots"]:
        prof[a:b] = an["navy"][a:b, :an["navy"].shape[1] * 7 // 10].sum((0, 1))
    tgt = np.full(n, np.nan)
    for j in range(n):
        c = head[j].sum(0)
        if c.sum() < 4:
            continue
        # columns of the dominant blob (runs of non-empty columns, gaps of 1 allowed)
        runs, s, e, gap = [], None, 0, 0
        for x in range(G + 1):
            if x < G and c[x] > 0:
                if s is None:
                    s = x
                gap, e = 0, x
            elif s is not None:
                gap += 1
                if gap > 1 or x == G:
                    runs.append((int(c[s:e + 1].sum()), s, e))
                    s = None
        _, s, e = max(runs)
        hx0, hx1 = s / G, (e + 1) / G
        if hx1 - hx0 + 2 * m > cw:
            tgt[j] = (hx0 + hx1) / 2
            continue
        lo, hi = max(cw / 2, hx1 - cw / 2 + m), min(1 - cw / 2, hx0 + cw / 2 - m)
        f = min(max(base, lo), hi)
        if hi > lo and prof[j].sum() > 0:
            cands = np.linspace(lo, hi, 13)
            cs = np.cumsum(np.concatenate([[0.0], prof[j]]))
            vis = np.array([cs[min(G, int(round((x + cw / 2) * G)))] - cs[max(0, int(round((x - cw / 2) * G)))]
                            for x in cands])
            if vis.max() > 0:
                good = cands[vis >= vis.max() * 0.97]
                f = float(good[np.argmin(np.abs(good - base))])
        tgt[j] = f
    path = np.full(n, float(base))
    for a, b in an["shots"]:
        seg = tgt[a:b]
        ok = ~np.isnan(seg)
        if ok.sum() < max(2, (b - a) // 6):
            continue  # nothing reliable in this shot: keep the configured focus
        xs = np.arange(a, b)
        vals = np.interp(xs, xs[ok], seg[ok])
        k = min(31, ((b - a) // 2) * 2 - 1)
        if k >= 3:
            vals = np.convolve(np.pad(vals, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
        path[a:b] = vals
    return np.clip(path, cw / 2, 1 - cw / 2), cw


def focus_expr(path: np.ndarray, shots) -> str:
    """Piecewise-linear ffmpeg expression of t (= decoded frame / FPS) for the crop centre."""
    pts = []  # (j, x, shot_id)
    for si, (a, b) in enumerate(shots):
        js = list(range(a, b, 10))
        if js[-1] != b - 1:
            js.append(b - 1)
        sp = [(j, float(path[j]), si) for j in js]
        keep = [sp[0]]  # drop points that linear interpolation reproduces
        for i in range(1, len(sp) - 1):
            j0, x0, _ = keep[-1]
            j1, x1, _ = sp[i]
            j2, x2, _ = sp[i + 1]
            if abs(x0 + (x2 - x0) * (j1 - j0) / (j2 - j0) - x1) > 0.003:
                keep.append(sp[i])
        if len(sp) > 1:
            keep.append(sp[-1])
        pts.extend(keep)
    expr = f"{pts[-1][1]:.4f}"
    for (j0, x0, s0), (j1, x1, s1) in reversed(list(zip(pts[:-1], pts[1:]))):
        t0, t1 = j0 / FPS, j1 / FPS
        if s0 == s1 and abs(x1 - x0) > 1e-4:
            seg = f"({x0:.4f}+{x1 - x0:.4f}*(t-{t0:.4f})/{t1 - t0:.4f})"
        else:
            seg = f"{x0:.4f}"
        expr = f"if(lt(t,{t1:.4f}),{seg},{expr})"
    return expr


class Scene:
    """Per output frame: which analysed take frame is on screen (and where the vertical crop
    sits), so overlay positions can be scored by how much face / pennant they would hide."""

    def __init__(self, fmt, W, H, total_frames):
        self.vert = fmt == "vertical"
        self.W, self.H = W, H
        self.frames = [None] * total_frames

    def add_part(self, g0, part: Part, path=None, cw=1.0):
        an = part.an
        if an is None:
            return
        for kk, j in enumerate(an["idx"]):
            if g0 + kk < len(self.frames):
                self.frames[g0 + kk] = (an, j, float(path[j]) if path is not None else 0.5, cw)

    def blocks(self, g0, g1, min_len):
        """Split [g0, g1) at hard cuts inside the analysed takes; runs shorter than min_len
        are merged into a neighbour so the HUD never hops for a flash of a shot."""
        keys = []
        for g in range(g0, g1):
            info = self.frames[g] if g < len(self.frames) else None
            keys.append(None if info is None else (id(info[0]), int(info[0]["shot_of"][info[1]])))
        runs = []
        for i, k in enumerate(keys):
            if runs and runs[-1][2] == k:
                runs[-1][1] = g0 + i + 1
            else:
                runs.append([g0 + i, g0 + i + 1, k])
        out = []
        for a, b, _ in runs:
            if out and (b - a < min_len or out[-1][1] - out[-1][0] < min_len):
                out[-1][1] = b
            else:
                out.append([a, b])
        if len(out) > 1 and out[-1][1] - out[-1][0] < min_len:
            out[-2][1] = out.pop()[1]
        return [tuple(x) for x in out]

    def hidden(self, rect, g0, g1, step=2):
        """Mean fraction of the visible face / head / pennant cells covered by rect over
        [g0, g1) -> (face, head, pennant)."""
        x0, y0, x1, y1 = rect
        fs, hs, ns = [], [], []
        for g in range(max(0, int(g0)), min(len(self.frames), int(g1)), step):
            info = self.frames[g]
            if info is None:
                continue
            an, j, fx, cw = info
            for key, acc in (("face", fs), ("head", hs), ("navy", ns)):
                m = an[key][j]
                R, C = m.shape
                if self.vert:
                    off, scx = (fx - cw / 2) * C, cw * C / self.W
                    vc0, vc1 = max(0, int(math.floor(off))), min(C, int(math.ceil(off + cw * C)))
                else:
                    off, scx, vc0, vc1 = 0.0, C / self.W, 0, C
                tot = m[:, vc0:vc1].sum()
                if tot < 3:
                    acc.append(0.0)
                    continue
                c0 = max(vc0, int(math.floor(off + x0 * scx)))
                c1 = min(vc1, int(math.ceil(off + x1 * scx)))
                r0 = max(0, int(math.floor(y0 * R / self.H)))
                r1 = min(R, int(math.ceil(y1 * R / self.H)))
                inside = m[r0:r1, c0:c1].sum() if (c1 > c0 and r1 > r0) else 0
                acc.append(inside / tot)
        return tuple(float(np.mean(a)) if a else 0.0 for a in (fs, hs, ns))


def overlap_frac(r, q):
    """Fraction of rect r's area that rect q covers."""
    ix = max(0, min(r[2], q[2]) - max(r[0], q[0]))
    iy = max(0, min(r[3], q[3]) - max(r[1], q[1]))
    return ix * iy / max(1.0, (r[2] - r[0]) * (r[3] - r[1]))


# --------------------------------------------------------------------------- HUD state
class Anim:
    def __init__(self, v0: float):
        self.v0 = v0
        self.final = v0
        self.keys = []  # (t0, a, b, dur)

    def to(self, t0, target, dur=1.1):
        if target is None or abs(target - self.final) < 1e-6:
            return
        self.keys.append((t0, self.final, float(target), dur))
        self.final = float(target)

    def __call__(self, t):
        v = self.v0
        for t0, a, b, d in self.keys:
            if t < t0:
                return v
            if t < t0 + d:
                return a + (b - a) * ease_io((t - t0) / d)
            v = b
        return v

    def active(self, t, extra=0.0):
        """Progress of a running transition (0..1) or None."""
        for t0, a, b, d in self.keys:
            if t0 <= t < t0 + d + extra:
                return (t - t0) / d
        return None


def episode_final_state(part: int):
    """(quest%, stamina%) at the end of an episode, for continuity into the next."""
    q, s = 0.0, 100.0
    try:
        ep = load_episode(part)
    except Exception:  # noqa: BLE001
        return q, s
    for c in ep["clips"]:
        h = c.get("hud", {})
        q = h.get("quest_percent", q)
        s = h.get("stamina_percent", s)
    return float(q), float(s)


@dataclass
class HudState:
    quest_text: list         # [(t, text)]
    quest: Anim
    stamina: Anim
    warn_spans: list         # [(t0, t1)]
    popups: list             # [(t, text)]
    alerts: list             # [(t, text, hold_seconds)]
    chunks: list             # caption chunks
    title: str
    part: int
    total: float

    def text_at(self, t):
        txt = self.quest_text[0][1]
        for t0, s in self.quest_text:
            if t >= t0:
                txt = s
        return txt

    def low(self, t):
        if any(a <= t < b for a, b in self.warn_spans):
            return True
        return self.stamina(t) < 25


CLEAN_RE = re.compile(r"^[\"'“‘(]+|[\"'”’),.;:…]+$")


def clean_word(w: str) -> str:
    w = w.strip().upper()
    w = w.replace("—", "").replace("–", "")
    prev = None
    while prev != w:
        prev = w
        w = CLEAN_RE.sub("", w)
        w = w.rstrip(".")
    return w


def build_chunks(segs, measure, maxw):
    chunks = []
    for seg in segs:
        cur = []
        items = []
        for w in seg.words:
            txt = clean_word(w["text"])
            if not txt:
                continue
            items.append({"t": txt, "raw": w["text"], "start": w["start"], "end": w["end"]})
        # 1) phrases: break on punctuation / pauses
        phrases = []
        for w in items:
            if cur:
                prev = cur[-1]
                if prev["raw"].rstrip()[-1:] in ".?!,;:…—" or w["start"] - prev["end"] > 0.45:
                    phrases.append(cur)
                    cur = []
            cur.append(w)
        if cur:
            phrases.append(cur)
        # 2) split each phrase into evenly sized chunks of <=4 words that fit the width
        groups = []
        for ph in phrases:
            n = math.ceil(len(ph) / 4)
            while True:
                b = [int(round(i * len(ph) / n)) for i in range(n + 1)]
                parts = [ph[b[i]:b[i + 1]] for i in range(n)]
                if n >= len(ph) or all(measure([x["t"] for x in p]) <= maxw for p in parts):
                    break
                n += 1
            groups.extend(parts)
        for gi, g in enumerate(groups):
            t0 = g[0]["start"] - 0.06
            if gi + 1 < len(groups) and groups[gi + 1][0]["start"] - g[-1]["end"] < 0.7:
                t1 = groups[gi + 1][0]["start"] - 0.06
            else:
                t1 = min(g[-1]["end"] + 0.4, seg.end)
            chunks.append({"words": [x["t"] for x in g], "starts": [x["start"] for x in g],
                           "t0": t0, "t1": t1, "key": f"{seg.clip['id']}#{gi}"})
    return chunks


def build_state(ep, segs, part, measure, maxw) -> HudState:
    q_prev, s_prev = episode_final_state(part - 1) if part > 1 else (0.0, 100.0)
    quest = Anim(q_prev)
    stamina = Anim(s_prev)
    qtext = [(0.0, "MAIN QUEST: GET INTO YALE")]
    warn_spans, popups, alerts = [], [], []
    for seg in segs:
        h = seg.clip.get("hud", {})
        st = seg.start
        if h.get("quest_text"):
            if seg.index == 0:
                qtext = [(0.0, h["quest_text"])]
            else:
                qtext.append((st, h["quest_text"]))
        popup_t = st + float(h.get("popup_at", 0.5)) if h.get("popup") else None
        alert_t = st + float(h.get("alert_at", 0.5)) if h.get("alert_banner") else None
        if seg.index == 0:
            qt = st + 0.75
            stt = st + 0.75
        else:
            qt = popup_t if popup_t is not None else (alert_t if alert_t is not None else st + 0.5)
            stt = popup_t if (popup_t is not None and "HP" in h.get("popup", "").upper()) else st + 0.4
        if "quest_percent" in h:
            quest.to(qt, h["quest_percent"], 1.2)
        if "stamina_percent" in h:
            stamina.to(stt, h["stamina_percent"], 0.9)
        if h.get("stamina_warning"):
            warn_spans.append((stt, seg.end))
        if popup_t is not None:
            popups.append((popup_t, h["popup"]))
        if alert_t is not None:
            # an alert in the final segment is the cliffhanger: it holds to the last frame
            # instead of flying out and leaving seconds of dead air
            hold = (segs[-1].end - alert_t + 1.0) if seg is segs[-1] else 2.5
            alerts.append((alert_t, h["alert_banner"], hold))
    total = segs[-1].end
    return HudState(qtext, quest, stamina, warn_spans, popups, alerts,
                    build_chunks(segs, measure, maxw), ep.get("title", ""), part, total)


# --------------------------------------------------------------------------- drawing helpers
@lru_cache(maxsize=None)
def font(kind: str, size: int, weight: str | None = None):
    f = ImageFont.truetype(FONTS[kind], max(6, int(size)))
    if weight:
        try:
            f.set_variation_by_name(weight)
        except Exception:  # noqa: BLE001
            pass
    return f


def blend(dst, src, x, y, op=1.0, yclip=None):
    """Alpha-blend straight RGBA uint8 `src` onto RGB uint8 `dst` at (x, y)."""
    if op <= 0.004:
        return
    H, W = dst.shape[:2]
    h, w = src.shape[:2]
    x, y = int(x), int(y)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if yclip:
        y0, y1 = max(y0, int(yclip[0])), min(y1, int(yclip[1]))
    if x1 <= x0 or y1 <= y0:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3].astype(np.uint16)
    if op < 0.999:
        a = (a * int(op * 256)) >> 8
    a = a[..., None]
    d = dst[y0:y1, x0:x1]
    d[...] = ((s[..., :3].astype(np.uint16) * a + d.astype(np.uint16) * (255 - a) + 127) // 255).astype(np.uint8)


def notch_poly(x0, y0, x1, y1, cb, cs):
    return [(x0 + cb, y0), (x1 - cs, y0), (x1, y0 + cs), (x1, y1 - cb),
            (x1 - cb, y1), (x0 + cs, y1), (x0, y1 - cs), (x0, y0 + cb)]


def glow_layer(mask: Image.Image, color, radius, strength=1.0) -> Image.Image:
    g = mask.filter(ImageFilter.GaussianBlur(max(1, radius)))
    a = np.clip(np.asarray(g).astype(np.float32) * strength, 0, 255).astype(np.uint8)
    arr = np.zeros(a.shape + (4,), np.uint8)
    arr[..., :3] = color
    arr[..., 3] = a
    return Image.fromarray(arr, "RGBA")


def text_glow(img: Image.Image, xy, text, fnt, fill, glow, radius, anchor="la", strength=1.3,
              stroke=0, stroke_fill=None):
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=fnt, fill=255, anchor=anchor, stroke_width=stroke + 1)
    img.alpha_composite(glow_layer(mask, glow, radius, strength))
    ImageDraw.Draw(img).text(xy, text, font=fnt, fill=fill, anchor=anchor,
                             stroke_width=stroke, stroke_fill=stroke_fill)


def holo_shell(w, h, k, accent=CYAN, notch=22, fill=PANEL, fill_alpha=125, glow_r=9,
               ticks=True, seed="p"):
    """Reference-style hologram panel: notched corners, double outline, glow, scanlines.
    Returns (PIL RGBA image, margin)."""
    S = lambda v: max(1, int(round(v * k)))  # noqa: E731
    m = S(glow_r * 3 + 14)
    W2, H2 = w + 2 * m, h + 2 * m
    x0, y0, x1, y1 = m, m, m + w - 1, m + h - 1
    cb, cs = S(notch), S(notch * 0.45)
    poly = notch_poly(x0, y0, x1, y1, cb, cs)
    # fill with vertical gradient + scanlines
    fm = Image.new("L", (W2, H2), 0)
    ImageDraw.Draw(fm).polygon(poly, fill=255)
    fma = np.asarray(fm).astype(np.float32) / 255
    rows = np.arange(H2, dtype=np.float32)[:, None]
    grad = 1.05 - 0.25 * np.clip((rows - y0) / max(1, h), 0, 1)
    scan = np.where(((rows.astype(int) // S(3)) % 2) == 0, 1.0, 0.78)
    fa = np.clip(fma * fill_alpha * grad * scan, 0, 255).astype(np.uint8)
    farr = np.zeros((H2, W2, 4), np.uint8)
    farr[..., 0] = fill[0]
    farr[..., 1] = fill[1]
    farr[..., 2] = fill[2]
    farr[..., 3] = fa
    # outer glow
    gm = Image.new("L", (W2, H2), 0)
    ImageDraw.Draw(gm).line(poly + [poly[0]], fill=255, width=S(7), joint="curve")
    img = glow_layer(gm, accent, S(glow_r), 1.25)
    img.alpha_composite(Image.fromarray(farr, "RGBA"))
    d = ImageDraw.Draw(img)
    # double outline: saturated rim with a near-white hot core, like the reference panel
    core = tuple(int(c + (255 - c) * 0.55) for c in accent)
    d.line(poly + [poly[0]], fill=accent + (255,), width=S(5), joint="curve")
    d.line(poly + [poly[0]], fill=core + (255,), width=max(1, S(2)), joint="curve")
    ins = S(8)
    ipoly = notch_poly(x0 + ins, y0 + ins, x1 - ins, y1 - ins, max(1, cb - ins // 2), max(1, cs - ins // 2))
    d.line(ipoly + [ipoly[0]], fill=accent + (190,), width=max(1, S(1.5)), joint="curve")
    # highlight corner brackets (brighter)
    hl = tuple(min(255, c + 60) for c in accent) + (255,)
    L = S(26)
    d.line([(x1 - L, y1), (x1 - cb, y1)], fill=hl, width=S(4))
    d.line([(x0 + cb, y0), (x0 + cb + L, y0)], fill=hl, width=S(4))
    if ticks:
        rnd = random.Random(seed)
        tw, th = S(15), S(4)
        for i in range(3):  # dashes above top edge
            tx = x0 + int(w * 0.60) + i * S(21)
            d.rectangle([tx, y0 - S(9), tx + tw, y0 - S(9) + th], fill=accent + (220,))
        for i in range(2):  # dashes below bottom edge
            tx = x0 + int(w * 0.38) + i * S(21)
            d.rectangle([tx, y1 + S(6), tx + tw, y1 + S(6) + th], fill=accent + (200,))
        sq = S(5)
        for cx, cy in ((x1 - S(44), y0 + S(14)), (x0 + S(16), y1 - S(28)), (x1 - S(30), y1 - S(40))):
            for gy in range(2):
                for gx in range(3):
                    if rnd.random() < 0.75:
                        a = rnd.randint(90, 230)
                        px, py = cx + gx * (sq + S(3)), cy + gy * (sq + S(3))
                        d.rectangle([px, py, px + sq, py + sq], fill=accent + (a,))
    return img, m


def to_np(img: Image.Image):
    return np.ascontiguousarray(np.asarray(img.convert("RGBA")))


# --------------------------------------------------------------------------- HUD renderer
class Hud:
    def __init__(self, fmt: str, W: int, H: int, k: float, state: HudState):
        self.fmt, self.W, self.H, self.k, self.st = fmt, W, H, k, state
        self.vert = fmt == "vertical"
        S = self.S
        if self.vert:
            self.quest_box = (S(130), S(150), S(820), S(300))   # x, y, size resolved in layout()
            self.stam_box = (S(130), S(472), S(500), S(90))     # stacked under the quest panel
            self.popup_c = (S(540), S(1080))
            self.alert_cy, self.alert_h = S(1140), S(176)
            self.cap_y, self.cap_fs, self.cap_stroke = S(1344), S(86), S(10)
            self.title_anchor = ("center", S(540), S(1112))
            self.q_fonts = (S(40), S(64), S(34), S(40))   # header, body, pad, bar height
        else:
            self.quest_box = (S(1222), S(40), S(640), S(280))
            self.stam_box = (S(56), S(48), S(460), S(84))
            self.popup_c = (S(1390), S(560))
            self.alert_cy, self.alert_h = S(715), S(156)
            self.cap_y, self.cap_fs, self.cap_stroke = S(862), S(76), S(9)
            self.title_anchor = ("left", S(56), S(156))
            self.q_fonts = (S(34), S(56), S(30), S(36))
        self.qm = None
        self.quest_pl = []        # [(t_from, x, y)]
        self.cap_pos = {}         # chunk key -> (cx, cy)
        self.alert_cys = []       # per alert
        self.popup_cs = []        # per popup
        self._cache = {}
        self._vig = None

    def S(self, v):
        return max(1, int(round(v * self.k)))

    # ---- layout: score candidate positions against the analysed footage
    def quest_metrics(self):
        """Size the quest panel from its text (type sized like the reference panel)."""
        S, W = self.S, self.W
        fh, fb, pad, bar_h = self.q_fonts
        bodies = [((s.partition(":")[2] or s).strip()) for _, s in self.st.quest_text]
        fnt = font("hud", fb, "Bold")
        tw = max([fnt.getlength(f"{b} —") for b in bodies] + [fnt.getlength("— 100% COMPLETE")])
        maxw = int(W * (0.86 if self.vert else 0.40))
        if tw + 2 * pad > maxw:  # long quest names: shrink the type, not the frame
            sc = (maxw - 2 * pad) / tw
            fb, fh = max(S(24), int(fb * sc)), max(S(20), int(fh * sc))
            tw = maxw - 2 * pad
        w = int(max(tw + 2 * pad + S(24), S(560) if self.vert else S(520)))
        y_head = int(pad * 0.55)
        y_sep = y_head + int(fh * 1.12) + S(6)
        y_b1 = y_sep + S(10)
        y_b2 = y_b1 + int(fb * 1.06)
        y_bar = y_b2 + int(fb * 1.12) + S(8)
        h = y_bar + bar_h + int(pad * 0.85)
        return {"fh": fh, "fb": fb, "pad": pad, "bar_h": bar_h, "w": w, "h": h,
                "y_head": y_head, "y_sep": y_sep, "y_b1": y_b1, "y_b2": y_b2, "y_bar": y_bar}

    def layout(self, scene: "Scene", segs):
        """Place quest panel (per shot), alerts, captions (per chunk) and popups where they
        hide the least face / pennant, with penalties for leaving the home spots and
        hysteresis so nothing hops around without a real gain."""
        S, W, H = self.S, self.W, self.H
        self.qm = self.quest_metrics()
        qw, qh = self.qm["w"], self.qm["h"]
        sx, sy, sw, sh = self.stam_box
        if self.vert:
            gap = S(22)
            y = S(150)
            xc = (W - qw) // 2
            cands = [((xc, y), 0.0)] + [((x, y), 0.08 * abs(x - xc) / max(1, xc - S(36)))
                                        for x in range(S(36), W - S(36) - qw + 1, S(18)) if x != xc]

            def qrect(xy):
                return (xy[0], xy[1], xy[0] + max(qw, sw), xy[1] + qh + gap + sh)
        else:
            xr, xl = W - S(48) - qw, sx + sw + S(40)
            cands = [((x, S(40)), 0.14 * (xr - x) / max(1, xr - xl)) for x in range(xr, xl - 1, -S(40))]
            cands += [((xr, y), 0.03 + 0.10 * (y - S(40)) / S(320)) for y in range(S(80), S(361), S(40))]
            cands.append(((sx, sy + sh + S(34)), 0.2))   # stacked under the stamina bar

            def qrect(xy):
                return (xy[0], xy[1], xy[0] + qw, xy[1] + qh)
        self.quest_box = (cands[0][0][0], cands[0][0][1], qw, qh)
        # quest panel: one position per shot (moves only on a hard cut, re-booting there)
        prev = None
        self.quest_pl = []
        for seg in segs:
            for g0, g1 in scene.blocks(seg.f0, seg.f0 + seg.nf, int(1.2 * FPS)):
                scored = []
                for xy, pen in cands:
                    ff, hh, nn = scene.hidden(qrect(xy), g0, g1, 3)
                    scored.append((1.2 * ff + 0.3 * hh + 1.0 * nn + pen, xy, ff, nn))
                scored.sort(key=lambda s: s[0])
                best = scored[0]
                home = [s for s in scored if s[1] == cands[0][0]]
                if home and home[0][0] <= best[0] + 0.02:  # near-tie: go home
                    best = home[0]
                if prev is not None:
                    same = [s for s in scored if s[1] == prev]
                    if same and same[0][0] <= best[0] + 0.08:  # HUD stays put unless it pays
                        best = same[0]
                if best[1] != prev:
                    self.quest_pl.append((g0 / FPS, best[1][0], best[1][1]))
                prev = best[1]
                log(f"{self.fmt}: {seg.clip['id']} {g0 / FPS:5.2f}s quest panel @ {best[1]} hides face "
                    f"{best[2]:.0%} pennant {best[3]:.0%}"
                    + (f"  [alts: {', '.join(f'{s[1]}={s[0]:.2f}' for s in scored[:3])}]" if DEBUG else ""))
        hud_bottom = max(qrect((x, y))[3] for _, x, y in self.quest_pl)
        # alerts
        ah = self.alert_h
        a_c = ([(self.alert_cy, 0.0), (S(880), 0.08)] if self.vert else
               [(self.alert_cy, 0.0), (S(470), 0.1), (H - ah // 2 - S(36), 0.06)])
        self.alert_cys, text_rects = [], []
        for at, text, hold in self.st.alerts:
            g0, g1 = int(at * FPS), int((at + min(hold, 3.0)) * FPS)
            sc = [(1.0 * ff + 0.2 * hh + 0.5 * nn + pen, cy) for cy, pen in a_c
                  for ff, hh, nn in [scene.hidden((0, cy - ah // 2, W, cy + ah // 2), g0, g1)]]
            cy = min(sc)[1]
            self.alert_cys.append(cy)
            text_rects.append((at, at + hold, (0, cy - ah // 2, W, cy + ah // 2)))
        # captions: per chunk, sticky within a segment, never under an alert
        F, Fa = self.cap_fonts()
        asc, desc = Fa.getmetrics()
        ch_h = asc + desc + 2 * (self.cap_stroke * 2 + S(18))
        if self.vert:
            c_y = [(self.cap_y, 0.0), (S(1210), 0.05), (S(1490), 0.06),
                   (max(int(H * 0.38), hud_bottom + S(120)), 0.12)]
        else:
            c_y = [(self.cap_y, 0.0), (S(958), 0.05), (S(700), 0.10)]
        prev_seg, prev = None, None
        alert_rects = list(text_rects)
        for ch in self.st.chunks:
            cw_ = self.cap_measure(ch["words"]) + 2 * S(18)
            cands_c = [((W // 2, cy), pen) for cy, pen in c_y]
            if not self.vert and cw_ < W * 0.5:
                for fx in (0.28, 0.72):
                    cx = int(min(max(W * fx, cw_ / 2 + S(48)), W - cw_ / 2 - S(48)))
                    cands_c.append(((cx, self.cap_y), 0.09))
            g0, g1 = int(ch["t0"] * FPS), int(ch["t1"] * FPS) + 1
            seg_id = ch["key"].split("#")[0]
            sc = []
            for (cx, cy), pen in cands_c:
                r = (cx - cw_ / 2, cy - ch_h / 2, cx + cw_ / 2, cy + ch_h / 2)
                ff, hh, nn = scene.hidden(r, g0, g1)
                clash = max([0.0] + [overlap_frac(r, ar) for a0, a1, ar in alert_rects
                                     if a0 < ch["t1"] and ch["t0"] < a1])
                c = 1.5 * ff + 0.3 * hh + 0.25 * nn + pen + 5 * clash
                if seg_id == prev_seg and (cx, cy) == prev:
                    c -= 0.10
                sc.append((c, (cx, cy)))
            pos = min(sc)[1]
            self.cap_pos[ch["key"]] = pos
            prev_seg, prev = seg_id, pos
            text_rects.append((ch["t0"], ch["t1"], (pos[0] - cw_ / 2, pos[1] - ch_h / 2,
                                                    pos[0] + cw_ / 2, pos[1] + ch_h / 2)))
        moved = sum(1 for p in self.cap_pos.values() if p != (W // 2, self.cap_y))
        log(f"{self.fmt}: {moved}/{len(self.cap_pos)} caption chunks moved off the default line to clear the face")
        # popups: transient, so they yield to captions / alerts / the quest panel
        self.popup_cs = []
        for pt, text in self.st.popups:
            img, _ = self.popup_img(text)
            pw, ph = img.size
            if self.vert:
                p_c = [((S(540), S(1080)), 0.0), ((S(540), max(hud_bottom + ph // 2 + S(140), S(800))), 0.06),
                       ((S(540), S(1480)), 0.06)]
            else:
                p_c = [((S(1390), S(560)), 0.0), ((S(530), S(560)), 0.06), ((S(960), S(470)), 0.08)]
            sc = []
            for (cx, cy), pen in p_c:
                r = (cx - pw // 2, cy - ph // 2 - S(120), cx + pw // 2, cy + ph // 2)
                ff, hh, nn = scene.hidden(r, int(pt * FPS), int((pt + 1.0) * FPS))
                _, qx, qy = self.quest_at(pt)
                clash = max([overlap_frac(r, qrect((qx, qy)))] +
                            [overlap_frac(r, tr) for a0, a1, tr in text_rects if a0 < pt + 1.25 and pt < a1])
                sc.append((1.2 * ff + 0.3 * hh + 0.6 * nn + pen + 3 * clash, (cx, cy)))
            self.popup_cs.append(min(sc)[1])

    def quest_at(self, t):
        cur = self.quest_pl[0] if self.quest_pl else (0.0, self.quest_box[0], self.quest_box[1])
        for pl in self.quest_pl:
            if t >= pl[0]:
                cur = pl
        return cur

    # ---- shared caches
    def cached(self, key, fn):
        v = self._cache.get(key)
        if v is None:
            v = fn()
            self._cache[key] = v
        return v

    # ---- captions
    def cap_fonts(self):
        return font("caption", self.cap_fs), font("caption", int(self.cap_fs * 1.14))

    def cap_measure(self, words):
        F, Fa = self.cap_fonts()
        return sum(Fa.getlength(w) for w in words) + F.getlength(" ") * 0.75 * (len(words) - 1) + 2 * self.cap_stroke

    def cap_maxw(self):
        return self.W * (0.88 if self.vert else 0.78)

    def render_chunk(self, words, active):
        F, Fa = self.cap_fonts()
        S, sw = self.S, self.cap_stroke
        slots = [Fa.getlength(w) for w in words]
        space = F.getlength(" ") * 0.75
        total = sum(slots) + space * (len(words) - 1)
        pad = sw * 2 + S(18)
        asc, desc = Fa.getmetrics()
        Wc, Hc = int(total + 2 * pad), int(asc + desc + 2 * pad)
        base = pad + asc
        img = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
        sh = Image.new("L", (Wc, Hc), 0)
        dsh, d = ImageDraw.Draw(sh), ImageDraw.Draw(img)
        x = pad
        pos = []
        for i, w in enumerate(words):
            f = Fa if i == active else F
            cx = x + slots[i] / 2
            px = cx - f.getlength(w) / 2
            pos.append((px, f))
            dsh.text((px + S(3), base + S(6)), w, font=f, fill=255, anchor="ls", stroke_width=sw + S(2))
            x += slots[i] + space
        sh = sh.filter(ImageFilter.GaussianBlur(S(7)))
        sha = (np.asarray(sh).astype(np.float32) * 0.8).astype(np.uint8)
        sarr = np.zeros((Hc, Wc, 4), np.uint8)
        sarr[..., 3] = sha
        img.alpha_composite(Image.fromarray(sarr, "RGBA"))
        if 0 <= active < len(words):  # soft gold glow behind the active word
            px, f = pos[active]
            gm = Image.new("L", (Wc, Hc), 0)
            ImageDraw.Draw(gm).text((px, base), words[active], font=f, fill=200, anchor="ls", stroke_width=sw + S(4))
            img.alpha_composite(glow_layer(gm, (255, 170, 40), S(14), 0.7))
            d = ImageDraw.Draw(img)
        for i, w in enumerate(words):
            px, f = pos[i]
            is_yale = w.strip("!?'") in ("YALE", "YALE'S")
            if i == active:
                d.text((px, base), w, font=f, fill=GOLD, anchor="ls", stroke_width=sw, stroke_fill=(10, 6, 0))
            elif is_yale:
                d.text((px, base), w, font=f, fill=(0, 0, 0), anchor="ls", stroke_width=sw + S(3), stroke_fill=(0, 0, 0))
                d.text((px, base), w, font=f, fill=WHITE, anchor="ls", stroke_width=sw, stroke_fill=(40, 62, 150))
            else:
                d.text((px, base), w, font=f, fill=WHITE, anchor="ls", stroke_width=sw, stroke_fill=(0, 0, 0))
        return to_np(img)

    def draw_captions(self, fr, t, g):
        for ch in self.st.chunks:
            if ch["t0"] <= t < ch["t1"]:
                active = -1
                for i, s in enumerate(ch["starts"]):
                    if t >= s - 0.03:
                        active = i
                arr = self.cached(("cap", ch["key"], active), lambda: self.render_chunk(ch["words"], active))
                age = t - ch["t0"]
                op = clamp(age / 0.1, 0.35, 1.0)
                dy = int(self.S(12) * (1 - ease_out(age / 0.12)))
                h, w = arr.shape[:2]
                cx, cy = self.cap_pos.get(ch["key"], (self.W // 2, self.cap_y))
                blend(fr, arr, cx - w // 2, cy - h // 2 + dy, op)
                return

    # ---- quest panel
    def quest_layers(self, text):
        def make():
            q = self.qm
            w, h = q["w"], q["h"]
            S, k = self.S, self.k
            img, m = holo_shell(w, h, k, CYAN, notch=24, fill_alpha=150, glow_r=11, seed="quest")
            head, _, body = text.partition(":")
            head = head.strip() + ":" if body else ""
            body = (body or text).strip()
            fh = font("hud", q["fh"], "Bold")
            fb = font("hud", q["fb"], "Bold")
            px = m + q["pad"]
            text_glow(img, (px, m + q["y_head"]), head, fh, (225, 252, 255), CYAN, S(6), "la", 1.9)
            d = ImageDraw.Draw(img)
            d.line([(px, m + q["y_sep"]), (m + w - q["pad"] - S(10), m + q["y_sep"])],
                   fill=CYAN + (200,), width=max(1, S(2)))
            text_glow(img, (m + w // 2, m + q["y_b1"]), f"{body} —", fb, (246, 254, 255), CYAN, S(8), "ma", 2.1)
            # progress bar frame (chunky, bright rule, like the reference)
            bx0, by0 = px, m + q["y_bar"]
            bx1, by1 = m + w - q["pad"], by0 + q["bar_h"]
            d.rectangle([bx0, by0, bx1, by1], outline=(200, 248, 255, 245), width=max(1, S(3)))
            d.rectangle([bx0 + S(4), by0 + S(4), bx1 - S(4), by1 - S(4)], fill=(10, 40, 60, 150))
            bar = (bx0 + S(6), by0 + S(6), bx1 - S(6), by1 - S(6))
            hh, ww = bar[3] - bar[1] + 1, bar[2] - bar[0] + 1
            yy, xx = np.mgrid[0:hh, 0:ww]
            return {"shell": to_np(img), "m": m, "bar": bar, "diag": (xx + yy).astype(np.int32)}
        return self.cached(("quest", text), make)

    def quest_pct_layer(self, text, pct):
        def make():
            L = self.quest_layers(text)
            q = self.qm
            m, S = L["m"], self.S
            img = Image.new("RGBA", (q["w"] + 2 * m, q["h"] + 2 * m), (0, 0, 0, 0))
            text_glow(img, (m + q["w"] // 2, m + q["y_b2"]), f"— {pct}% COMPLETE", font("hud", q["fb"], "Bold"),
                      (246, 254, 255), CYAN, S(8), "ma", 2.1)
            return to_np(img)
        return self.cached(("qpct", text, pct), make)

    def draw_quest(self, fr, t, g):
        st = self.st
        text = st.text_at(t)
        L = self.quest_layers(text)
        t_pl, x, y = self.quest_at(t)
        w, h = self.qm["w"], self.qm["h"]
        m = L["m"]
        # boot-up: scan open from the middle (again whenever the panel relocates on a cut)
        boot0 = max(0.2, t_pl + 0.04)
        if t < boot0:
            return
        bp = ease_out((t - boot0) / 0.4)
        cy = y + h // 2
        half = (h // 2 + m) * bp + 2
        yclip = (cy - half, cy + half)
        # flicker (subtle: the reference panel reads as solid light)
        r = hash01("flk", g)
        op = 0.96 + 0.04 * math.sin(t * 9.0) * math.sin(t * 2.3)
        if r < 0.02:
            op *= 0.7
        if bp < 1:
            op *= 0.6 + 0.4 * (hash01("boot", g) > 0.3)
        pct_val = st.quest(t)
        prog = st.quest.active(t, 0.4)
        if prog is not None:
            op = min(1.0, op + 0.1)
        blend(fr, L["shell"], x - m, y - m, op, yclip)
        blend(fr, self.quest_pct_layer(text, int(round(pct_val))), x - m, y - m, op, yclip)
        # progress fill
        bx0, by0, bx1, by1 = L["bar"]
        diag = L["diag"]
        hh, ww = diag.shape
        frac = clamp(pct_val / 100.0)
        fill_w = int(round(ww * max(frac, 0.025))) if pct_val > 0 else 0
        if fill_w > 0:
            per = self.S(16)
            phase = int(t * self.S(28))
            stripe = (((diag[:, :fill_w] + phase) // max(1, per // 2)) & 1).astype(bool)
            arr = np.zeros((hh, fill_w, 4), np.uint8)
            hot = prog is not None and prog < 1.25
            ca = (200, 250, 255) if hot else (140, 236, 255)
            cbb = (70, 180, 220) if hot else (40, 140, 185)
            arr[stripe] = ca + (240,)
            arr[~stripe] = cbb + (200,)
            blend(fr, arr, x - m + bx0, y - m + by0, op, yclip)
            # I-beam marker at the fill end
            S = self.S
            mx = x - m + bx0 + fill_w
            mk = np.zeros((hh + 2 * S(9), S(14), 4), np.uint8)
            c0 = S(7) - max(1, S(1.5))
            mk[:, c0:c0 + max(2, S(3))] = (235, 252, 255, 255)
            mk[:max(2, S(3)), :] = (235, 252, 255, 255)
            mk[-max(2, S(3)):, :] = (235, 252, 255, 255)
            blend(fr, mk, mx - S(7), y - m + by0 - S(9), op, yclip)
        # moving scan band
        band = self.cached(("qband",), lambda: self._band(w))
        by = y + int(((t * 0.45) % 1.0) * (h + band.shape[0])) - band.shape[0]
        blend(fr, band, x, by, op * 0.8, (max(yclip[0], y + 2), min(yclip[1], y + h - 2)))

    def _band(self, w):
        hb = self.S(26)
        a = (np.sin(np.linspace(0, math.pi, hb)) ** 2 * 38).astype(np.uint8)
        arr = np.zeros((hb, w, 4), np.uint8)
        arr[..., :3] = CYAN
        arr[..., 3] = a[:, None]
        return arr

    # ---- stamina
    def stam_layers(self, low):
        def make():
            x, y, w, h = self.stam_box
            S, k = self.S, self.k
            acc = RED if low else CYAN
            img, m = holo_shell(w, h, k, acc, notch=14, fill_alpha=130, glow_r=7, ticks=False, seed="stam")
            d = ImageDraw.Draw(img)
            # bolt icon
            bx, by = m + S(18), m + S(12)
            bolt = [(bx + S(10), by), (bx, by + S(15)), (bx + S(8), by + S(15)), (bx + S(4), by + S(27)),
                    (bx + S(16), by + S(10)), (bx + S(8), by + S(10)), (bx + S(13), by)]
            d.polygon(bolt, fill=(RED if low else GREEN) + (255,))
            text_glow(img, (m + S(42), m + S(12)), "STAMINA", font("hud", S(25), "Bold"),
                      (255, 215, 215) if low else (205, 248, 255), acc, S(5), "la")
            bar = (m + S(18), m + S(46), m + w - S(18), m + S(70))
            d.rectangle(bar, fill=(4, 14, 22, 170))
            ww, hh = bar[2] - bar[0], bar[3] - bar[1]
            nseg, gap = 10, max(1, S(4))
            segw = (ww - gap * (nseg - 1)) / nseg
            cols = np.arange(ww)
            segmask = ((cols % (segw + gap)) < segw)
            rows = np.arange(hh)[:, None].astype(np.float32)
            shade = 1.18 - 0.38 * rows / max(1, hh)
            return {"shell": to_np(img), "m": m, "bar": bar, "segmask": segmask, "shade": shade}
        return self.cached(("stam", low), make)

    def stam_value_layer(self, val, low):
        def make():
            S = self.S
            f = font("hud", S(25), "Bold")
            txt = f"{val}"
            wv = int(f.getlength(txt)) + S(20)
            img = Image.new("RGBA", (wv, S(44)), (0, 0, 0, 0))
            text_glow(img, (wv - S(10), S(8)), txt, f, (255, 220, 220) if low else (215, 255, 225),
                      RED if low else GREEN, S(4), "ra")
            return to_np(img)
        return self.cached(("sval", val, low), make)

    def low_label(self):
        def make():
            S = self.S
            f = font("hud", S(32), "Bold")
            txt = "LOW STAMINA!"
            wv, hv = int(f.getlength(txt)) + S(40), S(70)
            img = Image.new("RGBA", (wv, hv), (0, 0, 0, 0))
            text_glow(img, (S(20), hv // 2), txt, f, (255, 235, 235), RED, S(9), "lm", 1.8,
                      stroke=max(1, S(2)), stroke_fill=(90, 0, 0))
            return to_np(img)
        return self.cached(("lowlbl",), make)

    def draw_stamina(self, fr, t, g):
        st = self.st
        if t < 0.1:
            return
        x, y, w, h = self.stam_box
        if self.vert:  # stacked under the quest panel, wherever that sits
            _, qx, qy = self.quest_at(t)
            x, y = qx, qy + self.qm["h"] + self.S(22)
        slide = ease_out((t - 0.1) / 0.35)
        x = int(x - (1 - slide) * (w + self.S(80)))
        low = st.low(t)
        L = self.stam_layers(low)
        m = L["m"]
        pulse = 0.5 + 0.5 * math.sin(t * 2 * math.pi * 2.2)
        blend(fr, L["shell"], x - m, y - m, 0.97)
        val = st.stamina(t)
        bx0, by0, bx1, by1 = L["bar"]
        ww, hh = bx1 - bx0, by1 - by0
        fw = int(round(ww * clamp(val / 100.0)))
        if fw > 0:
            col = np.array(RED if low else GREEN, np.float32)
            rowcol = np.clip(col[None, :] * L["shade"], 0, 255).astype(np.uint8)  # hh x 3
            arr = np.zeros((hh, fw, 4), np.uint8)
            arr[..., :3] = rowcol[:, None, :]
            arr[..., 3] = np.where(L["segmask"][:fw], 245, 0)[None, :]
            op = (0.55 + 0.45 * pulse) if low else 1.0
            blend(fr, arr, x - m + bx0, y - m + by0, op)
            if st.stamina.active(t) is not None:  # energize flash while changing
                flash = arr.copy()
                flash[..., :3] = 255
                flash[..., 3] = (flash[..., 3] * 0.35).astype(np.uint8)
                blend(fr, flash, x - m + bx0, y - m + by0, 0.5 + 0.5 * math.sin(t * 30))
        vl = self.stam_value_layer(int(round(val)), low)
        blend(fr, vl, x - m + bx1 - vl.shape[1] + self.S(10), y + self.S(4))
        if low:
            lab = self.low_label()
            on = (t * 3.0) % 1.0 < 0.62
            blend(fr, lab, x + w + self.S(8), y + h // 2 - lab.shape[0] // 2, 1.0 if on else 0.25)

    def edge_strips(self):
        def make():
            S = self.S
            th = S(120)
            ramp = (np.linspace(1, 0, th) ** 1.8 * 150).astype(np.uint8)
            top = np.zeros((th, self.W, 4), np.uint8)
            top[..., :3] = RED
            top[..., 3] = ramp[:, None]
            left = np.zeros((self.H, th, 4), np.uint8)
            left[..., :3] = RED
            left[..., 3] = ramp[None, :]
            return top, top[::-1].copy(), left, left[:, ::-1].copy()
        return self.cached(("edges",), make)

    def draw_low_edges(self, fr, t, g):
        if not self.st.low(t):
            return
        op = 0.25 + 0.55 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.1))
        top, bot, left, right = self.edge_strips()
        blend(fr, top, 0, 0, op)
        blend(fr, bot, 0, self.H - bot.shape[0], op)
        blend(fr, left, 0, 0, op)
        blend(fr, right, self.W - right.shape[1], 0, op)

    # ---- title card
    def title_img(self, nchars):
        def make():
            S, k = self.S, self.k
            title = self.st.title.upper()
            fp = font("hud", S(30), "Bold")
            fsz = S(48) if self.vert else S(46)
            ft = font("hud", fsz, "Bold SemiCondensed")
            while fsz > S(30) and ft.getlength(title) + S(60) > self.W - S(120):
                fsz -= 2
                ft = font("hud", fsz, "Bold SemiCondensed")
            tw = int(max(ft.getlength(title), fp.getlength("PART 0  ///")) + S(60))
            th = S(122)
            img, m = holo_shell(tw, th, k, CYAN, notch=14, fill_alpha=160, glow_r=8, ticks=True, seed="title")
            text_glow(img, (m + S(28), m + S(16)), f"PART {self.st.part}", fp, GOLD, (255, 160, 40), S(6), "la", 1.6)
            d = ImageDraw.Draw(img)
            px = m + S(28) + fp.getlength(f"PART {self.st.part}") + S(14)
            for i in range(3):  # chevrons ///
                cx = px + i * S(15)
                d.polygon([(cx, m + S(44)), (cx + S(8), m + S(21)), (cx + S(14), m + S(21)), (cx + S(6), m + S(44))],
                          fill=GOLD + (200 - i * 50,))
            text_glow(img, (m + S(28), m + S(58)), title[:nchars], ft, (240, 252, 255), CYAN, S(7), "la", 1.6)
            return to_np(img), m
        return self.cached(("title", nchars), make)

    def draw_title(self, fr, t, g):
        T_IN, T_OUT, T_END = 0.15, 1.5, 1.85
        if t < T_IN or t > T_END:
            return
        n = len(self.st.title)
        nchars = n if t > T_IN + 0.5 else int(n * clamp((t - T_IN) / 0.5))
        nchars = max(1, nchars)
        arr, m = self.title_img(nchars)
        full_w = self.title_img(n)[0].shape[1]
        op = clamp((t - T_IN) / 0.12) * (1 - clamp((t - T_OUT) / (T_END - T_OUT)))
        mode, ax, ay = self.title_anchor
        x = ax - full_w // 2 if mode == "center" else ax - m
        y = ay - m
        slide = int((1 - ease_out((t - T_IN) / 0.3)) * self.S(30))
        blend(fr, arr, x - slide if mode == "left" else x, y + (slide if mode == "center" else 0), op)

    # ---- popups
    def popup_img(self, text):
        def make():
            S = self.S
            up = text.upper()
            if "INT" in up:
                top, bot, glow, edge = (210, 252, 255), (80, 200, 255), CYAN, (0, 22, 40)
            elif "HP" in up:
                top, bot, glow, edge = (215, 255, 215), (60, 220, 100), GREEN, (0, 30, 8)
            else:
                top, bot, glow, edge = (255, 245, 190), (255, 170, 30), (255, 185, 50), (40, 18, 0)
            f = font("caption", S(150) if not self.vert else S(140))
            sw = S(10)
            l, tp, r, b = f.getbbox(text, stroke_width=sw)
            pad = S(50)
            Wp, Hp = r - l + 2 * pad, b - tp + 2 * pad
            org = (pad - l, pad - tp)
            img = Image.new("RGBA", (Wp, Hp), (0, 0, 0, 0))
            gm = Image.new("L", (Wp, Hp), 0)
            ImageDraw.Draw(gm).text(org, text, font=f, fill=255, stroke_width=sw + S(6))
            img.alpha_composite(glow_layer(gm, glow, S(22), 1.1))
            ImageDraw.Draw(img).text(org, text, font=f, fill=edge + (255,), stroke_width=sw, stroke_fill=edge + (255,))
            # gradient fill
            fm = Image.new("L", (Wp, Hp), 0)
            ImageDraw.Draw(fm).text(org, text, font=f, fill=255)
            ys = np.linspace(0, 1, Hp)[:, None, None]
            grad = (np.array(top)[None, None, :] * (1 - ys) + np.array(bot)[None, None, :] * ys)
            garr = np.zeros((Hp, Wp, 4), np.uint8)
            garr[..., :3] = np.broadcast_to(grad, (Hp, Wp, 3)).astype(np.uint8)
            garr[..., 3] = np.asarray(fm)
            img.alpha_composite(Image.fromarray(garr, "RGBA"))
            return img, glow
        return self.cached(("popup", text), make)

    def draw_popups(self, fr, t, g):
        S = self.S
        for pi, (pt, text) in enumerate(self.st.popups):
            a = t - pt
            if not (0 <= a < 1.25):
                continue
            img, glow = self.popup_img(text)
            cx, cy = self.popup_cs[pi] if pi < len(self.popup_cs) else self.popup_c
            # burst ring
            if a < 0.35:
                rp = ease_out(a / 0.35)
                R = int(S(70) + rp * S(250))
                ring = Image.new("RGBA", (2 * R + 8, 2 * R + 8), (0, 0, 0, 0))
                ImageDraw.Draw(ring).ellipse([4, 4, 2 * R + 4, 2 * R + 4], outline=glow + (int(230 * (1 - rp)),),
                                             width=max(1, int(S(10) * (1 - rp)) + 1))
                blend(fr, to_np(ring), cx - R - 4, cy - R - 4)
            sc = 0.3 + 0.7 * ease_out_back(a / 0.24)
            dy = -S(120) * ease_out(a / 1.2)
            op = 1.0 if a < 0.75 else 1 - (a - 0.75) / 0.45
            w, h = img.size
            sw_, sh_ = max(2, int(w * sc)), max(2, int(h * sc))
            arr = to_np(img.resize((sw_, sh_), Image.BILINEAR))
            blend(fr, arr, cx - sw_ // 2, int(cy + dy - sh_ // 2), clamp(op))

    # ---- alert banner
    def alert_layers(self, text):
        def make():
            S, W = self.S, self.W
            up = text.upper()
            if "COMPLETE" in up or "NEW GAME" in up:
                acc, dark, base = GOLD, (40, 26, 0), (30, 20, 0)
            else:
                acc, dark, base = RED, (18, 0, 0), (20, 0, 2)
            bh = self.alert_h
            strip = S(20)
            img = Image.new("RGBA", (W, bh), (0, 0, 0, 0))
            arr = np.zeros((bh, W, 4), np.uint8)
            xs = np.linspace(-1, 1, W)
            cent = (1 - np.abs(xs) ** 2)[None, :]
            for c in range(3):
                arr[..., c] = (base[c] + (acc[c] * 0.38) * cent).astype(np.uint8)
            arr[..., 3] = 222
            img = Image.fromarray(arr, "RGBA")
            d = ImageDraw.Draw(img)
            d.line([(0, strip), (W, strip)], fill=acc + (255,), width=max(1, S(3)))
            d.line([(0, bh - strip - 1), (W, bh - strip - 1)], fill=acc + (255,), width=max(1, S(3)))
            # text, fitted
            inner_h = bh - 2 * strip
            margin = S(150) if not self.vert else S(110)
            avail = W - 2 * margin
            lines = [up]
            size = S(84) if not self.vert else S(76)
            fnt = font("caption", size)
            while fnt.getlength(up) > avail and size > S(46):
                size -= max(1, S(2))
                fnt = font("caption", size)
            if fnt.getlength(up) > avail:
                cut = up.find(": ")
                if cut > 0:
                    lines = [up[:cut + 1], up[cut + 2:]]
                else:
                    sp = [i for i, ch in enumerate(up) if ch == " "]
                    mid = min(sp, key=lambda i: abs(i - len(up) / 2)) if sp else len(up) // 2
                    lines = [up[:mid], up[mid + 1:]]
                size = min(S(64), int(inner_h / 2.3))
                fnt = font("caption", size)
                while max(fnt.getlength(s) for s in lines) > avail and size > S(30):
                    size -= max(1, S(2))
                    fnt = font("caption", size)
            lh = size * 1.08
            y0 = bh / 2 - lh * (len(lines) - 1) / 2
            for i, s in enumerate(lines):
                text_glow(img, (W // 2, int(y0 + i * lh)), s, fnt, (255, 250, 245), acc, S(10), "mm", 1.5,
                          stroke=max(1, S(3)), stroke_fill=(0, 0, 0))
            # warning triangles
            tri = S(44) if not self.vert else S(38)
            for cx in (margin // 2 + S(10), W - margin // 2 - S(10)):
                cy = bh // 2
                pts = [(cx, cy - tri // 2 - S(4)), (cx + tri // 2 + S(6), cy + tri // 2), (cx - tri // 2 - S(6), cy + tri // 2)]
                d = ImageDraw.Draw(img)
                d.polygon(pts, fill=acc + (255,))
                d.text((cx, cy + S(6)), "!", font=font("caption", int(tri * 0.62)), fill=(0, 0, 0), anchor="mm")
            # hazard stripes (scrolling): wider than W by one period
            per = S(44)
            yy, xx = np.mgrid[0:strip, 0:W + per]
            on = (((xx + yy) // (per // 2)) & 1).astype(bool)
            st = np.zeros((strip, W + per, 4), np.uint8)
            st[on] = acc + (255,)
            st[~on] = dark + (240,)
            return {"base": to_np(img), "stripe": st, "per": per, "strip": strip}
        return self.cached(("alert", text), make)

    def alert_offsets(self, t):
        """(banner_dx, banner_dy, op, frame_shake) for the active alert or None."""
        for ai, (at, text, hold) in enumerate(self.st.alerts):
            a = t - at
            if not (0 <= a < hold + 0.35):
                continue
            S = self.S
            if a < 0.13:
                dx = -int(self.W * (1 - ease_out_back(a / 0.13, 1.2)))
                return text, dx, 0, clamp(a / 0.06), (0, 0), a, ai
            if a < hold:
                amp = S(18) * max(0.0, 1 - (a - 0.13) / 0.4)
                dx = int((hash01("ax", round(a * 60)) - 0.5) * 2 * amp)
                dy = int((hash01("ay", round(a * 60)) - 0.5) * 2 * amp)
                fs = (int(dx * 0.45), int(dy * 0.45)) if amp > 0 else (0, 0)
                return text, dx, dy, 1.0, fs, a, ai
            p = (a - hold) / 0.35
            return text, int(self.W * ease_in(p)), 0, 1 - p * 0.6, (0, 0), a, ai
        return None

    def draw_alert(self, fr, t, g, info):
        text, dx, dy, op, _fs, a, ai = info
        L = self.alert_layers(text)
        bh = self.alert_h
        cy = self.alert_cys[ai] if ai < len(self.alert_cys) else self.alert_cy
        y = cy - bh // 2 + dy
        blend(fr, L["base"], dx, y, op)
        per, strip = L["per"], L["strip"]
        ph = int(t * self.S(160)) % per
        st = L["stripe"][:, ph:ph + self.W]
        blend(fr, st, dx, y, op)
        blend(fr, st, dx, y + bh - strip, op)
        if 0.12 <= a < 0.32:  # impact flash
            fl = self.cached(("aflash",), lambda: np.dstack([np.full((bh, self.W, 3), 255, np.uint8),
                                                             np.full((bh, self.W), 200, np.uint8)]))
            blend(fr, fl, dx, y, 1 - (a - 0.12) / 0.2)

    # ---- main entry
    def draw(self, fr, t, g, alert_info):
        self.draw_low_edges(fr, t, g)
        self.draw_quest(fr, t, g)
        self.draw_stamina(fr, t, g)
        self.draw_title(fr, t, g)
        self.draw_popups(fr, t, g)
        if alert_info:
            self.draw_alert(fr, t, g, alert_info)
        self.draw_captions(fr, t, g)


# --------------------------------------------------------------------------- video decoding
GRADES = {
    # warm, slightly more contrast, a touch of black lift; "ref" is half strength
    "full": ("curves=all='0/0.022 0.25/0.236 0.5/0.5 0.75/0.765 1/0.985',"
             "colorbalance=rs=0.03:bs=-0.035:rm=0.025:bm=-0.025:rh=0.015:bh=-0.02,"
             "vibrance=intensity=0.06"),
    "ref": ("curves=all='0/0.01 0.25/0.244 0.5/0.5 0.75/0.757 1/0.993',"
            "colorbalance=rs=0.015:bs=-0.018:rm=0.012:bm=-0.012"),
}


def framing_filter(fmt, W, H, focus_x, k, expr=None):
    if fmt == "vertical":
        fx = expr or f"{clamp(float(focus_x if focus_x is not None else 0.5)):.4f}"
        amt = 0.8 if k >= 1 else 0.45
        return (f"crop=w='min(iw,ih*9/16)':h='min(ih,iw*16/9)':"
                f"x='max(0,min(iw-ow,iw*({fx})-ow/2))':y='(ih-oh)/2',"
                f"scale={W}:{H}:flags=lanczos,unsharp=5:5:{amt}:5:5:0")
    return f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}"


class FrameReader:
    def __init__(self, cmd, w, h, label):
        self.n = w * h * 3
        self.shape = (h, w, 3)
        self.label = label
        self.stop = False
        self.err = b""
        self.q: queue.Queue = queue.Queue(maxsize=6)
        self.proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE)
        threading.Thread(target=self._run, daemon=True).start()
        threading.Thread(target=self._drain, daemon=True).start()

    def _drain(self):
        try:
            self.err = self.proc.stderr.read()
        except Exception:  # noqa: BLE001
            pass

    def _put(self, item):
        while not self.stop:
            try:
                self.q.put(item, timeout=0.2)
                return
            except queue.Full:
                continue

    def _run(self):
        try:
            while not self.stop:
                buf = self.proc.stdout.read(self.n)
                if not buf or len(buf) < self.n:
                    break
                self._put(np.frombuffer(buf, np.uint8).reshape(self.shape))
        finally:
            self._put(None)

    def get(self):
        return self.q.get()

    def close(self):
        self.stop = True
        try:
            self.proc.kill()
        except Exception:  # noqa: BLE001
            pass
        try:
            while True:
                self.q.get_nowait()
        except queue.Empty:
            pass


def frame_map(n_avail, n_out):
    if n_avail >= n_out:
        return list(range(n_out))
    if n_avail <= 1:
        return [0] * n_out
    period = 2 * n_avail - 2
    return [(m if m < n_avail else period - m) for m in (k % period for k in range(n_out))]


class PartProvider:
    """Yields exactly part.n_frames graded/framed RGB frames. Starts decoding on init."""

    def __init__(self, part: Part, seg: Segment, fmt, W, H, k):
        self.part, self.seg, self.fmt, self.W, self.H, self.k = part, seg, fmt, W, H, k
        self.n_out = part.n_frames
        self.reader = None
        self._start()

    def _start(self):
        p = self.part
        D = self.n_out / FPS
        if p.kind == "kenburns":
            kb = p.kb
            t_in = min(kb["t_off"], max(0.0, p.length - 2.0))
            L = p.length - t_in
            v = 0.7
            sw, sh = 1280, 720
            try:
                out = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "v:0",
                                      "-show_entries", "stream=width,height", "-of", "csv=p=0", str(p.path)],
                                     capture_output=True, text=True).stdout.strip().split(",")
                sw, sh = int(out[0]), int(out[1])
            except Exception:  # noqa: BLE001
                pass
            self.src_wh = (sw, sh)
            chain = (f"setpts=(PTS-STARTPTS)/{v:.4f},fps={FPS},scale=in_color_matrix=auto:flags=bicubic,"
                     f"format=rgb24,{GRADES['ref']},format=rgb24")
            n_avail = max(1, int(L / v * FPS))
            self.idx = frame_map(n_avail, self.n_out)
            cmd = [FFMPEG, "-v", "error", "-nostdin", "-ss", f"{t_in:.3f}", "-t", f"{L:.3f}", "-i", str(p.path),
                   "-an", "-sn", "-vf", chain, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
            self.reader = FrameReader(cmd, sw, sh, p.label)
            return
        L = p.length
        v, n_avail, tlen = part_timing(p, self.n_out)
        if n_avail < self.n_out:
            log(f"{p.label}: {L:.2f}s take for {D:.2f}s -> {v:.2f}x + ping-pong")
        elif v < 0.999:
            log(f"{p.label}: {L:.2f}s take for {D:.2f}s -> {v:.2f}x slowdown")
        self.idx = frame_map(n_avail, self.n_out)
        vig = "vignette=angle=0.52" if p.grade == "full" else "vignette=angle=0.42"
        framing = framing_filter(self.fmt, self.W, self.H, self.seg.clip.get("vertical_focus_x"), self.k,
                                 p.focus_expr)
        chain = (f"setpts=(PTS-STARTPTS)/{v:.5f},fps={FPS},"
                 f"{framing},"
                 f"scale=in_color_matrix=auto:flags=bicubic,format=rgb24,{GRADES[p.grade]},{vig},format=rgb24")
        cmd = [FFMPEG, "-v", "error", "-nostdin", "-ss", f"{p.t_in:.3f}", "-t", f"{tlen:.3f}", "-i", str(p.path),
               "-an", "-sn", "-vf", chain, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        self.reader = FrameReader(cmd, self.W, self.H, p.label)

    def _kb_frame(self, src, k_out):
        kb = self.part.kb
        sw, sh = self.src_wh
        ar = self.W / self.H
        bw, bh = (sh * ar, sh) if sw / sh > ar else (sw, sw / ar)
        pz = ease_io(k_out / max(1, self.n_out - 1))
        z = kb["z0"] + kb["dz"] * pz
        w, h = bw / z, bh / z
        cx = kb["cx"] * sw + kb["dx"] * sw * pz
        cy = kb["cy"] * sh + kb["dy"] * sh * pz
        x0 = clamp(cx - w / 2, 0, sw - w)
        y0 = clamp(cy - h / 2, 0, sh - h)
        im = Image.fromarray(src).resize((self.W, self.H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))
        arr = np.asarray(im).astype(np.uint16)
        if getattr(self, "_vig", None) is None:
            yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
            r = np.sqrt(((xx / self.W - 0.5) * 2) ** 2 + ((yy / self.H - 0.5) * 2) ** 2) / math.sqrt(2)
            self._vig = (256 * (1 - 0.32 * r ** 2.2)).astype(np.uint16)[..., None]
        return ((arr * self._vig) >> 8).astype(np.uint8)

    def frames(self):
        needed = set(self.idx)
        last_use = {}
        for kk, j in enumerate(self.idx):
            last_use[j] = kk
        cache = {}
        next_j = 0
        last = None
        eof = False
        got_any = False
        for kk, j in enumerate(self.idx):
            while j not in cache and not eof and next_j <= j:
                f = self.reader.get()
                if f is None:
                    eof = True
                    break
                got_any = True
                if next_j in needed:
                    cache[next_j] = f
                last = f
                next_j += 1
            src = cache.get(j, last)
            if src is None:
                if not got_any:
                    err = self.reader.err.decode(errors="ignore")[-400:]
                    warn(f"{self.part.label}: decode produced no frames ({err.strip()}); Ken Burns fallback")
                    self.reader.close()
                    fb = Part("kenburns", REF_VIDEO, 0.0, REF_CLEAN_END, self.n_out - kk, "ref",
                              kb_params(self.seg.clip["id"]), self.part.label + ":fallback")
                    yield from PartProvider(fb, self.seg, self.fmt, self.W, self.H, self.k).frames()
                    return
                src = np.zeros((self.H, self.W, 3), np.uint8)
            if self.part.kind == "kenburns":
                yield self._kb_frame(src, kk)
            else:
                yield src.copy()
            for jj in [jj for jj in cache if last_use.get(jj, -1) <= kk and jj != j]:
                del cache[jj]
            if last_use.get(j) == kk:
                cache.pop(j, None)
        self.reader.close()


# --------------------------------------------------------------------------- cut effects
def smear(fr, px):
    if px < 2:
        return fr
    acc = fr.astype(np.uint16)
    n = 1
    for s in (px // 3, 2 * px // 3, px):
        if s > 0:
            acc += np.roll(fr, s, axis=1)
            n += 1
    return (acc // n).astype(np.uint8)


def flash(fr, amt):
    if amt <= 0:
        return fr
    a = int(amt * 256)
    f = fr.astype(np.uint16)
    return (f + (((255 - f) * a) >> 8)).astype(np.uint8)


def shift_frame(fr, dx, dy):
    if dx == 0 and dy == 0:
        return fr
    H, W = fr.shape[:2]
    out = np.empty_like(fr)
    ys = np.clip(np.arange(H) - dy, 0, H - 1)
    xs = np.clip(np.arange(W) - dx, 0, W - 1)
    out[:] = fr[ys][:, xs]
    return out


# --------------------------------------------------------------------------- audio
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({r.returncode}):\n{r.stderr[-2000:]}")
    return r


def build_audio(ep, segs, state: HudState, out_wav: Path) -> Path:
    total = segs[-1].end
    inputs = ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    filt = []
    n_in = 1
    vo_labels, sfx_labels = [], []

    def add_input(path, loop=False):
        nonlocal n_in
        if loop:
            inputs.extend(["-stream_loop", "-1"])
        inputs.extend(["-i", str(path)])
        n_in += 1
        return n_in - 1

    def norm(i):
        return f"[{i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"

    for seg in segs:
        if seg.vo_mp3 and seg.vo_mp3.exists():
            i = add_input(seg.vo_mp3)
            d = int(round((seg.start + VO_LEAD) * 1000))
            filt.append(f"{norm(i)},adelay={d}|{d},volume=1.0[vo{len(vo_labels)}]")
            vo_labels.append(f"[vo{len(vo_labels)}]")

    def add_sfx(name, at, vol):
        p = SFX / name
        if not p.exists():
            warn(f"sfx missing: {name} (skipped)")
            return
        i = add_input(p)
        d = max(0, int(round(at * 1000)))
        lab = f"[sx{len(sfx_labels)}]"
        filt.append(f"{norm(i)},adelay={d}|{d},volume={vol:.3f}{lab}")
        sfx_labels.append(lab)

    def db(x):
        return 10 ** (x / 20)

    stings = []  # (start, end) of music stings: the bed gets out of their way
    for seg in segs:
        h = seg.clip.get("hud", {})
        listed = set()
        for s in seg.clip.get("sfx", []):
            at = seg.start + float(s.get("at", 0))
            add_sfx(s["file"], at, db(SFX_DB.get(s["file"], SFX_DEFAULT_DB)))
            listed.add((s["file"], round(float(s.get("at", 0)), 2)))
            if s["file"] in MUSIC_STINGS and (SFX / s["file"]).exists():
                stings.append((at, at + probe_duration(SFX / s["file"])))
        if h.get("popup") and ("xp_pop.wav", round(float(h.get("popup_at", 0.5)), 2)) not in listed:
            add_sfx("xp_pop.wav", seg.start + float(h.get("popup_at", 0.5)), db(SFX_DB["xp_pop.wav"]))
        if seg.index > 0:
            add_sfx("whoosh.wav", max(0.0, seg.start - 0.12), db(SFX_DB["whoosh.wav"]))

    # speech spans (word timings merged across short pauses) for deterministic bed ducking
    spans = []
    for seg in segs:
        for w in seg.words:
            if spans and w["start"] - spans[-1][1] < 0.6:
                spans[-1][1] = max(spans[-1][1], w["end"])
            else:
                spans.append([w["start"], w["end"]])

    def trap(lst, ri, ro):
        """max over spans of a trapezoid envelope (ramp ri before, ro after) as an ffmpeg expr."""
        terms = [f"clip(min((t-{a - ri:.3f})/{ri},({b + ro:.3f}-t)/{ro}),0,1)" for a, b in lst]
        if not terms:
            return "0"
        e = terms[0]
        for x in terms[1:]:
            e = f"max({e},{x})"
        return e

    mix_inputs = ["[0:a]"]
    if vo_labels:
        if len(vo_labels) > 1:
            filt.append(f"{''.join(vo_labels)}amix=inputs={len(vo_labels)}:normalize=0:dropout_transition=0[vo]")
        else:
            filt.append(f"{vo_labels[0]}anull[vo]")
        mix_inputs.append("[vo]")
    if sfx_labels:
        if len(sfx_labels) > 1:
            filt.append(f"{''.join(sfx_labels)}amix=inputs={len(sfx_labels)}:normalize=0:dropout_transition=0[sfx]")
        else:
            filt.append(f"{sfx_labels[0]}anull[sfx]")
        mix_inputs.append("[sfx]")
    bed = ep.get("music_bed")
    if bed and (SFX / bed).exists():
        i = add_input(SFX / bed, loop=True)
        gain = (f"({BED_DB})+({BED_DUCK_DB})*({trap(spans, 0.15, 0.4)})"
                f"+({BED_STING_DUCK_DB})*({trap(stings, 0.3, 0.3)})")
        filt.append(f"{norm(i)},atrim=0:{total:.3f},asetpts=N/SR/TB,asetnsamples=n=480,"
                    f"volume='pow(10,({gain})/20)':eval=frame,afade=t=in:d=0.8[mus]")
        mix_inputs.append("[mus]")
    elif bed:
        warn(f"music bed missing: {bed}")
    fo = max(0.0, total - END_AUDIO_FADE)
    filt.append(f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:normalize=0:duration=first:"
                f"dropout_transition=0,atrim=0:{total:.3f},afade=t=out:st={fo:.3f}:d={END_AUDIO_FADE}[mix]")
    pre = out_wav.with_name(out_wav.stem + "_pre.wav")
    pre2 = out_wav.with_name(out_wav.stem + "_pre2.wav")
    script = out_wav.with_name(out_wav.stem + "_filter.txt")
    script.write_text(";\n".join(filt), encoding="utf-8")
    run([FFMPEG, "-y", "-v", "error", *inputs, "-/filter_complex", str(script), "-map", "[mix]",
         "-c:a", "pcm_f32le", "-ar", "48000", str(pre)])

    def measure(path):
        r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(path), "-af",
                            "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True)
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
        return json.loads(m.group(0)) if m else None

    # two-pass *linear* loudnorm to -14 LUFS / -1.5 dBTP. Linear mode only holds when the
    # gained-up peaks stay under the ceiling, so peaks are limited first (with 1 dB of
    # headroom for the AAC encode), then the limited file is measured again.
    meas = measure(pre)
    src = pre
    if meas and meas.get("input_i") not in ("-inf", "inf") and float(meas["input_i"]) > -70:
        gain_db = -14.0 - float(meas["input_i"])
        ceil_db = -1.5 - 1.0 - gain_db
        if float(meas["input_tp"]) > ceil_db:
            run([FFMPEG, "-y", "-v", "error", "-i", str(pre), "-af",
                 f"alimiter=limit={db(ceil_db):.4f}:attack=2:release=60:level=false:latency=true,"
                 f"alimiter=limit={db(ceil_db):.4f}:attack=1:release=30:level=false:latency=true",
                 "-c:a", "pcm_f32le", "-ar", "48000", str(pre2)])
            src = pre2
            meas = measure(pre2)
        af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:"
              f"measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:"
              f"offset={meas['target_offset']}:linear=true:print_format=json,aresample=48000")
        log(f"audio: measured {meas['input_i']} LUFS / {meas['input_tp']} dBTP -> -14 LUFS")
    else:
        af = "aresample=48000"
        warn("audio is silent; skipping loudnorm")
    r = run([FFMPEG, "-y", "-hide_banner", "-nostats", "-i", str(src), "-af", af, "-c:a", "pcm_s16le",
             "-ar", "48000", str(out_wav)])
    mt = re.search(r"\"normalization_type\"\s*:\s*\"(\w+)\"", r.stderr)
    if mt:
        log(f"audio: loudnorm normalization_type={mt.group(1)}")
    for p in (pre, pre2, script):
        try:
            p.unlink()
        except OSError:
            pass
    return out_wav


# --------------------------------------------------------------------------- render
def render_video(part, ep, segs, fmt, preview, audio_wav: Path, out_path: Path):
    t_start = time.time()
    k = 0.5 if preview else 1.0
    W, H = FORMATS[fmt]
    W, H = int(W * k) // 2 * 2, int(H * k) // 2 * 2
    hud = Hud(fmt, W, H, k, None)
    hud.st = build_state(ep, segs, part, hud.cap_measure, hud.cap_maxw())
    total_frames = segs[-1].f0 + segs[-1].nf
    total = total_frames / FPS
    major = {s.f0 for s in segs[1:]}
    minor = set()
    plan = []
    scene = Scene(fmt, W, H, total_frames)
    t_an = time.time()
    for seg in segs:
        f = seg.f0
        for i, p in enumerate(seg.parts):
            if i > 0:
                minor.add(f)
            plan.append((seg, p))
            p.an = analyze_take(p, p.n_frames)
            path, cw = None, 1.0
            if p.an is not None and fmt == "vertical":
                base = clamp(float(seg.clip.get("vertical_focus_x", 0.5)))
                path, cw = focus_track(p.an, base)
                p.focus_expr = focus_expr(path, p.an["shots"])
                used = path[sorted(set(p.an["idx"]))]
                log(f"vertical: {p.label} focus base {base:.2f} -> {used.min():.2f}..{used.max():.2f} "
                    f"({len(p.an['shots'])} shot(s))")
            scene.add_part(f, p, path, cw)
            f += p.n_frames
    hud.layout(scene, segs)
    log(f"{fmt}: footage analysis + layout in {time.time() - t_an:.1f}s")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    enc_cmd = [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
               "-r", str(FPS), "-i", "-", "-i", str(audio_wav), "-map", "0:v", "-map", "1:a",
               "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
               "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast" if preview else "medium",
               "-crf", "23" if preview else "18", "-pix_fmt", "yuv420p",
               "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}", str(out_path)]
    enc = subprocess.Popen(enc_cmd, stdin=subprocess.PIPE)
    providers = [None] * len(plan)
    providers[0] = PartProvider(plan[0][1], plan[0][0], fmt, W, H, k)
    g = 0
    last_log = time.time()
    S = hud.S
    try:
        for pi, (seg, part) in enumerate(plan):
            if pi + 1 < len(plan):
                nseg, npart = plan[pi + 1]
                providers[pi + 1] = PartProvider(npart, nseg, fmt, W, H, k)
            for fr in providers[pi].frames():
                t = g / FPS
                # cut effects (whip smear + flash around segment cuts, light flash on take cuts)
                for c in major:
                    d = g - c
                    if -2 <= d <= 2:
                        fr = smear(fr, {-2: S(30), -1: S(70), 0: S(80), 1: S(40), 2: 0}[d])
                        fr = flash(fr, {-2: 0.0, -1: 0.12, 0: 0.45, 1: 0.22, 2: 0.08}[d])
                for c in minor:
                    d = g - c
                    if 0 <= d <= 1:
                        fr = flash(fr, 0.3 if d == 0 else 0.12)
                ai = hud.alert_offsets(t)
                if ai and ai[4] != (0, 0):
                    fr = shift_frame(fr, *ai[4])
                hud.draw(fr, t, g, ai)
                if g >= total_frames - END_FADE_FRAMES:  # clean dip to black on the last frames
                    a = int(256 * (total_frames - 1 - g) / END_FADE_FRAMES)
                    fr = ((fr.astype(np.uint16) * a) >> 8).astype(np.uint8)
                enc.stdin.write(fr.tobytes())
                g += 1
                if time.time() - last_log > 5:
                    last_log = time.time()
                    el = last_log - t_start
                    log(f"{fmt}: {g}/{total_frames} frames ({g / max(el, 1e-3):.1f} fps)")
            providers[pi] = None
        enc.stdin.close()
        rc = enc.wait()
        if rc != 0:
            raise RuntimeError(f"encoder exited with {rc}")
    except BaseException:
        try:
            enc.kill()
        except Exception:  # noqa: BLE001
            pass
        raise
    el = time.time() - t_start
    log(f"wrote {out_path} ({g} frames, {total:.2f}s) in {el:.1f}s")
    return el


def main():
    ap = argparse.ArgumentParser(description="Composite an episode of Corner Booth to Yale")
    ap.add_argument("--part", type=int, required=True)
    ap.add_argument("--format", choices=["horizontal", "vertical", "both"], default="both")
    ap.add_argument("--preview", action="store_true", help="half resolution, fast encode")
    ap.add_argument("--audio-file", help=argparse.SUPPRESS)
    args = ap.parse_args()

    ep = load_episode(args.part)
    segs = build_timeline(ep)
    total = segs[-1].end
    log(f"part {args.part}: {len(segs)} segments, {total:.2f}s")
    for s in segs:
        log(f"  {s.clip['id']:8s} start {s.start:6.2f}  dur {s.dur:5.2f}  vo {s.vo_dur:4.2f}  "
            f"parts: {', '.join(f'{p.label}({p.n_frames})' for p in s.parts)}")
    tmp = OUTPUT / "_tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    suffix = "_preview" if args.preview else ""
    if args.audio_file:
        audio = Path(args.audio_file)
    else:
        t0 = time.time()
        audio = build_audio(ep, segs, None, tmp / f"part{args.part}_mix.wav")
        log(f"audio mix built in {time.time() - t0:.1f}s")
    fmts = ["horizontal", "vertical"] if args.format == "both" else [args.format]
    if len(fmts) == 1:
        render_video(args.part, ep, segs, fmts[0], args.preview, audio,
                     OUTPUT / f"part{args.part}_{fmts[0]}{suffix}.mp4")
        return
    # both: render the two formats in parallel child processes sharing the audio mix
    t0 = time.time()
    procs = []
    for f in fmts:
        cmd = [sys.executable, str(Path(__file__).resolve()), "--part", str(args.part), "--format", f,
               "--audio-file", str(audio)] + (["--preview"] if args.preview else [])
        procs.append((f, subprocess.Popen(cmd)))
    bad = [f for f, p in procs if p.wait() != 0]
    if bad:
        raise SystemExit(f"render failed for: {', '.join(bad)}")
    log(f"both formats done in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
