"""Procedurally synthesize all sound effects + the lo-fi music bed with numpy.

Usage:  python scripts/generate_sfx.py [--force] [--only name1 name2 ...]

Outputs 48 kHz / 16-bit / stereo WAVs into assets/sfx/. One-shot SFX are
peak-normalised to about -3 dBFS with short click-free fades. bgm_lofi.wav is a
seamless loop (tails wrapped circularly), mixed softer (peak ~-9 dBFS).
Deterministic (fixed seeds) and idempotent: existing files are skipped unless --force.
"""
from __future__ import annotations

import argparse
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import SFX  # noqa: E402

SR = 48000
TAU = 2 * np.pi


# ============================================================ basic helpers
def t_axis(dur: float) -> np.ndarray:
    return np.arange(int(dur * SR)) / SR


def note(n: str | float) -> float:
    """'A4' -> 440.0 ; numbers pass through."""
    if not isinstance(n, str):
        return float(n)
    names = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}
    semi = names[n[0]]
    i = 1
    while n[i] in "#b":
        semi += 1 if n[i] == "#" else -1
        i += 1
    octave = int(n[i:])
    return 440.0 * 2 ** ((semi + 12 * (octave - 4)) / 12)


def mix_into(buf: np.ndarray, sig: np.ndarray, at: float) -> None:
    i = int(at * SR)
    if i >= buf.shape[-1]:
        return
    n = min(sig.shape[-1], buf.shape[-1] - i)
    buf[..., i:i + n] += sig[..., :n]


def pan(mono: np.ndarray, p: float = 0.0) -> np.ndarray:
    """Equal-power pan, p in [-1, 1] -> (2, N)."""
    a = (p + 1) * np.pi / 4
    return np.stack([mono * np.cos(a), mono * np.sin(a)])


def filt(x: np.ndarray, lo: float | None = None, hi: float | None = None, order: int = 2,
         circular: bool = False) -> np.ndarray:
    """Zero-phase Butterworth-magnitude filter in the FFT domain (works on (..., N))."""
    n = x.shape[-1]
    pad = 0 if circular else int(0.3 * SR)
    xp = np.pad(x, [(0, 0)] * (x.ndim - 1) + [(0, pad)]) if pad else x
    f = np.fft.rfftfreq(xp.shape[-1], 1 / SR)
    g = np.ones_like(f)
    if lo:
        g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1e-3)) ** (2 * order))
    if hi:
        g *= 1 / np.sqrt(1 + (f / hi) ** (2 * order))
    y = np.fft.irfft(np.fft.rfft(xp, axis=-1) * g, n=xp.shape[-1], axis=-1)
    return y[..., :n]


