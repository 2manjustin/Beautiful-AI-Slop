"""sound_kit.py - every sound is synthesised here (numpy only, no samples), so the user owns all of it.

    effect(name, **options)            -> 48 kHz stereo float array (n, 2);   names in EFFECTS
    music(style, length, **options)    -> same;  style lofi | boss | piano | violin | organ, variant="A"|"B", key=semitones, seed=, bpm=, peak= (piano)
    mix(cues, voices, length, out)     -> wav + info dict. See mix() for the cue and voice fields. Voices may be missing.
Deterministic: same options (and seed) = same samples.
"""
import functools, hashlib, os, re, subprocess, tempfile, zlib
import numpy as np

SR = 48000
TAU = 2 * np.pi


# ------------------------------------------------------------------ basics
def _rng(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def _n(s): return int(round(s * SR))
def _t(s): return np.arange(_n(s)) / SR
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def db(x): return 10 ** (x / 20)
def st(x, pan=0.0):
    """mono -> stereo, constant power pan -1..1"""
    a = (pan + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.2
def fades(x, i=.002, o=.005):
    x = x.copy(); a, b = min(_n(i), len(x)), min(_n(o), len(x))
    if a: x[:a] *= (.5 - .5 * np.cos(np.pi * np.arange(a) / a)).reshape((-1,) + (1,) * (x.ndim - 1))
    if b: x[-b:] *= (.5 + .5 * np.cos(np.pi * np.arange(1, b + 1) / b)).reshape((-1,) + (1,) * (x.ndim - 1))
    return x
def put(buf, x, t, g=1.0):
    i = _n(t); j = max(0, -i); i = max(i, 0); n = min(len(x) - j, len(buf) - i)
    if n > 0: buf[i:i + n] += g * x[j:j + n]
def filt(x, *stages, pad=.25):
    """causal filters. stages: ("lp",f[,order]) ("hp",f[,order]) ("bp",f,q) ("pk",f,q,dB) ("res",[(f,q,gain)..])"""
    m = len(x) + _n(pad); n = 1 << int(np.ceil(np.log2(m)))
    s = 1j * np.fft.rfftfreq(n, 1 / SR); H = np.ones(len(s), complex)
    def so(kind, f, q):
        u = s / f; d = u * u + u / q + 1
        return {"lp": 1, "hp": u * u, "bp": u / q}[kind] / d
    for k, *a in stages:
        if k in ("lp", "hp"):
            o = a[1] if len(a) > 1 else 2
            for i in range(o // 2): H *= so(k, a[0], 1 / (2 * np.cos(np.pi * (2 * i + 1) / (2 * o))))
        elif k == "bp": H *= so("bp", a[0], a[1])
        elif k == "pk": H *= 1 + (db(a[2]) - 1) * so("bp", a[0], a[1])
        elif k == "res": H *= sum(g * so("bp", f, q) for f, q, g in a[0])
    H = H if x.ndim == 1 else H[:, None]
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * H, n, axis=0)[:len(x)]
def noise(r, n): return r.standard_normal(n)
def slow(r, n, rate, lo=-1, hi=1):
    """smooth random curve"""
    k = max(4, int(n / SR * rate) + 4); p = r.uniform(lo, hi, k); u = np.arange(n) / SR * rate
    i = u.astype(int); f = u - i; f = f * f * (3 - 2 * f)
    return p[np.minimum(i, k - 1)] * (1 - f) + p[np.minimum(i + 1, k - 1)] * f
def _blep(ph, dt):
    y = np.zeros_like(ph); a = ph < dt; u = ph[a] / dt[a]; y[a] = 2 * u - u * u - 1
    b = ph > 1 - dt; u = (ph[b] - 1) / dt[b]; y[b] = u * u + 2 * u + 1
    return y
def saw(f, n=None, p0=0.0):
    f = np.full(n, float(f)) if np.isscalar(f) else f
    dt = f / SR; ph = (p0 + np.cumsum(dt)) % 1
    return 2 * ph - 1 - _blep(ph, dt)
def pulse(f, n=None, duty=.5, p0=0.0):
    return .5 * (saw(f, n, p0) - saw(f, n, p0 + 1 - duty))
def modes(tab, s, r=None):
    """struck body: (freq, T60, amp)"""
    t = _t(s); y = np.zeros(len(t))
    for f, d, a in tab:
        if f < 20000: y += a * np.exp(-6.9 * t / d) * np.sin(TAU * f * t + (r.uniform(0, .6) if r is not None else 0))
    return y
def chirp(f): return np.sin(TAU * np.cumsum(f) / SR)

@functools.lru_cache(32)
def _ir(t60, bright, pre, seed):
    r = _rng("ir", seed, t60); n = _n(t60 * 1.15); t = np.arange(n) / SR; out = np.zeros((n + _n(pre), 2))
    for c in range(2):
        for lo, hi, k in ((90, 500, 1.1), (500, 2200, 1.0), (2200, bright, .55)):
            out[_n(pre):, c] += filt(noise(r, n), ("hp", lo), ("lp", hi)) * np.exp(-6.9 * t / (t60 * k))
        for _ in range(9): out[_n(pre * .3 + r.uniform(.004, .045)), c] += r.uniform(-1, 1) * 3
    out = fades(out, 0, .05)
    return out / np.sqrt((out ** 2).sum(0))
def reverb(x, wet=.2, t60=1.4, bright=7000, pre=.015, seed=0, tail=False):
    if x.ndim == 1: x = st(x)
    h = _ir(t60, bright, pre, seed); m = len(x) + len(h); n = 1 << int(np.ceil(np.log2(m)))
    w = np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(h, n, axis=0), n, axis=0)
    k = m if tail else len(x); y = np.zeros((k, 2)); y[:len(x)] = x
    return y + wet * w[:k]
def tape(x, r, wow=.7, drive=1.2, top=9000, hiss=-86):
    """wow and flutter, soft saturation, dull top, hiss"""
    n = len(x); t = np.arange(n) / SR
    d = wow * (.0009 * (1 - np.cos(TAU * .55 * t)) + .0006 * (slow(r, n, 1.3) + 1) + .00004 * (1 + np.sin(TAU * 7.3 * t)))
    d *= np.minimum(1, t / .3)
    y = np.stack([np.interp(t - d, t, x[:, c]) for c in range(2)], 1)
    y = np.tanh(y * drive + .06) - np.tanh(.06)
    y = filt(y, ("hp", 32), ("lp", top), ("pk", 110, .8, 1.5)) / drive
    return y + db(hiss) * filt(noise(r, (n, 2)), ("hp", 400), ("lp", 9000))

# loudness (BS.1770 weighting) -------------------------------------------------
def kw(x): return filt(x if x.ndim == 2 else x[:, None], ("hp", 38), ("pk", 4500, .5, 1.5), ("pk", 9000, .4, 3.0))
def lk(x, win=.4, hop=.01):
    """K-weighted level in dB on a grid of hop seconds, window centred"""
    e = np.concatenate([[0], np.cumsum((kw(x) ** 2).sum(1))]); n = len(x); c = np.arange(0, n, _n(hop)); w = _n(win) // 2
    a, b = np.maximum(c - w, 0), np.minimum(c + w, n)
    return -.691 + 10 * np.log10((e[b] - e[a]) / (2 * w) + 1e-12)
def level(x, target=-20.0, win=.1, peak=.95):
    """scale so that the loudest `win` seconds reach target; never above peak"""
    x = x * db(target - lk(x, win).max()); p = np.abs(x).max()
    return x * min(1, peak / p)


# ------------------------------------------------------------------ effects
def fx_sizzle(length=5.0, seed=1, density=1.0, r=None):
    n = _n(length); out = np.zeros((n, 2)); sw = .75 + .25 * slow(r, n, .9)
    for c in range(2):
        fizz = np.zeros(n)
        for f, q, a, rate in ((2300, 2.2, .9, 170), (4100, 2.5, 1.0, 900), (6900, 2, .8, 2200), (1100, 2, 1.3, 60), (520, 2, 1.2, 14)):
            k = r.poisson(rate * density * length); im = np.zeros(n)
            np.add.at(im, r.integers(0, n, k), (.25 + r.pareto(3.2, k)) * r.choice([-1, 1], k))
            fizz += a * filt(np.clip(im, -2.2, 2.2), ("bp", f * r.uniform(.95, 1.05), q)) * 6
        hiss = filt(noise(r, n), ("hp", 2500), ("lp", 9500)) * (.5 + .22 * slow(r, n, 11)) * .3
        out[:, c] = (fizz + hiss) * sw
    return fades(filt(out, ("hp", 300), ("lp", 8000)), .05, .08)

def fx_hum(length=5.0, seed=1, r=None):
    n = _n(length); t = _t(length); y = np.zeros(n)
    for h in range(1, 26):
        a = (1.0 if h == 1 else .55 / h ** .9) * (1.25 if h % 2 == 0 else 1)
        y += a * np.sin(TAU * 120 * h * t + r.uniform(0, 6)) * (1 + .12 * slow(r, n, 3 + h * .3))
    y += .35 * np.sin(TAU * 60 * t); buzz = filt(np.abs(np.sin(TAU * 60 * t)) ** 14 * noise(r, n), ("bp", 3200, .8)) * .5
    y = (filt(y, ("lp", 1500)) + buzz) * (1 + .05 * slow(r, n, 9))
    return fades(reverb(st(y), .15, .5), .08, .08)

def fx_pencil(length=5.0, seed=1, speed=1.0, r=None):
    """groups of quick strokes like handwriting: symbols, small pauses, dots"""
    n = _n(length); y = np.zeros(n); t = .0; k = 0; word = r.integers(4, 9)
    while t < length - .06:
        dot = r.random() < .1; d = (.02 if dot else r.uniform(.045, .13)) / speed; m = _n(d); u = np.arange(m) / m
        v = np.sin(np.pi * u ** r.uniform(.6, 1.1)) ** .7
        grain = np.interp(np.cumsum(v) * r.uniform(.05, .09), np.arange(m), np.abs(noise(r, m)))     # paper tooth: rate follows hand speed
        s = noise(r, m) * v * (.25 + grain) * r.uniform(.5, 1)
        fc = r.uniform(1700, 3300)
        s = filt(np.concatenate([s, np.zeros(_n(.03))]), ("res", [(fc, 1.1, 1), (fc * 2.1, 1.3, .55), (640, 4, .5), (310, 4, .4)]))
        put(y, s, t)
        tap = modes([(420, .02, .5), (980, .015, .5), (2600, .01, .4)], .03) * r.uniform(.15, .5) * (2.2 if dot else 1)
        put(y, fades(tap, .0004, .005), t); t += d + r.uniform(.008, .04) / speed; k += 1
        if k >= word: t += r.uniform(.07, .2) / speed; k = 0; word = r.integers(4, 9)
    return fades(reverb(st(filt(y, ("hp", 180), ("lp", 11000)), .08), .1, .35), .002, .03)

def fx_chime(length=2.6, seed=1, notes=(76, 72), gap=.62, r=None):
    y = np.zeros(_n(length))
    for i, m in enumerate(notes):
        f = hz(m)
        tab = [(f, 2.2, 1), (f * 1.003, 1.9, .5), (f * 2.0, 1.1, .32), (f * 2.76, .7, .42), (f * 5.40, .3, .3), (f * 8.93, .12, .18)]
        s = modes(tab, min(length - i * gap, 2.4), r); s[:_n(.02)] += filt(noise(r, _n(.02)), ("bp", 1900, 1)) * np.exp(-_t(.02) / .003) * .8
        put(y, fades(s, .0008, .2), i * gap)
    return fades(reverb(st(filt(y, ("pk", 3300, .6, -6))), .22, .9), 0, .15)

def fx_phone(length=3.0, seed=1, on=1.05, off=.45, r=None):
    """two gongs hit in turn by a clapper, about 24 hits a second"""
    n = _n(length); hit = np.zeros((2, n)); body = np.zeros(n); t = 0.; k = 0
    while t < length - .05:
        if (t % (on + off)) < on:
            a = r.uniform(.75, 1); put(hit[k % 2], np.array([a]), t)
            put(body, filt(noise(r, _n(.02)) * np.exp(-_t(.02) / .002), ("res", [(700, 3, 1), (2600, 2, 1)])), t, .35 * a); k += 1
        t += 1 / 24.0 + r.normal(0, .0012)
    y = body
    for g, f in ((0, 1130.), (1, 1420.)):
        tab = [(f, .75, .8), (f * 1.006, .7, .5), (f * 2.18, .5, 1), (f * 2.19, .5, .5), (f * 3.62, .32, .8), (f * 5.2, .2, .55), (f * 7.1, .12, .3)]
        h = fades(modes(tab, .8, r), .0004, .1); m = 1 << int(np.ceil(np.log2(n + len(h))))
        y = y + np.fft.irfft(np.fft.rfft(hit[g], m) * np.fft.rfft(h, m), m)[:n]
    return fades(reverb(st(filt(np.tanh(y * .5), ("pk", 3200, .5, -9), ("lp", 7000))), .16, .6), .001, .05)

def fx_bleep(length=.45, freq=1000, seed=1, r=None):
    y = fades(np.sin(TAU * freq * _t(length)), .003, .003); return np.stack([y, y], 1)

def fx_printer(length=3.0, seed=1, cut=False, settle=.45, r=None):
    """receipt printer: a buzz per text line, paper feed whirr, final cutter. Full level for `settle` seconds, then 12 dB lower"""
    n = _n(length); y = np.zeros(n); end = length - (.32 if cut else .02); t = 0.; k = 0
    while t < end - .03:
        d = min(r.choice([.055, .075, .1, .12], p=[.2, .4, .25, .15]), end - t); m = _n(d); tt = np.arange(m) / SR
        rate = r.choice([172, 172, 184, 196]); ph = (rate * tt) % 1
        pins = np.exp(-ph * 9) * noise(r, m) + .7 * saw(float(rate), m) + .35 * pulse(rate * 4.0, m, .3)
        s = filt(np.concatenate([pins * r.uniform(.75, 1), np.zeros(_n(.02))]), ("res", [(950, 2, .8), (2150, 2.5, 1), (3900, 2.5, .8), (6200, 2, .4), (330, 2, .5)]))
        put(y, fades(s, .001, .01), t); t += d + r.uniform(.008, .02); k += 1
        if k % 7 == 0:
            m = _n(.07); f = np.linspace(500, 860, m); put(y, fades(filt(saw(f), ("bp", 1500, 1)) * .8, .004, .01), t); t += .08
    pap = filt(noise(r, n), ("hp", 2500), ("lp", 8500)) * (.06 + .04 * slow(r, n, 14)) * (np.arange(n) / SR < end); y += pap
    if cut:
        c = noise(r, _n(.12)) * np.exp(-_t(.12) / .012); c = filt(c, ("res", [(1500, 2, 1), (4700, 2, 1.2), (260, 2, 1)])) * 3
        put(y, c, end + .06); put(y, c[::1] * .7, end + .15)
    y = np.tanh(y * .8) * db(-12 * np.clip((np.arange(n) / SR - settle) / .25, 0, 1)); return fades(reverb(st(filt(y, ("pk", 3000, .6, -4))), .1, .4), .001, .03)

def fx_register(length=1.7, seed=1, r=None):
    y = np.zeros(_n(length))
    def clunk(t, a, f): put(y, fades(modes([(f, .06, 1), (f * 2.3, .05, .7), (f * 5.1, .03, .5)], .1, r) + filt(noise(r, _n(.1)) * np.exp(-_t(.1) / .008), ("bp", 2400, 1)) * .8, .0004, .02), t, a)
    clunk(0, .9, 240); clunk(.075, .7, 330)                                       # CHA: keys and lever
    m = _n(.14); put(y, filt(noise(r, m) * np.sin(np.pi * np.arange(m) / m) ** 2, ("bp", 1700, .9)) * .9, .05)
    f = 2093.
    for t0, a in ((.19, 1.), (.235, .55)):                                        # CHING: small bell, second tap
        put(y, fades(modes([(f, 1.2, .8), (f * 1.004, 1.1, .5), (f * 2.41, .8, .8), (f * 3.9, .5, .5), (f * 5.6, .25, .3)], 1.3, r), .0005, .1), t0, a)
    m = _n(.2); put(y, filt(noise(r, m) * np.linspace(.2, 1, m) ** 2, ("res", [(420, 1.5, 1), (1300, 1.5, .5)])) * .5, .24); clunk(.45, .8, 150)
    for _ in range(9):                                                            # coins
        c = r.uniform(3300, 6800); put(y, fades(modes([(c, .16, 1), (c * 1.47, .1, .7), (c * 2.1, .06, .4)], .2, r), .0004, .02), .47 + r.uniform(0, .28), r.uniform(.05, .17))
    return fades(reverb(st(y), .14, .6), 0, .15)

def fx_plate(length=1.1, seed=1, r=None):
    m = _n(length * .62); u = np.arange(m) / m; v = np.minimum(1, u / .12) * (1 - u) ** .55 * (.8 + .2 * slow(r, m, 14))
    stick = .55 + .45 * np.abs(slow(r, m, 160)); x = noise(r, m) * v * stick; y = np.zeros(_n(length))
    s = filt(x, ("res", [(620, 1.3, .9), (1450, 5, .5), (2380, 16, .55), (3870, 22, .4), (5600, 20, .2)]), ("lp", 7000)); put(y, fades(s, .03, .03), 0)
    e = length * .62
    for t0, a in ((e - .01, .5), (e + .055, .28), (e + .1, .13)):
        put(y, fades(modes([(2380, .3, 1), (3870, .2, .7), (5620, .12, .4), (190, .07, .9)], .35, r), .0008, .05), t0, a * .6)
    return fades(reverb(st(y, -.1), .16, .7), .002, .08)

def _chip(m, d, duty=.25, a=1.0):
    n = _n(d); t = np.arange(n) / SR
    return fades(pulse(hz(m), n, duty) * np.exp(-t / (d * .6)) * a, .002, .01)
def fx_levelup(length=1.6, seed=1, key=0, r=None):
    """rising major arpeggio, held top chord, sparkle. key = semitones from C, to fit the music"""
    b = 72 + ((key + 6) % 12) - 6; y = np.zeros((_n(length), 2))
    for i, s in enumerate((0, 4, 7, 12, 16, 19)):
        x = _chip(b + s, .16, .25) + .5 * _chip(b + s - 12, .16, .5); put(y, st(x, (i - 2.5) * .12), i * .062, .7)
    for s, p in ((24, 0), (19, -.4), (16, .4)):
        n = _n(length - .38); t = np.arange(n) / SR; vib = 1 + .004 * np.sin(TAU * 6 * t) * np.minimum(1, t / .2)
        put(y, st(fades(pulse(hz(b + s) * vib, None, .25 if s < 24 else .5) * np.exp(-t / .34), .002, .1), p), .372, .55)
    for i in range(10): put(y, st(fades(modes([(hz(b + 36 + (0, 4, 7, 12)[i % 4]), .3, 1)], .3), .001, .05), r.uniform(-.8, .8)), .42 + i * .055, .16 * .88 ** i)
    return fades(reverb(filt(y, ("lp", 9500)), .22, .9), 0, .2)

def fx_scratch(length=.62, seed=1, r=None):
    """needle dragged over our own lo-fi loop: playback position is scrubbed back and forth"""
    src = music("lofi", 3.0, variant="A", dust=0).mean(1); src = src / np.abs(src).max()
    src = src + .3 * filt(noise(r, len(src)), ("bp", 1500, .5)); n = _n(length); u = np.arange(n) / n
    kn = np.array([0, .1, .2, .33, .43, .56, .7, 1.0]); sp = np.array([3.5, -5.5, -2, 5.5, 2.5, -7.0, -2.2, 0])
    v = np.interp(u, kn, sp); pos = 1.2 * SR + np.cumsum(v); y = np.interp(pos, np.arange(len(src)), src)
    a = np.minimum(1, np.abs(v) / 1.6) ** .8
    y = np.tanh(2.6 * filt(y, ("hp", 350), ("pk", 1100, .8, 7), ("lp", 5000))) * a
    rip = filt(noise(r, n), ("bp", 2600, .7)) * a * np.abs(v) / 7 * .25
    y = y + rip; k = _n(.012); y[:k] += filt(noise(r, k) * np.exp(-np.arange(k) / SR / .003), ("bp", 1200, .6)) * 1.5
    return fades(st(filt(y, ("pk", 3000, .6, -5))), .0006, .03)

def fx_thwap(length=.5, seed=1, r=None):
    n = _n(length); t = np.arange(n) / SR
    y = filt(noise(r, n) * np.exp(-t / .006), ("hp", 500), ("lp", 9000)) * 1.3
    y += filt(noise(r, n) * np.exp(-t / .022), ("res", [(480, 1.5, .9), (1250, 1.3, 1.3)])) * 1.8
    y += modes([(150, .09, .5), (260, .07, .45)], length)[:n]
    fl = np.zeros(n)
    for i, t0 in enumerate((.045, .078, .118, .17)):
        m = _n(.04); put(fl, filt(noise(r, m) * np.exp(-_t(.04) / .008), ("bp", 2700 + 300 * i, .8)), t0, .5 * .62 ** i)
    return fades(reverb(st(filt(y + fl, ("pk", 3300, .5, -8), ("lp", 7500))), .1, .4), .0006, .08)

def fx_boom(length=1.5, seed=1, pitch=0.0, r=None):
    """deep comedy boom: short knock, falling sub tone with audible overtones for phone speakers, dark long tail"""
    n = _n(length); t = np.arange(n) / SR; k = 2 ** (pitch / 12)
    f = k * (46 + 62 * np.exp(-t / .055) + 9 * np.exp(-t / .5)); env = np.exp(-t / (.42)) * (1 + .5 * np.exp(-t / .03))
    sub = chirp(f) * env; mid = np.tanh(3.2 * chirp(f * 2.005) * np.exp(-t / .26)) * .33 + chirp(f * 3.02) * np.exp(-t / .13) * .28
    kn = filt(noise(r, n) * np.exp(-t / .012), ("res", [(170 * k, 2, 1), (520 * k, 1.6, .7)])) * 1.6
    y = np.tanh(1.7 * (sub + mid + kn)); w = reverb(st(y), 0, .1)
    tail = reverb(st(filt(y, ("hp", 60))), 1.0, 1.1, 1100, .02, 5) - st(filt(y, ("hp", 60)))
    return fades(filt(w + .42 * tail, ("lp", 3200), ("hp", 26)), .0006, .5)

def fx_slurp(length=1.15, seed=1, r=None):
    """air and liquid pulled through the lips: moving resonances, irregular gurgle, bubbles, small smack"""
    m = _n(length - .16); u = np.arange(m) / m; out = np.zeros(_n(length))
    g = np.clip(.42 + .62 * slow(r, m, 27) + .3 * slow(r, m, 61), .03, 1.4)
    e = np.minimum(1, u / .07) * (.55 + .6 * u) * np.minimum(1, (1 - u) / .04)
    src = (filt(noise(r, m), ("lp", 2600)) * 1.6 + 1.1 * saw(np.maximum(60, 95 + 40 * slow(r, m, 24)))) * g * e
    fc = 620 + 1500 * u ** 1.6 + 260 * slow(r, m, 13); hop = 256; w = np.hanning(1025)[:-1]; y = np.zeros(m + 1024)
    fr = np.fft.rfftfreq(2048, 1 / SR)
    for i in range(0, m - 1024, hop):
        c = fc[i + 512]; H = 0
        for q, k, a in ((1, 5, 1), (2.35, 6, .75), (4.3, 5, .4)): z = 1j * fr / (c * q); H = H + a * (z / k) / (z * z + z / k + 1)
        y[i:i + 1024] += (np.fft.irfft(np.fft.rfft(src[i:i + 1024] * w, 2048) * H)[:1024]) * w
    out[:m] += filt(y[:m], ("lp", 4200)) * 1.5
    for _ in range(46):
        d = r.uniform(.012, .04); q = _n(d); f0 = r.uniform(450, 1900); b = chirp(np.linspace(f0, f0 * r.uniform(1.3, 2.3), q)) * np.exp(-np.arange(q) / SR / (d * .35))
        put(out, fades(b, .001, .004), r.uniform(.03, length - .22), r.uniform(.1, .5))
    s = filt(noise(r, _n(.05)) * np.exp(-_t(.05) / .006), ("res", [(1100, 3, 1), (2700, 3, .8)])) * 1.6; put(out, s, length - .1)
    return fades(st(np.tanh(out)), .004, .02)

def fx_tick(length=.09, seed=1, kind="tick", key=0, r=None):
    """HUD: tick (one step), confirm (two notes up), down (two notes down)"""
    ns = {"tick": (84,), "confirm": (79, 84), "down": (75, 68)}[kind]; y = np.zeros(_n(length + .08 * len(ns)))
    for i, m in enumerate(ns):
        x = modes([(hz(m + key), .09, 1), (hz(m + key) * 2, .05, .35), (hz(m + key) * 3.01, .03, .2)], .1); put(y, fades(x, .001, .02), i * .075)
    return fades(reverb(st(y), .1, .3), 0, .02)

def fx_alarm(length=.4, seed=1, pulses=1, r=None):
    n = _n(length); y = np.zeros(n); step = .21; k = pulses or max(1, int(length / step))
    for i in range(k):
        m = _n(.17); f = np.linspace(660, 990, m) if i % 2 == 0 else np.linspace(622, 932, m)
        put(y, fades(pulse(f, None, .5) + .6 * pulse(f * 1.007, None, .3) + .4 * pulse(f * .5, None, .5), .004, .02), i * step)
    return fades(reverb(st(filt(y, ("lp", 2600), ("hp", 200))), .16, .5), 0, .05)

def fx_pop(length=.3, seed=1, r=None):
    """cork-like cartoon pop"""
    n = _n(length); t = np.arange(n) / SR; f = 330 + 1150 * (1 - np.exp(-t / .022))
    y = chirp(f) * np.exp(-t / .03) + .5 * chirp(f * .5) * np.exp(-t / .045) + .35 * filt(noise(r, n) * np.exp(-t / .0025), ("bp", 1300, 1))
    return fades(reverb(st(filt(y, ("pk", 3200, .6, -6))), .14, .35), .0008, .05)

def fx_footsteps(length=1.9, seed=1, step=.43, away=16., r=None):
    """soft slippers walking off: each step has a heel and a sole, `away` dB quieter at the end"""
    y = np.zeros((_n(length), 2)); t = 0.; k = 0
    while t < length - .2:
        q = _n(.17); u = np.arange(q) / SR; g = db(-away * t / length) * r.uniform(.85, 1.05)
        x = chirp(82 + 60 * np.exp(-u / .012)) * np.exp(-u / .03) + 1.1 * filt(noise(r, q) * np.exp(-u / .016), ("lp", 700))
        x += .5 * filt(noise(r, q) * np.exp(-((u - .06) / .022) ** 2), ("bp", 900, .9))
        put(y, st(fades(filt(x, ("lp", 2400 * db(-away * .5 * t / length))), .002, .03), (-.12 if k % 2 else .12) + .4 * t / length), t, g); k += 1; t += step * r.uniform(.96, 1.04)
    return fades(reverb(y, .25, .7, 2500), 0, .1)

def fx_clock(length=1.9, seed=1, rate=.45, r=None):
    y = np.zeros(_n(length)); k = 0; t = 0.
    while t < length - .1:
        a = 1 if k % 2 == 0 else .84; x = modes([(1510 * a, .05, 1), (2320 * a, .035, .55), (640 * a, .07, .8), (290 * a, .06, .5)], .12, r)
        put(y, fades(x, .0008, .03), t, 1 if k % 2 == 0 else .85); put(y, fades(x, .0008, .03), t + .022, .22); k += 1; t += rate
    return fades(reverb(st(y), .16, .5, 4000), 0, .05)

def fx_scrub(length=4.0, seed=1, speed=1.0, settle=.8, r=None):
    """wet sponge back and forth on china, small squeaks; 9 dB lower after `settle` seconds"""
    n = _n(length); y = np.zeros(n); t = 0.; k = 0
    while t < length - .15:
        d = r.uniform(.1, .135) / speed; q = _n(d); u = np.arange(q) / q; v = np.sin(np.pi * u) ** 1.2; f = (900 if k % 2 else 1200) * r.uniform(.9, 1.1)
        x = filt(noise(r, q) * v * (.6 + .4 * np.abs(slow(r, q, 130))), ("bp", f, 1.3), ("lp", 3200)) * 1.5
        if r.random() < .4: g = r.uniform(620, 980); x += .22 * chirp(g * (1 + .35 * u)) * v ** 2 * (1 + .4 * np.sin(TAU * 70 * np.arange(q) / SR))
        put(y, fades(x, .006, .01), t, r.uniform(.7, 1)); t += d + r.uniform(.004, .02); k += 1
    y *= db(-9 * np.clip((np.arange(n) / SR - settle) / .3, 0, 1)); return fades(reverb(st(y), .14, .5, 3500), .002, .05)

def fx_water(length=4.0, seed=1, r=None):
    """basin water made of many small bubbles and a few plops, almost no hiss"""
    n = _n(length); y = np.zeros((n, 2))
    for _ in range(int(length * 34)):
        big = r.random() < .1; d = r.uniform(.05, .09) if big else r.uniform(.012, .04); q = _n(d); f = r.uniform(230, 480) if big else r.uniform(500, 1900)
        b = chirp(np.linspace(f, f * r.uniform(1.25, 1.9), q)) * np.exp(-np.arange(q) / SR / (d * .35)); put(y, st(fades(b, .0015, .006), r.uniform(-.6, .6)), r.uniform(0, length - .1), (.7 if big else r.uniform(.1, .4)))
    y += filt(noise(r, (n, 2)), ("bp", 700, .8), ("lp", 1800)) * (.10 + .06 * slow(r, n, 6))[:, None]
    return fades(reverb(y, .25, .7, 3500), .03, .1)

def fx_quest(length=1.9, seed=1, key=5, r=None):
    """quest complete: short-short-short-long fanfare, bells over soft game tones"""
    b = 72 + ((key + 6) % 12) - 6; y = np.zeros((_n(length), 2))
    for t, ns, d in ((0, (0, 7), .11), (.12, (0, 7), .11), (.24, (5, 9), .16), (.42, (4, 7, 12, 16), 1.3)):
        for i, s in enumerate(ns):
            q = _n(d + .1); u = np.arange(q) / SR; f = hz(b + s); x = .45 * filt(pulse(f * (1 + .003 * np.sin(TAU * 5.5 * u) * np.clip(u / .3 - .5, 0, 1)), None, .5), ("lp", 3000)) * np.exp(-u / (d * .5)) + .6 * modes([(f * 2, .9, .5), (f, 1.2, .8), (f * 5.4, .15, .1)], d + .1)[:q]
            put(y, st(fades(x, .003, .06), (i - 1) * .2), t)
    return fades(reverb(y, .25, 1.0, 4500), 0, .25)

def fx_shutdown(length=1.9, seed=1, r=None):
    """our own old-computer goodbye: glassy notes go up, then sink to an open chord, while the drive spins down. Own melody and rhythm"""
    n = _n(length); t = np.arange(n) / SR; y = np.zeros((n, 2))
    def bell(m, t0, g, p):
        q = n - _n(t0); u = np.arange(q) / SR; f = hz(m); x = (np.sin(TAU * f * u + .9 * np.exp(-u / .25) * np.sin(TAU * 2 * f * u)) + .3 * np.sin(TAU * f * 1.004 * u)) * np.exp(-u / .5); put(y, st(fades(x, .006, .2), p), t0, g)
    for m, t0, g, p in ((64, 0, .6, -.3), (69, .11, .6, .3), (71, .22, .7, 0), (66, .50, .7, -.2), (57, .72, .55, .2), (50, .72, .6, 0), (61, .76, .4, -.3)): bell(m + 5, t0, g, p)
    spin = chirp(240 * np.exp(-t / .8) + 40) * np.exp(-t / .7) * .16 + .1 * chirp(610 * np.exp(-t / .7) + 60) * np.exp(-t / .5); y += st(spin * np.clip(t / .3, 0, 1))
    put(y, st(fades(modes([(900, .02, 1), (310, .03, 1)], .05), .001, .01)), length - .5, .15); return fades(reverb(filt(y, ("lp", 5000)), .3, 1.2, 4000), 0, .35)

def fx_room(length=5.0, seed=1, busy=.1, r=None):
    """air, fridge hum; busy 0..1 adds blurred chatter and far dishes"""
    n = _n(length); out = np.zeros((n, 2)); t = _t(length)
    fridge = sum(a * np.sin(TAU * f * t + p) for f, a, p in ((60, .5, 0), (120, .35, 1), (180, .12, 2), (240, .08, 3))) * (1 + .1 * slow(r, n, 1))
    for c in range(2): out[:, c] = filt(noise(r, n), ("lp", 420), ("hp", 60)) * 1.2 + filt(noise(r, n), ("lp", 3000), ("hp", 300)) * .12 + .05 * fridge
    if busy > 0:
        for v in range(12):
            f = r.uniform(95, 230) * (1 + .12 * slow(r, n, 3.2)); syl = np.clip(slow(r, n, r.uniform(4, 6)) + .15, 0, 1) * np.clip(slow(r, n, .7) + .6, 0, 1)
            s = 0
            for F, q in ((r.uniform(380, 700), 4), (r.uniform(1000, 1900), 5)): s = s + filt(saw(f), ("bp", F, q))
            out += st(s * syl, r.uniform(-.9, .9)) * busy * .55
        for _ in range(int(length * busy * 2.2)):
            b = r.uniform(2100, 4200); put(out, st(fades(modes([(b, .12, 1), (b * 1.6, .08, .6), (b * 2.4, .05, .3)], .16, r), .0006, .03), r.uniform(-.9, .9)), r.uniform(0, max(.1, length - .3)), busy * r.uniform(.08, .3))
    return fades(reverb(filt(out, ("lp", 3800)), .35, 1.1), .15, .15)

def _cached(f):
    """results are kept in the temp folder (key: this file + all options), so repeated mixes take seconds. Safe to delete"""
    @functools.wraps(f)
    def g(*a, **k):
        d = os.path.join(tempfile.gettempdir(), "sound_kit_cache"); p = os.path.join(d, hashlib.sha1(repr((_SELF, f.__name__, a, sorted(k.items()))).encode()).hexdigest()[:20] + ".npy")
        try: return np.load(p).astype(float)
        except (OSError, ValueError, EOFError): pass
        x = f(*a, **k).astype(np.float32)
        try: os.makedirs(d, exist_ok=True); t = f"{p}.{os.getpid()}.npy"; np.save(t, x); os.replace(t, p)
        except OSError: pass
        return x.astype(float)
    return g
_SELF = hashlib.sha1(open(os.path.abspath(__file__), "rb").read()).hexdigest()

EFFECTS = {k[3:]: v for k, v in list(globals().items()) if k.startswith("fx_")}
_BEDS = {"sizzle", "hum", "room"}
@_cached
def effect(name, seed=1, loud=None, **o):
    """loudest 0.1 s sits at -18 LUFS (beds: -30 over .4 s), so gains in a cue list mean the same for every effect"""
    x = EFFECTS[name](seed=seed, r=_rng(name, seed), **o)
    return level(x, loud if loud is not None else (-30 if name in _BEDS else -18), .4 if name in _BEDS else .1)


# ------------------------------------------------------------------ instruments
@functools.lru_cache(400)
def rhodes(m, d, v):
    f = hz(m); t = _t(d + .25); e = np.exp(-t / (2.6 * (60 / m) ** 2)) * .75 + .25 * np.exp(-t / .25)
    y = np.sin(TAU * f * t + (.25 + 1.5 * v) * np.exp(-t / .45) * np.sin(TAU * f * t)) + .22 * np.sin(TAU * 2 * f * t + 1) * np.exp(-t / .6)
    if f * 14 < 11000: y += .13 * v * np.sin(TAU * f * 14.02 * t) * np.exp(-t / .055)
    y += .04 * filt(_rng("k", m).standard_normal(len(t)) * np.exp(-t / .006), ("bp", 700, 1))
    g = np.clip((d + .2 - t) / .2, 0, 1) ** 2
    return fades(y * e * g * v * .5, .0025, .01)
@functools.lru_cache(400)
def pluck(m, d, v):
    """soft nylon string: decaying harmonics, plucked near the middle"""
    f = hz(m); t = _t(d + .15); y = np.zeros(len(t))
    for n in range(1, 18):
        if n * f > 9000: break
        y += np.sin(np.pi * n * .29) / n ** (1.75 - .5 * v) * np.exp(-t * (1.5 + .55 * n + f / 400)) * np.sin(TAU * n * f * np.sqrt(1 + 6e-5 * n * n) * t)
    y += .1 * filt(_rng("p", m).standard_normal(len(t)) * np.exp(-t / .005), ("res", [(240, 3, 1), (1300, 1.5, .5)]))
    return fades(y * np.clip((d + .12 - t) / .12, 0, 1) * v, .0012, .01)
@functools.lru_cache(200)
def bass(m, d, v, kind="round"):
    f = hz(m); t = _t(d + .06); g = 1 + .02 * np.exp(-t / .02); ph = TAU * f * np.cumsum(g) / SR
    y = np.sin(ph) + .32 * np.sin(2 * ph + .4) * np.exp(-t / .35) + .13 * np.sin(3 * ph) * np.exp(-t / .15)
    y = np.tanh(1.5 * y * (.7 + .3 * np.exp(-t / .3)) * v) * np.exp(-t / 1.6)
    if kind == "up": y += .12 * filt(_rng("b", m).standard_normal(len(t)) * np.exp(-t / .01), ("bp", 900, .8))
    return fades(y, .004, .05)
def kick(v=1., soft=True, r=None):
    t = _t(.38); f = 47 + (75 if soft else 150) * np.exp(-t / (.028 if soft else .02))
    y = chirp(f) * np.exp(-t / (.13 if soft else .11)) + .12 * filt(noise(r, len(t)) * np.exp(-t / .004), ("bp", 1800 if soft else 3400, .7)) * (1 if soft else 3)
    return fades(np.tanh(1.6 * y) * v, .0008, .05)
def snare(v=1., kind="soft", r=None):
    t = _t(.3); n = noise(r, len(t))
    if kind == "rim": y = modes([(410, .05, .8), (1080, .045, 1), (1760, .03, .6), (3100, .02, .3)], .3, r) + .3 * filt(n * np.exp(-t / .006), ("bp", 2500, 1))
    else:
        hd = kind == "hard"
        y = filt(n * (np.exp(-t / (.075 if hd else .06)) + .7 * np.exp(-t / .012)), ("hp", 900), ("lp", 9500 if hd else 6000)) * (1.0 if hd else .6)
        y = y + chirp(185 + 60 * np.exp(-t / .015)) * np.exp(-t / .05) * .9 + .4 * np.sin(TAU * 331 * t) * np.exp(-t / .035)
    return fades(np.tanh(1.3 * y) * v * .8, .0006, .04)
def hat(v=1., d=.04, r=None):
    t = _t(max(.06, d * 4)); m = sum(np.sign(np.sin(TAU * f * t + r.uniform(0, 6))) for f in (3170, 4210, 5390, 6330, 7120, 8060)) / 6
    y = filt((.75 * m + .25 * noise(r, len(t))) * np.exp(-t / d), ("hp", 6500), ("lp", 12500)); return fades(y * v, .0008, .01)
def tom(m, v=1., r=None):
    t = _t(.7); f = hz(m) * (1 + .55 * np.exp(-t / .035))
    y = chirp(f) * np.exp(-t / .19) + .35 * chirp(f * 1.59) * np.exp(-t / .07) + .3 * filt(noise(r, len(t)) * np.exp(-t / .015), ("bp", 900, .7))
    return fades(np.tanh(1.7 * y) * v, .0007, .1)
def crash(v=1., r=None):
    t = _t(2.2); y = filt(noise(r, (len(t), 2)), ("hp", 3500), ("lp", 12000), ("pk", 5200, 2, 5)); return fades(y * (np.exp(-t / .55) + .5 * np.exp(-t / .06))[:, None] * v * .35, .001, .3)

VOW = {"ah": ((700, 6, 1), (1150, 8, .7), (2700, 9, .35), (3400, 9, .2)), "oh": ((450, 6, 1), (800, 8, .6), (2600, 9, .16), (3300, 9, .1)),
       "eh": ((530, 6, 1), (1750, 9, .55), (2500, 9, .4), (3500, 9, .2)), "oo": ((330, 6, 1), (720, 8, .35), (2400, 9, .06), (3200, 9, .04))}
def choir(ns, d, v, vowel, r, singers=4, attack=.035, cons=.5):
    """each note sung by several detuned voices with own timing, vibrato, scoops and formant size"""
    n = _n(d + .22); t = np.arange(n) / SR; out = np.zeros((n, 2))
    for m in ns:
        hi = m >= 60; sc = 1.13 if hi else 1.0
        for grp in range(2):                                       # two throat sizes per note
            s = np.zeros((n, 2))
            for _ in range(max(1, singers // 2)):
                late = r.uniform(0, .022); c = r.normal(0, 7) - 45 * np.exp(-t / .035) * r.uniform(.3, 1) + 13 * slow(r, n, 5)
                c = c + r.uniform(12, 30) * np.sin(TAU * r.uniform(4.8, 6.1) * t + r.uniform(0, 6)) * np.clip((t - .18) / .3, 0, 1)
                x = saw(hz(m) * 2 ** (c / 1200), None, r.random()); x = filt(x, ("lp", 3200)) + .02 * noise(r, n)
                env = np.clip((t - late) / attack, 0, 1) ** 1.3 * np.clip((late + d - t) / .11 + 1, 0, 1) ** 1.5 * (1 + .1 * slow(r, n, 6))
                s += st(x * env, np.clip((m - 60) / 26 + r.uniform(-.55, .55), -1, 1))
            k = sc * r.uniform(.93, 1.07); out += filt(s, ("res", [(f * k, q, a) for f, q, a in VOW[vowel]]))
    if cons:
        q = _n(.05); b = filt(noise(r, (q, 2)) * np.exp(-np.arange(q) / SR / .011)[:, None], ("res", [(1900, 1, 1), (4200, 1.2, .6)])); out[:q] += b * cons * .10 * len(ns) ** .5
    return fades(out * v / len(ns) ** .5 * .8, .001, .03)
def strings(ns, d, v, r, attack=.5, top=2600):
    n = _n(d + .5); t = np.arange(n) / SR; out = np.zeros((n, 2)); env = np.clip(t / attack, 0, 1) ** 1.5 * np.clip((d + .5 - t) / .5, 0, 1) ** 1.5
    for m in ns:
        for _ in range(5):
            c = r.normal(0, 6) + r.uniform(8, 16) * np.sin(TAU * r.uniform(4.6, 5.8) * t + r.uniform(0, 6)) + 5 * slow(r, n, 4)
            out += st(saw(hz(m) * 2 ** (c / 1200), None, r.random()), r.uniform(-.7, .7))
    out = filt(out, ("lp", top), ("hp", 130), ("pk", 480, 1.5, 3), ("pk", 1500, 2, 2)); return out * env[:, None] * v / len(ns) ** .5 * .12
@functools.lru_cache(600)
def pno(m, d, v, felt=.5):
    """struck piano string set: stiff-string partials, 2-3 strings beating, two-stage decay, hammer and case noise"""
    r = _rng("pno", m); f = hz(m); t = _t(min(d, 7.) + .3); y = np.zeros((len(t), 2)); B = 7.5e-5 * 2 ** ((m - 40) / 9.); N = int(min(34, 9500 / f)); ns = 1 if m < 35 else 2 if m < 48 else 3; S = np.zeros((ns, len(t)))
    base = 9.5 * 2 ** (-(m - 45) / 17.); hard = (1.9 - 1.25 * v) + felt * .8
    for n in range(1, N + 1):
        fn = n * f * np.sqrt(1 + B * n * n); a = abs(np.sin(np.pi * n * .122)) / n ** .55 * np.exp(-hard * n * f / 1900.) * (.85 + .3 * r.random())
        T = base / (1 + .16 * n + (fn / 4200) ** 1.5)
        q = min(len(t), _n(T * 1.35)); u = t[:q]; w = a / ns * (.62 * np.exp(-u * 6.9 / (T * .42)) + .38 * np.exp(-u * 6.9 / T))
        for s in range(ns): S[s][:q] += w * np.sin(TAU * fn * 2 ** (((0, .55, -.45)[s] + r.normal(0, .12)) / 1200) * u + r.uniform(0, 1.2))
    for s in range(ns): y += st(S[s], float(np.clip((s - (ns - 1) / 2) * .5 + (m - 62) / 45., -.8, .8)))
    k = r.standard_normal(len(t)); y += st(filt(k * np.exp(-t / .012), ("res", [(95, 2, 1), (210, 2.5, .8), (460, 2, .4)]))) * .10 * (.3 + v)
    y *= (np.clip((d + .25 - t) / .25, 0, 1) ** 1.6)[:, None]
    return fades(y * v ** 1.35 * 1.6, .0035 - .002 * v, .02)


# ------------------------------------------------------------------ music
def _lofi(length, r, variant, bpm, key, dust=0):
    A = variant == "A"; bpm = bpm or (84 if A else 76); bt = 60 / bpm; sw = .085 if A else .11; n = _n(length); L = length
    mel, bs, dr, keys = (np.zeros((n + SR, 2)) for _ in range(4)); pump = np.ones(n + SR); nb = int(np.ceil(L / (4 * bt)))
    def at(b, beat, late=0., j=.006):                    # swung, slightly human
        e = beat * 4 % 2 >= 1; o = (beat * 2) % 2 == 1
        t = (b * 4 + beat + (sw * 1.4 if o else 0) + (sw * .5 if e else 0)) * bt + late
        return t if (b == 0 and beat == 0) else t + float(np.clip(r.normal(0, j), -2 * j, 2 * j))
    if A:   # ii - V - I - vi (altered turnaround), one bar each
        ch = [(41, [(0, (56, 60, 63, 67))]), (34, [(0, (56, 60, 62, 67))]), (39, [(0, (55, 58, 62, 65))]), (36, [(0, (58, 62, 63, 67)), (2, (58, 61, 64, 68))])]
        ml = [[(2, 79, .9), (2.75, 75, .5), (3.5, 72, .6)], [(1, 74, 1.4), (3, 72, .4), (3.5, 74, .7)], [(.5, 77, .4), (1, 79, 1.2), (2.5, 82, .8), (3.5, 79, .5)], [(.5, 75, 1.), (2, 73, .5), (2.5, 76, .8), (3.5, 73, .5)]]
    else:   # IV - iii - ii - I
        ch = [(39, [(0, (55, 58, 62, 65))]), (38, [(0, (53, 57, 60, 64))]), (36, [(0, (51, 55, 58, 62, 65))]), (34, [(0, (50, 53, 57, 60)), (2.5, (50, 55, 57, 60))])]
        ml = [[(0, 70, .5), (.5, 74, .5), (1.5, 77, 1), (3, 74, .8)], [(.5, 72, .5), (1, 69, 1.2), (2.5, 65, .5), (3, 69, .8)], [(0, 67, .5), (.5, 70, .5), (1.5, 74, .9), (2.5, 75, .5), (3, 74, .8)], [(.5, 72, 1.5), (2.5, 69, .5), (3, 65, 1)]]
    for b in range(nb):
        root, cs = ch[b % 4]
        for i, (bb, notes) in enumerate(cs):
            d = ((cs[i + 1][0] if i + 1 < len(cs) else 4) - bb) * bt; t0 = at(b, bb)
            for k, m in enumerate(notes):                # rolled a little, top note sings
                v = .42 + .1 * (k == len(notes) - 1) + r.uniform(-.05, .05); put(keys, st(rhodes(m + key, round(d * .97, 3), round(v, 2)), (k - 1.5) * .22), t0 + k * r.uniform(.004, .011) * (t0 > 0))
            if A and bb == 0 and len(cs) == 1:
                for m in notes[1:]: put(keys, st(rhodes(m + key, round(bt * .35, 3), .27)), at(b, 2.5))
        for bb, m, d in ml[(b % 4)]:
            if A and b % 8 >= 4 and bb < 1: continue
            v = round(r.uniform(.5, .75), 2); x = rhodes(m + key, round(d * bt, 3), .3) * .55 if A else pluck(m + key, round(d * bt + .3, 3), v)
            if A: x = x + .35 * fades(modes([(hz(m + key), 1.1, 1), (hz(m + key) * 4, .35, .25)], len(x) / SR - 1e-6), .002, .05)[:len(x)] * v
            put(mel, st(x, .25 if A else -.25), at(b, bb, .008))
        pat = ([(0, 0, 1.4), (1.75, 7, .2), (2.5, 0, .9), (3.5, -5 if b % 2 else 12, .4)] if A else [(0, 0, 1.9), (2.5, 7, .4), (3, 0, .8)])
        for bb, iv, d in pat: put(bs, st(bass(root + iv + key, round(d * bt, 3), round(r.uniform(.72, .9), 2), "round" if A else "up")), at(b, bb, .004 * (bb > 0)))
        for bb, v in (((0, 1), (2.5, .85), (1.75, .4)) if b % 2 == 0 else ((0, 1), (1.5, .55), (2.5, .85))) if A else ((0, 1), (.75, .35), (2.5, .85)):
            t0 = at(b, bb, 0, .003); put(dr, st(kick(v, True, r)), t0, .85)
            i = _n(t0); q = np.arange(_n(.25)) / SR; pump[i:i + len(q)] = np.minimum(pump[i:i + len(q)], (1 - .3 * v * np.exp(-q / .08))[:max(0, len(pump) - i)])
        for bb in (1, 3): put(dr, reverb(st(snare(r.uniform(.8, .95), "soft" if A else "rim", r), .05), .16, .5), at(b, bb, .013), .52)
        if b % 2: put(dr, st(snare(.22, "soft", r)), at(b, 3.75), .6)
        for k in range(8):
            if r.random() > .05: put(dr, st(hat((.5 if k % 2 == 0 else .3) * r.uniform(.75, 1.1), .028 if k != 7 else .09, r), .3), at(b, k / 2, .003), .17 if A else .15)
        if A and b % 2: put(dr, st(hat(.2, .02, r), .3), at(b, 2.75), .15)
    trem = 1 + .1 * np.sin(TAU * 4.1 * np.arange(n + SR) / SR)[:, None] * np.array([1, -1]); pm = pump[:, None]
    keys = filt(keys * trem, ("lp", 5000), ("hp", 140), ("pk", 1400, .7, 4)); mel = filt(mel, ("lp", 7000), ("hp", 250))
    y = (.62 if A else .50) * reverb(keys, .2, 1.3) * pm + (.75 if A else .70) * reverb(mel, .35, 1.7) * pm + .25 * filt(bs, ("lp", 1400)) * pm + .55 * filt(dr, ("lp", 11000), ("pk", 60, 1, -3), ("pk", 5000, .5, 1))
    y = tape(filt(y[:n], ("pk", 2200, .5, 5 if A else 3)), r, .8, 1.3, 10500)
    if dust:
        for c in range(2):
            k = r.poisson(9 * L); im = np.zeros(n); im[r.integers(0, n, k)] = r.pareto(2.2, k).clip(0, 7) * r.choice([-1, 1], k); y[:, c] += dust * .012 * filt(im, ("bp", 2600, .6)) * 3
    return y

def _boss(length, r, variant, bpm, key):
    A = variant == "A"; bpm = bpm or (160 if A else 176); bt = 60 / bpm; n = _n(length); N = n + 2 * SR; nb = int(np.ceil(length / (4 * bt)))
    ch, arp, bs, dr, br = (np.zeros((N, 2)) for _ in range(5)); duck = np.ones(N); h = lambda: r.normal(0, .003)
    D, F, G, Bb, C, Ama, Eb = (38, (50, 57, 62, 65, 69)), (41, (53, 57, 60, 65, 69)), (43, (50, 58, 62, 67, 70)), (34, (50, 58, 62, 65, 70)), (36, (52, 55, 60, 64, 67)), (33, (52, 57, 61, 64, 69)), (39, (51, 58, 63, 67, 70))
    prog = [D, D, Bb, C, D, G, Bb, Ama, D, Ama] if A else [D, Eb, D, C, D, Eb, G, Ama, Bb, C, D]
    lead = [(0, 74, 1), (1, 77, .5), (1.5, 76, .5), (2, 74, 1), (3, 69, 1)], [(0, 75, 1.5), (1.5, 74, .5), (2, 70, 1), (3, 67, 1)], [(0, 69, .5), (.5, 74, .5), (1, 77, 1), (2, 81, 1.5), (3.5, 79, .5)], [(0, 79, 1), (1, 76, 1), (2, 72, 1), (3, 76, 1)]
    for b in range(nb):
        root, v = prog[b % len(prog)]; root += key; v = [x + key for x in v]; t0 = b * 4 * bt; last = b % 4 == 3
        # choir: chanted bars answer long bars
        if A: hits = [(0, .8, "ah"), (1, .4, "oh"), (1.5, .4, "oh"), (2, .85, "ah"), (3, .45, "eh"), (3.5, .45, "eh")] if b % 2 == 0 else [(0, 2.7, "ah"), (3, .8, "oh")]
        else: hits = [(0, 1.4, "oh"), (1.5, .45, "oh"), (2, 1.8, "ah")] if b % 2 == 0 else [(0, 3.7, "ah")]
        for bb, d, vw in hits:
            ns = [root + 12 if root < 40 + key else root] + v; g = (1. if bb in (0, 2) else .85) * r.uniform(.94, 1.05)
            put(ch, choir(ns, d * bt * .92, g, vw, r, 4, .022 if d < 1 else .05, .8 if d < 1.5 else .5), t0 + bb * bt + abs(h()))
            s = sum(saw(hz(m) * k, _n(min(d * bt * .8, .5)), .1 * i) for i, m in enumerate((root, root + 12, root + 19)) for k in (.997, 1.003)); q = np.arange(len(s)) / SR
            put(br, st(fades(filt(np.tanh(s * .4) * np.exp(-q / .22), ("lp", 1500)), .006, .03)), t0 + bb * bt, .5)
        for k in range(16):                              # arcade arpeggio
            m = (v[1:] + [v[2] + 12, v[1] + 12])[(k * (1 if A else 5)) % 6] + 12; x = _chip(m, bt / 4 * .95, .25 if k % 4 else .5, .9 if k % 4 == 0 else .6); put(arp, st(x, .45 * (-1) ** k), t0 + k * bt / 4)
            put(arp, st(x, -.45 * (-1) ** k), t0 + k * bt / 4 + bt * .75, .22)
        if not A:
            for bb, m, d in lead[b % 4]:
                q = _n(d * bt * .92); tt = np.arange(q) / SR; m = m + key; pc = [z % 12 for z in v]
                while m % 12 not in pc: m -= 1
                x = pulse(hz(m + 0) * (1 + .006 * np.sin(TAU * 6 * tt) * np.clip((tt - .1) / .1, 0, 1)), None, .5) * np.exp(-tt / .9); put(arp, st(fades(x, .003, .02)), t0 + bb * bt, .8)
        for k in (range(8) if A else [x for q in range(4) for x in (q * 2, q * 2 + 1, q * 2 + 1.5)]):   # octave eighths / gallop
            m = root + (12 if A and k % 2 else 0); q = _n(bt / 2 * (.85 if A or k % 2 == 0 else .42)); tt = np.arange(q) / SR
            put(bs, st(fades(np.tanh(1.6 * filt(saw(hz(m), q) + .7 * pulse(hz(m), q, .5) + 1.0 * np.sin(TAU * hz(m) * tt), ("lp", 950))) * np.exp(-tt / .25), .003, .015)), t0 + k * bt / 2)
        for bb in ((0, 1, 2, 3) if A else (0, .75, 2, 2.75)):
            i = _n(t0 + bb * bt); put(dr, st(kick(1., False, r)), t0 + bb * bt, .9); q = np.arange(_n(.16)) / SR
            if i + len(q) < N: duck[i:i + len(q)] = 1 - .35 * np.exp(-q / .05)
        for bb in ((1, 3) if A else (1, 3)): put(dr, reverb(st(filt(snare(.95, "hard", r), ("lp", 5500))), .14, .5, 3500), t0 + bb * bt + h(), .62)
        for k in range(8): put(dr, st(hat((.55, .25, .4, .25)[k % 4] * r.uniform(.8, 1.1), .022, r), .35), t0 + k * bt / 2 + h(), .2)
        if b % 8 == 0 or (not A and b % 4 == 0): put(dr, crash(1., r) if b == 0 else crash(.6, r), t0, .3)
        for bb, m in ([(0, 38), (1.5, 38), (2, 41)] if not last else [(0, 38), (2, 45), (2.25, 45), (2.5, 43), (2.75, 43), (3, 41), (3.25, 41), (3.5, 38), (3.75, 38)]):
            put(dr, st(tom(m, r.uniform(.8, 1), r), (m - 41) * .1), t0 + bb * bt + h(), .75)
    d = duck[:, None]; arp = np.round(filt(arp, ("lp", 8000), ("hp", 300)) * 400) / 400.
    y = 1.15 * reverb(filt(ch, ("hp", 110)), .26, 1.5, 3500, .025) * d + .34 * reverb(filt(arp, ("lp", 8500)), .15, .8) * d + .30 * bs * d + .30 * reverb(br, .2, 1.2) * d + .50 * dr
    y = filt(y[:n], ("hp", 30), ("pk", 300, .8, -2), ("pk", 3000, .6, 4)); return np.tanh(1.25 * y) / 1.25

def _piano(length, r, variant, bpm, key, peak=None):
    """quiet start that grows until `peak` seconds, where the home chord lands; the tempo is fitted so a bar line falls there"""
    A = variant == "A"; peak = min(peak if peak is not None else length * .9, length); bar = 4 * 60 / (bpm or (68 if A else 64)); nb = max(1, round(peak / bar)) if peak > .5 else 0; bar = peak / nb if nb else bar; bt = bar / 4; peak = peak if nb else 1e-6
    n = _n(length); p, s = np.zeros((n + SR, 2)), np.zeros((n + SR, 2))
    # bars: [(beat, bass, chord tones)], melody [(beat, note, beats)]; in F, the last bars always lead home
    if A:
        cd = [[(0, 41, (53, 57, 60, 67)), (2, 40, (52, 55, 60, 67))], [(0, 38, (53, 57, 60, 65)), (2, 45, (52, 55, 60, 64))], [(0, 46, (53, 58, 62, 65)), (2, 45, (53, 57, 60, 65))], [(0, 43, (53, 58, 62, 65)), (2, 36, (53, 55, 60, 65))],
              [(0, 38, (53, 57, 60, 64))], [(0, 34, (53, 57, 58, 62))], [(0, 33, (53, 57, 60, 65)), (2, 36, (52, 55, 60, 67))], [(0, 34, (53, 58, 62, 65)), (2, 36, (55, 58, 60, 64))]]
        ml = [[(0, 72, 2), (2, 76, 1), (3, 79, 1)], [(0, 77, 1.5), (1.5, 76, .5), (2, 72, 2)], [(0, 74, 1), (1, 77, 1), (2, 72, 2)], [(0, 70, 1.5), (1.5, 69, .5), (2, 67, 2)],
              [(0, 69, 1.5), (1.5, 72, .5), (2, 76, 1), (3, 74, 1)], [(0, 74, 1), (1, 72, .5), (1.5, 70, .5), (2, 69, 1.5), (3.5, 70, .5)], [(0, 72, 1.5), (1.5, 77, .5), (2, 76, 1), (3, 79, 1)], [(0, 77, 1), (1, 79, .5), (1.5, 81, .5), (2, 79, 1), (3, 76, .5), (3.5, 79, .5)]]
    else:
        cd = [[(0, 41, (53, 57, 60))], [(0, 45, (52, 55, 60))], [(0, 46, (53, 58, 62))], [(0, 36, (53, 55, 60)), (2, 36, (52, 55, 58))],
              [(0, 34, (53, 58, 60, 62))], [(0, 34, (52, 55, 60)), (2, 33, (52, 55, 60))], [(0, 38, (53, 57, 64)), (2, 43, (53, 58, 62))], [(0, 36, (53, 58, 60)), (2, 36, (52, 58, 60))]]
        ml = [[(0, 69, 3), (3, 67, 1)], [(0, 64, 3), (3, 67, 1)], [(0, 65, 2), (2, 70, 2)], [(0, 69, 2), (2, 67, 2)],
              [(0, 65, 2), (2, 69, 1), (3, 72, 1)], [(0, 70, 1), (1, 67, 1), (2, 72, 2)], [(0, 76, 1), (1, 77, 1), (2, 74, 1.5), (3.5, 77, .5)], [(0, 77, 2), (2, 76, 1), (3, 79, 1)]]
    home = [(0, 41, (53, 57, 60, 65))]; g = lambda t: .40 + .46 * np.clip(t / peak, 0, 1) ** 1.6 if nb or t < bar / 2 else .42
    q2 = lambda v: float(round(np.clip(v, .08, 1) * 25) / 25)
    def note(t, m, d, v, ex=0.): put(p, pno(m + key, float(round(d, 2)), q2(v)), t + (max(0, r.normal(0, .006)) + ex) * (t > 0))
    for b in range(nb + int(np.ceil((length - peak) / bar)) + 0):
        after = b >= nb; i = b - nb; c, m = (home, []) if after else (cd[(8 - nb + b) % 8], ml[(8 - nb + b) % 8]); t0 = b * bar
        lag = lambda bb: .012 * np.sin(np.pi * bb / 4) * bt if not after else 0
        for k, (bb, lo, tones) in enumerate(c):
            t = t0 + bb * bt; d = ((c[k + 1][0] if k + 1 < len(c) else 4) - bb) * bt; v = g(t); pk = after and i == 0
            if pk:                                           # arrival: full octaves and wide chord
                for z, m2 in enumerate((29, 41, 48, 53, 57, 60, 65, 69, 72, 77, 81, 84)): note(t, m2, bar, .92 if z < 2 or z > 9 else .66, z * .0035)
            else:
                note(t, lo, d + .1, v * .85)
                if v > .5: note(t, lo - 12 if lo - 12 >= 24 else lo + 12, d + .1, v * .7)
            step = .5 if A else 1 / 3.; seq = [tones[0], tones[1], tones[2], tones[-1], tones[2], tones[1]]; u = step; z = 1
            while u * bt < d - .02:
                note(t + u * bt + lag(bb + u), seq[z % 6] + (12 if pk else 0), d - u * bt + .15, v * (.62 if z % 2 else .5) * r.uniform(.9, 1.08)); u += step; z += 1
            sv = np.clip((t / peak - .35) / .65, 0, 1) ** 1.3
            if sv > .02 or pk: put(s, strings([x + key + 12 * (j > 1) for j, x in enumerate(tones)] + [lo + key + (12 if lo < 40 else 0)], d, .25 + .75 * sv, r, .35 if not pk else .06), max(0, t - (.12 if not pk else 0)))
        for bb, x, d in m:
            t = t0 + bb * bt; note(t + lag(bb), x, d * bt + .25, min(1, g(t) * 1.28), .004)
            if A and g(t) > .55: note(t + lag(bb), x - 12, d * bt + .2, g(t) * .7)
            if not A and bb == 0 and g(t) > .4: note(t, x - 9 if (x - 9 - 5) % 12 in (0, 2, 4, 5, 7, 9, 11) else x - 8, d * bt, g(t) * .6)
    y = reverb(p, .30, 2.3, 5500, .02, 3) + (1.0 if A else 1.25) * reverb(s, .45, 2.6, 4500, .02, 4)
    return tape(filt(y[:n], ("pk", 4200, .5, 5)), r, .22, .8, 12000, -92)

def _violin(length, r, variant, bpm, key):
    """soap-opera strings: a solo violin climbs over trembling minor chords and swells to the top note near the end"""
    n = _n(length); y = np.zeros((n + SR, 2)); s = np.zeros((n + SR, 2)); u = length / 8.; g = lambda t: .35 + .65 * np.clip(t / (length * .8), 0, 1) ** 1.3
    for t, d, ns in ((0, 2, (50, 57, 62, 65)), (2, 2, (46, 58, 62, 65)), (4, 1.5, (43, 58, 62, 67)), (5.5, 2.6, (45, 57, 61, 64, 67))):
        x = strings([m + key for m in ns], d * u, g(t * u), r, .25, 2200); q = np.arange(len(x)) / SR; put(s, x * (1 - .35 * (.5 + .5 * np.sin(TAU * 8.5 * q)))[:, None], t * u)
        put(s, st(fades(chirp(hz(ns[0] + key - 12) * (1 + .3 * np.exp(-_t(.9) / .02))) * np.exp(-_t(.9) / .25), .003, .1)), t * u, .16 * g(t * u))
    ml = [(0, 69), (.75, 74), (1.6, 77), (2.0, 74), (2.75, 77), (3.6, 81), (4.0, 82), (4.75, 79), (5.5, 81), (6.2, 85), (6.5, 88)]; N = n + SR; tt = np.arange(N) / SR; f = np.full(N, 69. + key); a = np.zeros(N)
    for i, (t, m) in enumerate(ml):
        e = ml[i + 1][0] if i + 1 < len(ml) else 99.; k = (tt >= t * u) & (tt < e * u); w = tt[k] - t * u; p = ml[i - 1][1] if i else m - 1
        f[k] = m + key + (p - m) * np.exp(-w / .035) + .32 * np.sin(TAU * 5.9 * w) * np.clip((w - .12) / .25, 0, 1); a[k] = g(t * u) * (.8 + .2 * np.clip(w / .3, 0, 1)) * (1 - .35 * np.exp(-w / .03))
    x = saw(440 * 2 ** ((f - 69) / 12)) * (1 + .06 * slow(r, N, 18)); x = filt(x, ("hp", 190), ("lp", 5200), ("pk", 290, 3, 4), ("pk", 480, 3, 5), ("pk", 1050, 2, 2), ("pk", 2700, 1.2, 3)); w = np.hanning(_n(.02)); x *= np.convolve(a, w / w.sum(), "same")
    y = reverb(st(x * .20, -.1), .32, 1.8, 4500, .02, 6) + reverb(s, .3, 1.9, 3500, .02, 7); return y[:n]

@functools.lru_cache(200)
def _pipe(m, d, v, stops, attack=.09):
    """organ pipe: a rank of nearly pure tones per stop, each speaking a little later and beating softly against its neighbour"""
    t = _t(d + .5); y = np.zeros(len(t)); r = _rng("pipe", m, stops)
    for k, g in stops:
        f = hz(m) * k
        if f > 7000: continue
        a = attack * (1 + .6 / k); e = np.clip(t / a, 0, 1); e = e * e * (3 - 2 * e)
        for h, q in ((1, 1.), (2, .30), (3, .13), (4, .05)):
            if f * h < 9000: y += g * q * e * (np.sin(TAU * f * h * t + r.uniform(0, 6)) + .55 * np.sin(TAU * (f * h * 1.0022 + .25) * t + r.uniform(0, 6)))
        n = min(len(t), _n(.09)); y[:n] += g * .10 * filt(_rng("chiff", m, k).standard_normal(n) * np.exp(-_t(.09)[:n] / .02), ("bp", min(f * 2, 6000), 2.))
    e = np.clip((d + .45 - t) / .45, 0, 1); return fades(y * e * e * (3 - 2 * e) * v, .004, .02)
def _organ(length, r, variant, bpm, key):
    """deep cosmic organ, our own tune: a pedal note under wide chords that open one by one, a slow wheel of high pipes in threes; dark and far away at first, all stops at the end. The arc always fits the length"""
    n = _n(length); y, w, p = (np.zeros((n + 2 * SR, 2)) for _ in range(3)); N = max(2, int(round(length / 2.3))); bar = length / N; g = lambda t: .30 + .70 * np.clip(t / (length * .85), 0, 1) ** 1.4
    prog = [(38, (57, 62, 64, 69)), (34, (57, 62, 65, 70)), (41, (57, 60, 67, 72)), (36, (55, 64, 67, 71)), (43, (58, 62, 69, 74)), (34, (62, 65, 69, 76))]
    for b in range(N):
        root, ch = prog[b % 6]; t0 = b * bar; lv = g(t0 + bar / 2); full = lv > .55; root += key
        put(p, st(_pipe(root, round(bar, 4), 1., ((.5, .75), (1, 1.), (2, .35)), .22)), t0, .55 * (.6 + .4 * lv))
        for i, m in enumerate(ch): put(y, st(_pipe(m + key, round(bar, 4), 1., ((1, 1.), (2, .5), (3, .16), (4, .22)) if full else ((1, 1.), (2, .28)), .16), -.5 + i / 3), t0 + .05 * i, .26 * lv)
        k = max(6, int(round(bar / .19 / 3)) * 3); wh = (ch[1] + 12, ch[3] + 12, ch[2] + 12)
        for i in range(k): m = wh[i % 3] + (12 if full and i % 6 == 5 else 0) + key; put(w, st(_pipe(m, round(bar / k * 1.15, 4), 1., ((1, 1.), (2, .4)), .03), .6 * np.sin(TAU * (b + i / k) / 3)), t0 + i * bar / k, .17 * lv * (1. if i % 3 == 0 else .72))
    y = filt(y + w, ("pk", 420, .8, 2)) + filt(p, ("pk", 130, .8, 3)); return reverb(y, .42, 3.6, 3600, .035, 11)[:n]
STYLES = {"lofi": _lofi, "boss": _boss, "piano": _piano, "violin": _violin, "organ": _organ}
@_cached
def music(style, length, variant="A", seed=7, bpm=None, key=0, loud=-20.0, **o):
    """loud = average level in LUFS. key = semitones up (home keys: lofi A Eb, lofi B Bb, boss D minor, piano F)."""
    variant = "A"                                          # the user chose A for every style
    x = STYLES[style](length, _rng(style, variant, seed), variant, bpm, key, **o); q = lk(x, .4); m = q[q > q.max() - 18]
    x = x * db(loud - 10 * np.log10(np.mean(10 ** (m / 10)))); return fades(x, .0008, .004)


# ------------------------------------------------------------------ mixing
def ffm(*a): return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *map(str, a)], capture_output=True)
def load(path):
    p = ffm("-v", "error", "-i", path, "-f", "f32le", "-ac", 2, "-ar", SR, "-")
    if p.returncode: raise RuntimeError(p.stderr.decode(errors="replace"))
    return np.frombuffer(p.stdout, np.float32).reshape(-1, 2).astype(float)
def save(path, x, codec="pcm_s24le", *extra):
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", codec, *map(str, extra), path], input=x.astype(np.float32).tobytes(), capture_output=True)
    if p.returncode: raise RuntimeError(p.stderr.decode(errors="replace"))
def measure(path):
    """(integrated LUFS, true peak dBTP) from ffmpeg ebur128"""
    s = ffm("-i", path, "-af", "ebur128=peak=true", "-f", "null", "-").stderr.decode(errors="replace").rsplit("Summary:", 1)[1]
    return float(re.search(r"I:\s+(-?[\d.]+|-inf)", s)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf)", s)[1])
def limit(x, ceil=-1.3, release=.09):
    """look-ahead true-peak limiter (4x oversampled detection)"""
    n = len(x); m = n + 4096; X = np.fft.rfft(x, m, axis=0); up = np.fft.irfft(X, 4 * m, axis=0) * 4; pk = np.abs(up).max(1)[:4 * n].reshape(n, 4).max(1)
    b = 48; k = -(-n // b); q = np.pad(pk, (0, k * b - n)).reshape(k, b).max(1); g = np.minimum(1, db(ceil) / np.maximum(q, 1e-9))
    g = np.minimum.reduce([np.pad(g, (3, 3), constant_values=1)[i:i + k] for i in range(7)]); a = np.exp(-b / SR / release); o = np.empty(k); c = 1.
    for i in range(k): c = min(g[i], 1 - (1 - c) * a); o[i] = c
    w = np.hanning(7)[1:-1]; o = np.convolve(np.pad(o, 2, mode="edge"), w / w.sum(), "valid")
    return x * np.interp(np.arange(n), np.arange(k) * b + b / 2, o)[:, None]

MARGIN = {"music": 18., "sfx": 14., "amb": 24., "front": 8.}          # dB a bus must stay below the voice while somebody talks
TRIM = {"music": -6., "sfx": -3., "amb": -6., "front": -2.}          # restrained by default: resting level of each bus
def prep_voice(v, ref=-18.0, trim=True):
    """v: dict(t, src=path or array, id, gain, end, mute=[(from, to)..], lift=[(from, to, dB)..] in recording seconds, presence=dB at 2.8 kHz). Leading silence is cut only when longer than .15 s. -> array or None when the file is missing"""
    s = v.get("src")
    if s is None or (isinstance(s, (str, os.PathLike)) and not os.path.exists(s)): return None
    x = load(s) if isinstance(s, (str, os.PathLike)) else np.asarray(s, float); x = x if x.ndim == 2 else np.stack([x, x], 1)
    x = x.copy()
    for a, b in v.get("mute") or []:                       # seconds in the recording: these samples never reach the mix
        i, j, f = _n(a), min(_n(b), len(x)), _n(.004); x[i:j] = 0; w = np.linspace(1, 0, f)[:, None]
        if i >= f: x[i - f:i] *= w
        x[j:j + f] *= w[::-1][:max(0, len(x) - j)]
    if len(x) < _n(.05) or np.abs(x).max() < 1e-4: return None
    x = np.repeat(filt(x, ("hp", 75)).mean(1)[:, None], 2, 1); q = lk(x, .05)
    if trim:
        k = np.flatnonzero(q > q.max() - 32); lead = k[0] - 3 if k[0] > 15 else 0; x = x[lead * _n(.01):(k[-1] + 12) * _n(.01)]
    q = lk(x, .4); x = x * db(ref - 10 * np.log10(np.mean(10 ** (q[q > q.max() - 12] / 10))))
    q = lk(x, .06); gr = -np.clip((q - (ref + 1)) * .5, 0, 9); gr = np.convolve(np.pad(gr, 4, mode="edge"), np.ones(9) / 9, "valid")  # gentle levelling
    x = x * db(np.interp(np.arange(len(x)), np.arange(len(gr)) * _n(.01), gr))[:, None]
    for a, b, g in v.get("lift") or []: tt = np.arange(len(x)) / SR + (lead * .01 if trim else 0); x = x * db(g * np.clip(np.minimum(tt - a, b - tt) / .03 + 1, 0, 1))[:, None]
    if v.get("presence"): x = filt(x, ("pk", 2800, .8, v["presence"]))
    return fades(x, .004, .02) * db(v.get("gain", 0))

def mix(cues, voices, length, out="mix.wav", lufs=-14.0, peak=-1.0, stems=False, trim=None, focus=True, more=None):
    """cues: dicts
         t         start in seconds (required)
         sound     array, or effect name, or "music:<style>"; opts = dict of options for it
         gain      dB;  pan -1..1
         bus       "music" | "sfx" | "amb" | "front" = effect that stays closer to the voice | "free" = never ducked (default: music for music, amb for beds, else sfx)
         fade_in / fade_out   seconds;  end = second where the sound must be silent (fade_out ends there)
         cut       second of a HARD cut (4 ms, no click). Reverb tails are cut too.
         dip       [(from, to, dB)..] film seconds in which this cue is lowered
         censor    True: voices are muted while this cue sounds, and it is never ducked
       Restrained by default: buses rest at TRIM, sit MARGIN below a voice, and with focus=True a new effect pushes a still sounding older one down 12 dB.
       lufs is the target with voices. Without voices the same master gain is used (+4.5 dB), so the track is quieter but every sound has its real level.
       voices: dicts t, src (path or array; missing files are skipped), id, gain, end (optional: warn when the line runs past it)
       -> dict(path, lufs, peak, missing, warnings, stems)"""
    n = _n(length); bus = {k: np.zeros((n, 2)) for k in ("music", "sfx", "amb", "front", "free")}; vo = np.zeros((n, 2)); act = np.zeros(n); keep = np.ones(n); warn, miss = [], []; tr = {**TRIM, **(trim or {})}; fx = []; REF = -18.
    for v in voices or []:
        x = prep_voice(v, REF)
        if x is None: miss.append(v.get("id", v["t"])); continue
        put(vo, x, v["t"]); i = _n(v["t"]); act[i:i + len(x)] = 1; e = v["t"] + len(x) / SR
        if e > v.get("end", length) + 1 / 24: warn.append(f"voice {v.get('id')} ends {e:.2f}s, slot ends {v.get('end', length):.2f}s")
    for c in cues:
        s = c["sound"]; o = c.get("opts", {}); nm = s if isinstance(s, str) else ""
        x = np.array(s, float) if not nm else music(nm[6:], **o) if nm.startswith("music:") else effect(nm, **o)
        x = x if x.ndim == 2 else np.stack([x, x], 1); hard = c.get("cut"); e = min(hard if hard is not None else 1e9, c.get("end", 1e9)); m = _n(e) - _n(c["t"])
        x = fades(x[:m] if m < len(x) else x, c.get("fade_in", 0), .004 if (hard is not None and m <= len(x)) else c.get("fade_out", .004))
        for a, b, g in c.get("dip") or []: tt = c["t"] + np.arange(len(x)) / SR; x = x * db(g * np.clip(np.minimum(tt - a, b - tt) / .3 + 1, 0, 1))[:, None]
        p = c.get("pan", 0); x = x * db(c.get("gain", 0)) * np.array([min(1, 1 - p), min(1, 1 + p)])
        b = "free" if c.get("censor") else c.get("bus") or ("music" if nm.startswith("music:") else "amb" if nm in _BEDS else "sfx"); x = x * db(tr.get(b, 0)); fx.append([c["t"], nm or "sound", b, x])
        if c.get("censor"):
            i = _n(c["t"]); j = min(n, i + len(x)); keep[max(0, i - _n(.006)):j + _n(.006)] = 0
    for i, (t0, nm, b, x) in enumerate(fx):
        if focus and b in ("sfx", "front"):
            g = np.zeros(len(x))
            for t1, _, b1, x1 in fx:
                if b1 in ("sfx", "front", "free") and t0 + .1 < t1 < t0 + len(x) / SR: g[max(0, _n(t1 - t0 - .04)):_n(t1 - t0 + min(.9, len(x1) / SR))] = -12
            if g.any(): w = np.hanning(_n(.05)); fx[i][3] = x = x * db(np.convolve(g, w / w.sum(), "same"))[:, None]
        put(bus[b], x, t0)
    if (keep == 0).any(): w = np.hanning(_n(.008)); vo *= np.convolve(keep, w / w.sum(), "same")[:, None]
    if act.any():                                          # ducking: opens .12 s early, holds .3 s, always reaches the margin
        h = _n(.01); a = act[::h]; k = len(a); L = np.array([a[max(0, i - 30):i + 13].max() for i in range(k)]); w = np.hanning(15); L = np.convolve(np.pad(L, 7, mode="edge"), w / w.sum(), "valid")
        L = np.clip(L * 1.15, 0, 1)
        for b, mg in MARGIN.items():
            need = np.maximum(lk(bus[b], .3)[:k] - (REF - mg), 3. if b == "music" else 0.); need = np.array([need[max(0, i - 12):i + 13].max() for i in range(k)])
            need = np.convolve(np.pad(need, 7, mode="edge"), w / w.sum(), "valid"); bus[b] *= db(-np.interp(np.arange(n), np.arange(k) * h, need * L))[:, None]
    for a, b, d in more or []:                             # extra depth under quieter talking: (from, to, dB)
        tt = np.arange(n) / SR; w = db(-d * np.clip(np.minimum(tt - a, b - tt) / .08 + 1, 0, 1))[:, None]
        for q in ("music", "sfx", "amb"): bus[q] *= w
    y = vo + sum(bus.values()); g = 4.5; tmp = str(out)
    for _ in range(6):
        z = limit(y * db(g), peak - .3); save(tmp, z); I, P = measure(tmp)
        if not act.any() or abs(I - lufs) < .12 or not np.isfinite(I): break
        g += lufs - I
    if P > peak: z *= db(peak - .1 - P); save(tmp, z); I, P = measure(tmp)
    r = dict(path=tmp, lufs=I, peak=P, missing=miss, warnings=warn, gain=g, audio=z, levels=[(t, nm, round(float(lk(x, .1).max() + g), 1)) for t, nm, _, x in fx])
    if stems: r["stems"] = dict(bus, voice=vo)
    return r


# ------------------------------------------------------------------ checks
def onset(x, t, span=.12):
    """time of the first clear rise near t (for cue checks)"""
    a = np.abs(x[max(0, _n(t - span)):_n(t + span)]).max(1); k = np.flatnonzero(a > .08 * a.max()); return max(0, t - span) + k[0] / SR
def clicks(x, k=22.):
    """single-sample jumps that stand far out of the 6 ms around them: list of seconds"""
    d = np.abs(np.diff(x, 2, axis=0)).max(1); b = 288; m = len(d) // b; q = d[:m * b].reshape(m, b); med = np.median(q, 1); med = np.maximum(np.maximum(med, np.roll(med, 1)), np.roll(med, -1))
    return [round((i * b + q[i].argmax()) / SR, 4) for i in np.flatnonzero(q.max(1) > k * med + .02)]
def spectrogram(x, w=300, h=150, top=16000, floor=-80):
    """grey uint8 picture, log frequency 50 Hz..top"""
    m = x.mean(1); N = 2048; m = np.pad(m, N // 2); c = np.linspace(0, len(m) - N, w).astype(int); S = np.abs(np.fft.rfft(np.stack([m[i:i + N] for i in c]) * np.hanning(N), axis=1))
    f = np.geomspace(50, top, h); S = np.stack([np.interp(f, np.fft.rfftfreq(N, 1 / SR), s) for s in S], 1)[::-1]; S = 20 * np.log10(S / S.max() + 1e-9); return (255 * np.clip(1 - S / floor, 0, 1)).astype(np.uint8)