def sweep_bandpass(x: np.ndarray, fc: np.ndarray, q: float = 1.5, nfft: int = 1024, hop: int = 128) -> np.ndarray:
    """Time-varying band-pass via STFT overlap-add: a Gaussian (in octaves) band centred on fc(t).

    Replaces a Chamberlin SVF whose band output kept a ~-10 dB shelf up to Nyquist, which
    turned white-noise sweeps into flat broadband hiss with no audible sweep.
    """
    n = len(x)
    fc = np.broadcast_to(np.asarray(fc, dtype=float), (n,))
    win = np.hanning(nfft + 1)[:-1]
    xp = np.pad(x, (nfft, 2 * nfft))
    fcp = np.pad(fc, (nfft, 2 * nfft), mode="edge")
    starts = np.arange(0, len(xp) - nfft, hop)
    frames = np.stack([xp[s:s + nfft] * win for s in starts])
    f = np.maximum(np.fft.rfftfreq(nfft, 1 / SR), 1.0)
    centre = np.clip(fcp[starts + nfft // 2], 20, SR / 2.5)
    sigma = 2 / np.log(2) * np.arcsinh(1 / (2 * q)) / 2.355       # FWHM (oct) of an RBJ band-pass of this Q
    g = np.exp(-0.5 * (np.log2(f[None, :] / centre[:, None]) / sigma) ** 2)
    yf = np.fft.irfft(np.fft.rfft(frames, axis=1) * g, n=nfft, axis=1) * win
    y = np.zeros(len(xp))
    norm = np.zeros(len(xp))
    for s, fr in zip(starts, yf):
        y[s:s + nfft] += fr
        norm[s:s + nfft] += win ** 2
    return (y / np.maximum(norm, 1e-6))[nfft:nfft + n]


def square_bl(freq_t: np.ndarray | float, n_samples: int, max_freq: float = SR / 2.3) -> np.ndarray:
    """Band-limited square (odd harmonics only, alias-free)."""
    f = np.broadcast_to(np.asarray(freq_t, dtype=float), (n_samples,))
    phase = np.cumsum(TAU * f / SR)
    y = np.zeros(n_samples)
    h = 1
    while np.max(f) * h < max_freq:
        y += np.sin(h * phase) / h
        h += 2
    return y * 4 / np.pi


def env_adsr(n: int, a: float, d: float, s: float, r: float, hold: float | None = None) -> np.ndarray:
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    h_n = int(hold * SR) if hold is not None else max(0, n - a_n - d_n - r_n)
    e = np.concatenate([
        np.linspace(0, 1, max(a_n, 1)) ** 0.8,
        np.linspace(1, s, max(d_n, 1)),
        np.full(h_n, s),
        np.linspace(s, 0, max(r_n, 1)) ** 1.5 if s > 0 else np.zeros(max(r_n, 1)),
    ])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def exp_decay(t: np.ndarray, tau: float, attack: float = 0.002) -> np.ndarray:
    return np.exp(-t / tau) * np.clip(t / attack, 0, 1)


def reverb(x: np.ndarray, decay: float = 1.2, wet: float = 0.25, predelay: float = 0.012,
           seed: int = 7, circular: bool = False, tone: float = 6000) -> np.ndarray:
    """Stereo FFT-convolution reverb with exponentially decaying noise IR. x: (2, N)."""
    rng = np.random.default_rng(seed)
    n_ir = int(decay * SR)
    t = np.arange(n_ir) / SR
    ir = rng.standard_normal((2, n_ir)) * np.exp(-6.9 * t / decay)
    ir = filt(ir, lo=150, hi=tone, order=1)
    ir = np.pad(ir, ((0, 0), (int(predelay * SR), 0)))
    ir /= np.sqrt(np.sum(ir ** 2, axis=1, keepdims=True)) + 1e-9
    n = x.shape[-1]
    if circular:
        L = n
        X = np.fft.rfft(x, axis=-1)
        H = np.fft.rfft(ir if ir.shape[-1] <= L else ir[:, :L], n=L, axis=-1)
        wet_sig = np.fft.irfft(X * H, n=L, axis=-1)
    else:
        L = n + ir.shape[-1]
        wet_sig = np.fft.irfft(np.fft.rfft(x, n=L, axis=-1) * np.fft.rfft(ir, n=L, axis=-1),
                               n=L, axis=-1)[:, :n]
    return x * (1 - wet * 0.5) + wet * wet_sig * 0.6


def finalize(x: np.ndarray, peak_db: float = -3.0, fade_in: float = 0.003, fade_out: float = 0.02,
             length: float | None = None) -> np.ndarray:
    if x.ndim == 1:
        x = pan(x)
    if length is not None:
        n = int(length * SR)
        x = np.pad(x, ((0, 0), (0, max(0, n - x.shape[1]))))[:, :n]
    x = x - np.mean(x, axis=1, keepdims=True)
    fi, fo = int(fade_in * SR), int(fade_out * SR)
    if fi:
        x[:, :fi] *= np.linspace(0, 1, fi)
    if fo:
        x[:, -fo:] *= np.linspace(1, 0, fo) ** 2
    pk = np.max(np.abs(x)) or 1.0
    return x * (10 ** (peak_db / 20) / pk)


def write_wav(path: Path, x: np.ndarray) -> None:
    data = (np.clip(x, -1, 1) * 32767).astype("<i2").T.copy()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


# ============================================================ instruments
def bell(freq: float, dur: float, decay: float = 0.9, bright: float = 1.0, seed: int = 0) -> np.ndarray:
    """Glassy struck bell / celesta: inharmonic partials with faster-decaying overtones."""
    t = t_axis(dur)
    partials = [(1.0, 1.0, 1.0), (2.0, 0.45, 0.6), (2.76, 0.30 * bright, 0.45),
                (4.07, 0.18 * bright, 0.3), (5.40, 0.12 * bright, 0.22), (8.93, 0.06 * bright, 0.12)]
    rng = np.random.default_rng(seed)
    y = np.zeros_like(t)
    for ratio, amp, dk in partials:
        f = freq * ratio * (1 + rng.uniform(-0.0015, 0.0015))
        if f > SR / 2.2:
            continue
        y += amp * np.sin(TAU * f * t + rng.uniform(0, TAU)) * exp_decay(t, decay * dk, 0.0015)
    # tiny strike transient
    y += 0.15 * rng.standard_normal(len(t)) * exp_decay(t, 0.003, 0.0005)
    return y


def saw_additive(freq_t: np.ndarray | float, n_samples: int, bright_t: np.ndarray, max_h: int = 24,
                 detune_cents: float = 0.0) -> np.ndarray:
    """Band-limited saw-ish tone with time-varying brightness (harmonic rolloff)."""
    f = np.broadcast_to(np.asarray(freq_t, dtype=float), (n_samples,)) * 2 ** (detune_cents / 1200)
    phase = np.cumsum(TAU * f / SR)
    y = np.zeros(n_samples)
    for h in range(1, max_h + 1):
        if np.max(f) * h > SR / 2.3:
            break
        y += np.sin(h * phase) / h * np.exp(-(h - 1) / np.maximum(bright_t, 0.3))
    return y


def brass(freq: float, dur: float, amp: float = 1.0, bright: float = 8.0, attack: float = 0.03,
          release: float = 0.12, vib: float = 0.0) -> np.ndarray:
    n = int((dur + release) * SR)
    t = np.arange(n) / SR
    e = env_adsr(n, attack, 0.08, 0.75, release, hold=max(0, dur - attack - 0.08))
    bright_t = 0.8 + bright * np.clip(t / (attack * 2.5), 0, 1) ** 0.7 * (0.6 + 0.4 * e)
    f = freq * (1 + vib * 0.006 * np.sin(TAU * 5.2 * t) * np.clip(t / 0.3, 0, 1))
    f = f * (1 - 0.02 * np.exp(-t / 0.02))           # lip "scoop" into pitch
    y = 0.6 * saw_additive(f, n, bright_t) + 0.4 * saw_additive(f, n, bright_t, detune_cents=7)
    return y * e * amp


def taiko(dur: float = 1.2, f0: float = 62.0, amp: float = 1.0, seed: int = 0) -> np.ndarray:
    t = t_axis(dur)
    rng = np.random.default_rng(seed)
    f = f0 * (1 + 1.3 * np.exp(-t / 0.025))
    body = np.sin(np.cumsum(TAU * f / SR)) * exp_decay(t, 0.38, 0.001)
    body += 0.35 * np.sin(np.cumsum(TAU * 1.58 * f / SR)) * exp_decay(t, 0.18, 0.001)
    slap = filt(rng.standard_normal(len(t)), lo=80, hi=900) * exp_decay(t, 0.03, 0.0005)
    return amp * np.tanh(1.6 * (body + 0.9 * slap))


def kick(dur: float = 0.5, f0: float = 52.0, amp: float = 1.0) -> np.ndarray:
    t = t_axis(dur)
    f = f0 * (1 + 2.2 * np.exp(-t / 0.018))
    y = np.sin(np.cumsum(TAU * f / SR)) * exp_decay(t, 0.16, 0.001)
    return amp * np.tanh(1.5 * y)


def snare_soft(dur: float = 0.35, amp: float = 1.0, seed: int = 0) -> np.ndarray:
    t = t_axis(dur)
    rng = np.random.default_rng(seed)
    noise = filt(rng.standard_normal(len(t)), lo=900, hi=5500) * exp_decay(t, 0.09, 0.002)
    tone = np.sin(TAU * 190 * t) * exp_decay(t, 0.05, 0.001)
    return amp * (0.75 * noise + 0.5 * tone)


def hat(dur: float = 0.08, amp: float = 1.0, seed: int = 0) -> np.ndarray:
    t = t_axis(dur)
    rng = np.random.default_rng(seed)
    return amp * filt(rng.standard_normal(len(t)), lo=6000, hi=12000) * exp_decay(t, 0.025, 0.001)


def epiano(freq: float, dur: float, amp: float = 1.0, seed: int = 0) -> np.ndarray:
    """Rhodes-ish electric piano: sine + soft FM tine + tremolo."""
    n = int((dur + 0.6) * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, TAU)
    mod = np.sin(TAU * freq * 1.0 * t) * (1.4 * np.exp(-t / 0.25) + 0.25)
    car = np.sin(TAU * freq * t + mod + ph)
    tine = 0.18 * np.sin(TAU * freq * 7.0 * t) * exp_decay(t, 0.05, 0.001)
    e = exp_decay(t, 1.6, 0.004) * env_adsr(n, 0.001, 0.0, 1.0, 0.5, hold=dur)
    trem = 1 + 0.12 * np.sin(TAU * 4.5 * t)
    return amp * (car + tine) * e * trem


def pluck(freq: float, dur: float = 0.8, amp: float = 1.0) -> np.ndarray:
    t = t_axis(dur)
    bright = 1.5 + 10 * np.exp(-t / 0.06)
    y = saw_additive(freq, len(t), bright, max_h=12) * exp_decay(t, 0.28, 0.002)
    return amp * y


def noise_burst(dur: float, lo: float, hi: float, tau: float, seed: int = 0, attack: float = 0.001) -> np.ndarray:
    t = t_axis(dur)
    rng = np.random.default_rng(seed)
    return filt(rng.standard_normal(len(t)), lo=lo, hi=hi) * exp_decay(t, tau, attack)


def clap(seed: int = 0) -> np.ndarray:
    """Hand clap: a few rapid noise bursts in a mid band."""
    rng = np.random.default_rng(seed)
    out = np.zeros(int(0.12 * SR))
    centre = rng.uniform(1000, 1800)
    for k, off in enumerate([0.0, 0.008, 0.017]):
        b = noise_burst(0.1, centre * 0.6, centre * 2.6, 0.012 if k < 2 else 0.03, seed=seed * 10 + k)
        mix_into(out[None, :], b[None, :], off)
    return out


# ============================================================ sound designs
def sfx_inspiring_chime():
    dur = 1.8
    out = np.zeros((2, int(dur * SR)))
    notes = ["C6", "E6", "G6", "B6", "D7", "G7"]
    for i, nm in enumerate(notes):
        b = bell(note(nm), dur, decay=0.9 - i * 0.06, bright=0.8, seed=i) * (0.85 - 0.06 * i)
        mix_into(out, pan(b, -0.5 + i * 0.2), 0.02 + i * 0.085)
    # soft pad bed for warmth
    t = t_axis(dur)
    pad = sum(np.sin(TAU * note(n) * t) for n in ["C5", "G5", "E6"]) * env_adsr(len(t), 0.3, 0.2, 0.6, 0.9)
    out += pan(0.12 * pad)
    # sparkles: tiny high pings scattered on top
    rng = np.random.default_rng(11)
    for k in range(14):
        f = rng.uniform(4000, 8500)
        at = 0.15 + rng.uniform(0, 1.1)
        tt = t_axis(0.25)
        s = np.sin(TAU * f * tt) * exp_decay(tt, 0.05, 0.001) * rng.uniform(0.05, 0.12)
        mix_into(out, pan(s, rng.uniform(-0.9, 0.9)), at)
    out = reverb(out, decay=1.6, wet=0.45)
    return finalize(out, fade_out=0.25, length=dur)


def sfx_backpack_thud():
    dur = 0.5
    t = t_axis(dur)
    f = 80 * (1 + 0.8 * np.exp(-t / 0.03))
    body = np.sin(np.cumsum(TAU * f / SR)) * exp_decay(t, 0.09, 0.004)
    rng = np.random.default_rng(3)
    fabric = filt(rng.standard_normal(len(t)), lo=120, hi=900) * exp_decay(t, 0.06, 0.006)
    rustle = filt(rng.standard_normal(len(t)), lo=1500, hi=4500) * exp_decay(t - 0.02, 0.05, 0.01) * (t > 0.02)
    zipper = np.zeros_like(t)
    for k in range(5):  # little buckle/zip jingles after impact
        mix_into(zipper[None, :], noise_burst(0.03, 3000, 8000, 0.004, seed=20 + k)[None, :] * 0.08, 0.04 + 0.018 * k)
    body = np.tanh(2.5 * body) / np.tanh(2.5)      # harmonics of the 80 Hz body -> audible on phones
    slap = np.pad(noise_burst(0.08, 200, 1600, 0.014, seed=4), (0, len(t)))[:len(t)]   # canvas slap on impact
    y = 1.0 * body + 1.3 * fabric + 2.5 * slap + 0.25 * rustle + zipper
    out = reverb(pan(y), decay=0.35, wet=0.12)
    return finalize(out, fade_out=0.08)


def sfx_laptop_startup():
    dur = 1.6
    n = int(dur * SR)
    t = np.arange(n) / SR
    chord = ["F3", "C4", "E4", "G4", "A4", "C5"]
    out = np.zeros((2, n))
    for i, nm in enumerate(chord):
        bright = 1.0 + 3.0 * np.clip(t / 0.9, 0, 1)
        for side, det in ((-0.6, -6), (0.6, 6)):
            v = saw_additive(note(nm), n, bright, max_h=10, detune_cents=det)
            out += pan(v * 0.12, side * (0.3 + 0.1 * i))
    env = np.clip(t / 0.75, 0, 1) ** 1.6 * np.where(t < 1.0, 1.0, np.exp(-(t - 1.0) / 0.25))
    out *= env
    # a soft high chime at the peak of the swell
    b = bell(note("C6"), 1.0, decay=0.6, bright=0.4) * 0.25
    mix_into(out, pan(b, 0.2), 0.62)
    out = filt(out, hi=5000, order=1)
    out = reverb(out, decay=1.4, wet=0.4)
    return finalize(out, fade_in=0.01, fade_out=0.3)


def sfx_page_flip():
    dur = 0.4
    t = t_axis(dur)
    rng = np.random.default_rng(5)
    x = rng.standard_normal(len(t))
    fc = 1200 + 4500 * np.sin(np.pi * np.clip(t / 0.3, 0, 1)) ** 1.2
    y = sweep_bandpass(x, fc, q=0.9)
    env = np.exp(-((t - 0.11) / 0.07) ** 2) + 0.55 * np.exp(-((t - 0.24) / 0.035) ** 2)
    crinkle = filt(rng.standard_normal(len(t)), lo=4000, hi=10000) * (rng.random(len(t)) < 0.02) * env * 3
    y = y * env + 0.2 * crinkle
    y = y + 0.35 * filt(y, lo=300, hi=1400)   # papery body so it isn't all fizz
    out = pan(y, 0.08)                         # width comes from the (decorrelated) reverb; no comb-filtering Haas copy
    out = reverb(out, decay=0.3, wet=0.1)
    return finalize(out, fade_out=0.05)


def sfx_door_chime():
    dur = 1.5
    out = np.zeros((2, int(dur * SR)))
    for i, (nm, at) in enumerate([("E6", 0.0), ("C6", 0.32)]):
        b = bell(note(nm), dur - at, decay=1.1, bright=0.9, seed=30 + i)
        b += 0.4 * bell(note(nm) * 2.005, dur - at, decay=0.5, bright=0.5, seed=40 + i)
        mix_into(out, pan(b, -0.25 if i == 0 else 0.25), at + 0.005)
    out = reverb(out, decay=1.0, wet=0.3)
    return finalize(out, fade_out=0.2)


def sfx_cash_register_ding():
    dur = 1.0
    out = np.zeros((2, int(dur * SR)))
    # mechanical clack: two sharp bursts + low drawer knock
    for k, at in enumerate([0.0, 0.028]):
        c = noise_burst(0.05, 1800, 7000, 0.006, seed=50 + k) * (1.0 if k == 0 else 0.7)
        mix_into(out, pan(c, -0.15), at)
    knock = taiko(0.15, f0=140, amp=0.5, seed=3)
    mix_into(out, pan(knock), 0.03)
    # bright ding
    # G6/D7 (was C7/G7: 95% of the energy sat in the harsh 2-5 kHz band)
    d = bell(note("G6"), 0.95, decay=0.8, bright=1.0, seed=55) + 0.4 * bell(note("D7"), 0.95, decay=0.4, bright=0.5, seed=56)
    mix_into(out, pan(d * 0.9, 0.1), 0.06)
    out = reverb(out, decay=0.7, wet=0.22)
    return finalize(out, fade_out=0.12)


def sfx_level_up_cut_short():
    dur = 0.9
    out = np.zeros((2, int(dur * SR)))
    seq = ["C5", "E5", "G5", "C6", "E6", "G6", "C7", "E7", "G7", "C8"]
    step = 0.085
    for i, nm in enumerate(seq):
        f = note(nm)
        n = int(0.22 * SR)
        tt = np.arange(n) / SR
        v = saw_additive(f, n, 2.5 + 0 * tt, max_h=8) * exp_decay(tt, 0.09, 0.002)   # square-ish chip lead
        v += 0.5 * np.sin(TAU * f * 2 * tt) * exp_decay(tt, 0.05, 0.001)
        mix_into(out, pan(v * 0.5, -0.4 + 0.08 * i), i * step)
    # rising shimmer underneath
    t = t_axis(dur)
    sweep = np.sin(np.cumsum(TAU * (400 + 1800 * (t / dur) ** 2) / SR)) * 0.12 * (t / dur)
    out += pan(sweep)
    out = reverb(out, decay=0.6, wet=0.2)
    # abrupt cut (record-stop feel): tiny 4 ms fade so it doesn't click
    return finalize(out, fade_out=0.004, length=dur)


def sfx_boss_wave_music():
    dur = 9.0
    bpm = 140
    beat = 60 / bpm
    n = int(dur * SR)
    out = np.zeros((2, n))
    t = np.arange(n) / SR
    # drone + tension tremolo strings
    drone = 0.35 * saw_additive(note("D2"), n, 2.0 + 0 * t, max_h=10) * np.clip(t / 1.0, 0, 1)
    out += pan(filt(drone, hi=600))
    trem = (0.5 + 0.5 * np.sign(np.sin(TAU * 12 * t))) * 0.5 + 0.5
    for nm, p in (("A4", -0.5), ("Bb4", 0.5)):
        s = saw_additive(note(nm), n, 3.0 + 0 * t, max_h=10) * trem * np.clip((t - 1.5) / 3.0, 0, 1) * 0.08
        out += pan(filt(s, lo=300, hi=4000), p)
    # taiko pattern: big hits on 1, quick doubles, building density
    hits = []
    nbeats = int(dur / beat)
    for b in range(nbeats):
        bt = b * beat
        if bt >= 18 * beat - 0.01:      # leave space for the final "DUN!" hit
            break
        if b % 4 == 0:
            hits.append((bt, 1.0, 58))
        elif b % 4 == 2:
            hits.append((bt, 0.8, 66))
        if b >= 8 and b % 2 == 1:
            hits += [(bt, 0.5, 80), (bt + beat / 2, 0.45, 84)]
        if b >= 16:
            hits.append((bt + beat / 2, 0.55, 74))
    for k, (at, a, f0) in enumerate(hits):
        mix_into(out, pan(taiko(1.0, f0=f0, amp=a, seed=k), (-0.3, 0.3)[k % 2] * (f0 > 70)), at)
    # brass stabs, rising chord sequence (Dm, Bb, C, C#dim -> D!)
    stabs = [
        (2 * beat * 2, ["D3", "F3", "A3", "D4"]),
        (2 * beat * 3, ["D3", "F3", "A3", "D4"]),
        (2 * beat * 4, ["Bb2", "D3", "F3", "Bb3"]),
        (2 * beat * 5, ["Bb2", "D3", "F3", "Bb3"]),
        (2 * beat * 6, ["C3", "E3", "G3", "C4"]),
        (2 * beat * 6 + beat * 1.5, ["C3", "E3", "G3", "C4"]),
        (2 * beat * 7, ["C#3", "E3", "G3", "Bb3"]),
        (2 * beat * 7 + beat, ["C#3", "E3", "G3", "C#4"]),
        (2 * beat * 8, ["D3", "F3", "A3", "D4", "F4", "A4"]),
        (2 * beat * 8 + beat * 0.75, ["Eb3", "G3", "Bb3", "Eb4", "G4"]),
        (2 * beat * 9, ["E3", "G#3", "B3", "E4", "G#4", "B4"]),
    ]
    for i, (at, chord) in enumerate(stabs):
        if at > dur - 0.5:
            break
        length = 0.22 if i < len(stabs) - 1 else 1.4
        for j, nm in enumerate(chord):
            v = brass(note(nm), length, amp=0.16, bright=9, attack=0.02, release=0.15 if i < len(stabs) - 1 else 0.8, vib=1.0 if length > 1 else 0)
            mix_into(out, pan(v, -0.35 + 0.7 * j / max(1, len(chord) - 1)), at)
    # comedic final "DUN!" octave hit + cymbal swell into it
    final_at = stabs[-1][0]
    if final_at < dur:
        mix_into(out, pan(taiko(1.6, f0=50, amp=1.3, seed=99)), final_at)
        rng = np.random.default_rng(9)
        sw = t_axis(2.0)
        cym = filt(rng.standard_normal(len(sw)), lo=5000, hi=14000) * (sw / 2.0) ** 3 * 0.25
        mix_into(out, np.stack([cym, np.roll(cym, 90)]), final_at - 2.0)
        crash = noise_burst(2.5, 3000, 13000, 0.7, seed=77) * 0.25
        mix_into(out, np.stack([crash, np.roll(crash, 70)]), final_at)
    out = reverb(out, decay=1.8, wet=0.28, tone=5000)
    out = np.tanh(out / (np.max(np.abs(out)) * 0.8)) # glue / mild saturation
    return finalize(out, fade_in=0.01, fade_out=0.4, length=dur)


def sfx_xp_pop():
    dur = 0.35
    out = np.zeros((2, int(dur * SR)))
    for i, (f0, f1, at, a) in enumerate([(520, 1250, 0.0, 1.0), (1050, 1900, 0.07, 0.6)]):
        n = int(0.16 * SR)
        tt = np.arange(n) / SR
        f = f0 + (f1 - f0) * (1 - np.exp(-tt / 0.03))
        v = np.sin(np.cumsum(TAU * f / SR)) + 0.25 * np.sin(2 * np.cumsum(TAU * f / SR))
        v *= exp_decay(tt, 0.05, 0.002) * a
        mix_into(out, pan(v, -0.15 + 0.3 * i), at)
    # sparkle tail
    b = bell(note("E7"), 0.25, decay=0.25, bright=0.3, seed=60) * 0.25
    mix_into(out, pan(b, 0.3), 0.08)
    out = reverb(out, decay=0.4, wet=0.18)
    return finalize(out, fade_out=0.05)


def sfx_whoosh():
    dur = 0.45
    t = t_axis(dur)
    rng = np.random.default_rng(8)
    x = rng.standard_normal(len(t))
    prog = t / dur
    fc = 350 + 2300 * np.sin(np.pi * prog ** 0.8) ** 2   # peaks ~2.6 kHz: airy without sitting in the 3-5 kHz harsh zone
    y = sweep_bandpass(x, fc, q=1.1)
    env = np.sin(np.pi * np.clip(prog, 0, 1) ** 0.7) ** 2
    y *= env
    sub = np.sin(np.cumsum(TAU * (90 + 60 * prog) / SR)) * env * 0.25
    p = -0.8 + 1.6 * prog
    out = np.stack([y * np.cos((p + 1) * np.pi / 4), y * np.sin((p + 1) * np.pi / 4)]) + pan(sub)
    return finalize(out, fade_in=0.01, fade_out=0.05)


def sfx_heartbeat():
    dur = 4.0
    out = np.zeros(int(dur * SR))
    period = 60 / 64

    def thump(amp, f0):
        tt = t_axis(0.35)
        f = f0 * (1 + 0.6 * np.exp(-tt / 0.02))
        return amp * np.tanh(2 * np.sin(np.cumsum(TAU * f / SR)) * exp_decay(tt, 0.07, 0.006))

    at = 0.08
    while at < dur - 0.4:
        mix_into(out[None, :], thump(1.0, 58)[None, :], at)
        mix_into(out[None, :], thump(0.65, 50)[None, :], at + 0.24)
        at += period
    low = filt(out, hi=220, order=2)
    # saturated upper-harmonic "knock" so the beat still reads on phone speakers (which drop < ~250 Hz)
    knock = filt(np.tanh(5 * low / (np.max(np.abs(low)) + 1e-9)), lo=180, hi=800, order=2)
    out = low + 1.5 * knock * np.max(np.abs(low))
    out = reverb(pan(out), decay=0.5, wet=0.15, tone=1500)
    return finalize(out, fade_out=0.2)


def sfx_keyboard_typing():
    dur = 3.0
    out = np.zeros((2, int(dur * SR)))
    rng = np.random.default_rng(12)
    at = 0.03
    k = 0
    while at < dur - 0.12:
        space = rng.random() < 0.12
        click = noise_burst(0.05, 2500 if not space else 1200, 9000, 0.006 if not space else 0.01, seed=100 + k)
        thock = np.sin(TAU * rng.uniform(260, 420) * t_axis(0.04)) * exp_decay(t_axis(0.04), 0.008, 0.0005) * 0.5
        c = np.zeros(len(click))
        c[:] = click
        c[: len(thock)] += thock
        rel = noise_burst(0.02, 3000, 9000, 0.003, seed=500 + k) * 0.35  # key release tick
        a = rng.uniform(0.45, 0.85) * (1.3 if space else 1.0)
        p = rng.uniform(-0.35, 0.35)
        mix_into(out, pan(c * a, p), at)
        mix_into(out, pan(rel * a, p), at + rng.uniform(0.045, 0.07))
        at += rng.uniform(0.07, 0.17) + (0.35 if rng.random() < 0.07 else 0.0)
        k += 1
    out = reverb(out, decay=0.25, wet=0.12)
    out = np.tanh(3.0 * out / np.max(np.abs(out)))   # tame outlier transients -> more even clicks
    return finalize(out, fade_out=0.08)


def sfx_low_stamina_beep():
    dur = 1.2
    out = np.zeros((2, int(dur * SR)))
    for i, at in enumerate([0.0, 0.42]):
        n = int(0.26 * SR)
        tt = np.arange(n) / SR
        f = note("A5") * (1 - 0.06 * (tt / 0.26))           # slight droop = "uh-oh"
        ph = np.cumsum(TAU * f / SR)
        v = square_bl(f, n, max_freq=5000) * 0.35 + np.sin(ph) * 0.6 + 0.25 * np.sin(ph * 1.5)   # alias-free
        v = filt(v, hi=4000)
        v *= env_adsr(n, 0.006, 0.05, 0.8, 0.06)
        mix_into(out, pan(v), at)
    out = reverb(out, decay=0.5, wet=0.2)
    return finalize(out, fade_out=0.1)


def sfx_crowd_cheer():
    dur = 4.0
    n = int(dur * SR)
    t = np.arange(n) / SR
    rng = np.random.default_rng(21)
    swell = np.clip(t / 0.35, 0, 1) ** 0.6 * np.where(t > 2.6, np.exp(-(t - 2.6) / 0.6), 1.0)
    out = np.zeros((2, n))
    # crowd roar: noise through vowel-ish formant bands, slowly modulated
    for ch in range(2):
        base = rng.standard_normal(n)
        roar = (filt(base, lo=500, hi=900) * 1.0 + filt(base, lo=1000, hi=1500) * 0.6 +
                filt(base, lo=2300, hi=3200) * 0.3 + filt(base, lo=150, hi=400) * 0.4)
        mod = 1 + 0.25 * filt(rng.standard_normal(n), hi=6, order=1) * 30
        out[ch] += roar * np.clip(mod, 0.4, 1.6) * swell * 0.8
    # individual "woo!" voices: buzzy glottal tone through formants with upward glide
    for v in range(14):
        vd = rng.uniform(0.5, 1.4)
        tt = t_axis(vd)
        f0 = rng.uniform(170, 330)
        glide = f0 * (1 + 0.45 * np.sin(np.pi * np.clip(tt / vd, 0, 1)) ** 0.8)
        src = saw_additive(glide, len(tt), 4 + 0 * tt, max_h=20)
        voice = filt(src, lo=600, hi=1300) + 0.5 * filt(src, lo=2200, hi=3000)
        voice *= np.sin(np.pi * tt / vd) ** 1.5 * rng.uniform(0.25, 0.5)
        mix_into(out, pan(voice, rng.uniform(-0.8, 0.8)), rng.uniform(0.1, 2.6))
    # claps: dense random claps
    for k in range(int(dur * 26)):
        at = rng.uniform(0.15, dur - 0.3)
        a = rng.uniform(0.15, 0.4) * (1.0 if at < 2.8 else 0.5)
        mix_into(out, pan(clap(seed=k) * a, rng.uniform(-0.9, 0.9)), at)
    # a couple of whistles
    for at in (0.6, 1.9):
        wd = 0.6
        tt = t_axis(wd)
        f = 2200 + 600 * np.sin(np.pi * tt / wd)
        w = np.sin(np.cumsum(TAU * f / SR)) * np.sin(np.pi * tt / wd) * 0.15
        mix_into(out, pan(w, rng.uniform(-0.6, 0.6)), at)
    out = reverb(out, decay=1.3, wet=0.35, tone=5000)
    return finalize(out, fade_in=0.02, fade_out=0.5)


def sfx_mouse_click():
    dur = 0.15
    out = np.zeros((2, int(dur * SR)))
    for k, (at, a) in enumerate([(0.0, 1.0), (0.055, 0.55)]):
        tt = t_axis(0.04)
        c = noise_burst(0.04, 2000, 9000, 0.0025, seed=300 + k) + \
            0.6 * np.sin(TAU * 3200 * tt) * exp_decay(tt, 0.004, 0.0003)
        mix_into(out, pan(c * a, 0.05), at)
    return finalize(out, fade_in=0.0005, fade_out=0.02)


def sfx_quest_complete_fanfare():
    dur = 3.0
    out = np.zeros((2, int(dur * SR)))
    # pickup triplet then big held major chord: da-da-da DAAA (C major, up to G)
    trip = 0.11
    lead = [("G4", 0.0, trip * 0.9), ("G4", trip, trip * 0.9), ("G4", 2 * trip, trip * 0.9),
            ("C5", 3 * trip, 0.25), ("E5", 3 * trip + 0.27, 0.12), ("G5", 3 * trip + 0.41, 1.9)]
    for i, (nm, at, ln) in enumerate(lead):
        v = brass(note(nm), ln, amp=0.5, bright=10, attack=0.015, release=0.25 if ln < 1 else 0.7, vib=1.0 if ln > 1 else 0)
        mix_into(out, pan(v, -0.1), at)
        v2 = brass(note(nm) / 2, ln, amp=0.25, bright=7, attack=0.02, release=0.25 if ln < 1 else 0.7)
        mix_into(out, pan(v2, 0.15), at)
    chord_at = 3 * trip + 0.41
    for j, nm in enumerate(["C3", "G3", "C4", "E4", "G4", "C5", "E5"]):
        v = brass(note(nm), 1.9, amp=0.13, bright=7, attack=0.04, release=0.7, vib=0.6)
        mix_into(out, pan(v, -0.6 + 1.2 * j / 6), chord_at)
    # timpani roll into the chord + big hit
    for k in range(10):
        mix_into(out, pan(taiko(0.4, f0=98, amp=0.15 + 0.04 * k, seed=200 + k), 0.0), k * 0.033)
    mix_into(out, pan(taiko(1.5, f0=65, amp=0.9, seed=250)), chord_at)
    # sparkles + crash
    for i, nm in enumerate(["C7", "E7", "G7", "C8"]):
        b = bell(note(nm), 1.2, decay=0.5, bright=0.4, seed=260 + i) * 0.18
        mix_into(out, pan(b, -0.6 + 0.4 * i), chord_at + 0.05 + i * 0.07)
    crash = noise_burst(2.4, 4000, 14000, 0.7, seed=270) * 0.18
    mix_into(out, np.stack([crash, np.roll(crash, 60)]), chord_at)
    out = reverb(out, decay=1.8, wet=0.32)
    return finalize(out, fade_out=0.35, length=dur)


def bgm_lofi():
    bpm = 80                       # 16 bars @ 80 BPM = exactly 48.0 s (seamless loop)
    beat = 60 / bpm
    bar = 4 * beat
    bars = 16
    L = int(round(bars * bar * SR))
    tail = int(3 * SR)
    out = np.zeros((2, L + tail))
    swing = 0.035
    # Dm9 - G13 - Cmaj9 - Am9 (voicings in pentatonic-friendly territory)
    prog = [["D3", "F3", "A3", "C4", "E4"],
            ["G2", "F3", "B3", "E4", "A4"],
            ["C3", "E3", "G3", "B3", "D4"],
            ["A2", "G3", "C4", "E4", "B4"]]
    rng = np.random.default_rng(42)
    # --- electric piano chords (strum slightly, push on "and" of 4 every other bar)
    for b in range(bars):
        chord = prog[b % 4]
        hits = [(0.0, 2.2 * beat, 0.9), (2.5 * beat + swing, 1.4 * beat, 0.55)]
        for hi, (off, ln, vel) in enumerate(hits):
            for j, nm in enumerate(chord):
                v = epiano(note(nm), ln, amp=0.085 * vel * rng.uniform(0.85, 1.05), seed=b * 10 + j + hi)
                mix_into(out, pan(v, -0.25 + 0.5 * j / 4), b * bar + off + j * 0.012)
        # bass
        root = note(chord[0]) / 2 if note(chord[0]) > 80 else note(chord[0])
        n = int(1.8 * beat * SR)
        tt = np.arange(n) / SR
        bass = (np.sin(TAU * root * tt) + 0.2 * np.sin(TAU * 2 * root * tt)) * env_adsr(n, 0.01, 0.2, 0.7, 0.25)
        mix_into(out, pan(bass * 0.22), b * bar)
        mix_into(out, pan(bass[: int(0.9 * beat * SR)] * 0.15 * env_adsr(int(0.9 * beat * SR), 0.01, 0.1, 0.6, 0.2)), b * bar + 3 * beat + swing)
    # --- pentatonic pluck melody (C major pentatonic), sparse, phrase repeats with variation
    penta = ["C5", "D5", "E5", "G5", "A5", "C6", "D6"]
    phrase = [(0.5, 4), (1.0, 3), (1.5, 2), (3.0, 1), (4.5, 2), (5.0, 3), (6.0, 4), (7.5, 5),
              (8.5, 4), (9.0, 2), (10.0, 1), (12.0, 0), (12.5, 2), (13.5, 3), (14.5, 1)]
    for rep in range(4):
        if rep == 0:
            continue                       # leave room: melody enters at bar 5
        for k, (pos, idx) in enumerate(phrase):
            if rep == 2 and k % 3 == 1:
                continue
            i2 = idx + (1 if (rep == 3 and k % 4 == 0 and idx < 6) else 0)
            at = rep * 4 * bar + pos * beat + (swing if (pos * 2) % 2 == 1 else 0)
            p = pluck(note(penta[i2]), 0.9, amp=0.07 * rng.uniform(0.8, 1.0))
            mix_into(out, pan(p, 0.35), at)
            mix_into(out, pan(p * 0.35, -0.4), at + 0.75 * beat)   # dotted echo
    # --- drums: soft kick / snare / hats with swing
    for b in range(bars):
        base = b * bar
        for kb in ([0.0, 1.75, 2.5] if b % 2 == 0 else [0.0, 2.5, 3.25]):
            mix_into(out, pan(kick(0.45, amp=0.32)), base + kb * beat)
        for sb in (1.0, 3.0):
            mix_into(out, pan(snare_soft(0.3, amp=0.12, seed=b * 2 + int(sb)), 0.05), base + sb * beat + 0.01)
        for h in range(8):
            off = h * 0.5 * beat + (swing if h % 2 else 0)
            mix_into(out, pan(hat(0.08, amp=(0.045 if h % 2 else 0.065) * rng.uniform(0.7, 1.0), seed=b * 8 + h), -0.2), base + off)
    # wrap tails around for a seamless loop
    out[:, :tail] += out[:, L:L + tail]
    out = out[:, :L]
    # vinyl: hiss + sparse crackle (no tails, so loop-safe)
    hiss = filt(rng.standard_normal((2, L)), lo=1500, hi=9000, circular=True) * 0.006
    crack = np.zeros((2, L))
    idx = rng.integers(0, L - 50, size=int(48 * 6))
    for i in idx:
        c = rng.uniform(0.02, 0.08) * rng.choice([-1, 1])
        crack[:, i:i + 3] += c * np.array([1.0, -0.6, 0.3])
    crack = filt(crack, lo=800, hi=7000, circular=True)
    out = out + hiss + crack
    # lo-fi tone: gentle low-pass + circular reverb (seamless) + soft saturation
    out = reverb(out, decay=1.5, wet=0.22, circular=True, tone=4000)
    out = filt(out, lo=35, hi=5200, order=1, circular=True)
    out = np.tanh(out * 2.0) / 2.0
    out = out - np.mean(out, axis=1, keepdims=True)
    pk = np.max(np.abs(out))
    return out * (10 ** (-9 / 20) / pk)   # quiet bed; no fades: it must loop seamlessly


SOUNDS = {
    "inspiring_chime": sfx_inspiring_chime,
    "backpack_thud": sfx_backpack_thud,
    "laptop_startup": sfx_laptop_startup,
    "page_flip": sfx_page_flip,
    "door_chime": sfx_door_chime,
    "cash_register_ding": sfx_cash_register_ding,
    "level_up_cut_short": sfx_level_up_cut_short,
    "boss_wave_music": sfx_boss_wave_music,
    "xp_pop": sfx_xp_pop,
    "whoosh": sfx_whoosh,
    "heartbeat": sfx_heartbeat,
    "keyboard_typing": sfx_keyboard_typing,
    "low_stamina_beep": sfx_low_stamina_beep,
    "crowd_cheer": sfx_crowd_cheer,
    "mouse_click": sfx_mouse_click,
    "quest_complete_fanfare": sfx_quest_complete_fanfare,
    "bgm_lofi": bgm_lofi,
}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true", help="regenerate even if the file exists")
    ap.add_argument("--only", nargs="+", default=None, help="subset of sound names (without .wav)")
    args = ap.parse_args()
    SFX.mkdir(parents=True, exist_ok=True)
    names = args.only or list(SOUNDS)
    for name in names:
        path = SFX / f"{name}.wav"
        if path.exists() and not args.force:
            print(f"skip {path.name} (exists)")
            continue
        x = SOUNDS[name]()
        write_wav(path, x)
        pk = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
        rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)
        print(f"wrote {path.name:30s} {x.shape[1] / SR:6.2f}s  peak {pk:5.1f} dBFS  rms {rms:5.1f} dBFS")


if __name__ == "__main__":
    main()
