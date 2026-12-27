"""foley.py: real-contact sounds instead of cartoon ones, the room tones, and the driving beat. All made here, so no licence is needed. fx(name, **options) like fx3 and fx4."""
import numpy as np, sound_kit as K
from sound_kit import _t, _n, _rng, st, filt, noise, modes, fades, put, chirp, slow, reverb, hz, saw, TAU, SR
def phone_tap(r, length=.12): t = _t(length); return fades(st(modes([(1450, .012, 1), (3100, .007, .6), (420, .02, .7)], length, r) + .4 * filt(noise(r, len(t)) * np.exp(-t / .004), ("bp", 2600, .9))), .0005, .02)
def tap_rain(r, length=3.2):      # thumbs hammering a phone screen
    y = np.zeros((_n(length), 2)); s = 0.
    while s < length - .15: put(y, phone_tap(r) * r.uniform(.5, 1.), s); s += r.uniform(.055, .11)
    return y
def air_swish(r, length=.32): t = _t(length); return fades(st(sum(filt(noise(r, len(t)), ("bp", f, 1.1)) * np.exp(-((t / length - c) / .24) ** 2) for f, c in ((500, .3), (1300, .5), (2900, .62)))), .02, .06)
def paper_slide(r, length=.42):
    t = _t(length); g = np.clip(slow(r, len(t), 38, 0, 1), 0, 1) * np.sin(np.pi * t / length) ** .6; y = filt(noise(r, len(t)), ("bp", 3800, .7)) * g + .4 * filt(noise(r, len(t)), ("bp", 1400, .9)) * g; i = _n(length * .72); y[i:] += 1.6 * filt(noise(r, len(t) - i), ("hp", 2500)) * np.exp(-_t(length)[:len(t) - i] / .012); return fades(st(y), .01, .03)
def vinyl_squeak(r, length=.34): t = _t(length); f = 620 + 260 * np.sin(np.pi * t / length) + 40 * slow(r, len(t), 26); return fades(st(np.tanh(2.2 * np.sin(TAU * np.cumsum(f) / SR)) * .35 * np.clip(slow(r, len(t), 45, 0, 1) + .3, 0, 1) + .5 * filt(noise(r, len(t)), ("bp", 900, 1.2))), .02, .07)
def binder_thud(r, length=.6): t = _t(length); return fades(reverb(st(chirp(62 + 70 * np.exp(-t / .02)) * np.exp(-t / .07) * 1.3 + modes([(190, .05, .8), (430, .03, .5), (980, .015, .4)], length, r) + .5 * filt(noise(r, len(t)) * np.exp(-t / .014), ("bp", 2200, .6))), .08, .4), .0005, .08)
def tray_clang(r, length=1.1): return fades(reverb(st(modes([(720, .16, 1), (1630, .22, .9), (2710, .18, .7), (4120, .12, .5), (5900, .07, .3)], length, r)), .12, .6), .0005, .15)
FX = {f.__name__: f for f in (phone_tap, tap_rain, air_swish, paper_slide, vinyl_squeak, binder_thud, tray_clang)}
def fx(name, length=None, **o): r = _rng("foley", name); return K.level(FX[name](r, **({"length": length} if length else {})), -18, .1)

def room(kind, length):
    """one long bed for a place, no seams. kitchen, counter, booth4, school, street, none"""
    if kind == "none": return np.zeros((_n(length), 2))
    L = length + .6; n = _n(L); r = _rng("room", kind)
    if kind in ("kitchen", "counter", "booth4"):
        y = K.effect("room", length=L, busy={"kitchen": .10, "counter": .35, "booth4": .28}[kind]) + filt(K.effect("sizzle", length=L, density=.7), ("lp", 2600)) * {"kitchen": .8, "counter": .3, "booth4": .22}[kind] + filt(K.effect("hum", length=L), ("lp", 420)) * .35
    elif kind == "school":
        y = np.stack([filt(noise(r, n), ("lp", 330), ("hp", 70)) * 1.3 + filt(noise(r, n), ("bp", 900, .5)) * .10 for _ in range(2)], 1) * (1 + .05 * slow(r, n, .8))[:, None] + .25 * filt(K.effect("hum", length=L), ("lp", 260)); y = K.level(y, -30, .4) + reverb(filt(K.effect("room", length=L, busy=.5, seed=4), ("lp", 1100)), .6, 1.6) * .35
    else: y = np.stack([filt(noise(r, n), ("lp", 520), ("hp", 50)) * (1 + .4 * slow(r, n, .35)) for _ in range(2)], 1)
    i = _n(.3); return y[i:i + _n(length)]      # the beds fade at their own ends: cut that off

def drive(length, bpm=128, key=33):
    """nonstop driving beat: kick, clap, sixteenth hats, bass, short plucks. No breaks"""
    r = _rng("drive", bpm, key); q = 60 / bpm / 4; n = int(length / q) + 2; y = np.zeros((_n(length) + SR, 2)); kick = K.kick(1., False, r); clap = K.snare(.8, "soft", r); hats = [K.hat(v, d, r) for v, d in ((.34, .03), (.18, .02), (.30, .06))]; B = [0, 0, 12, 0, 0, 10, 0, 12, 0, 0, 12, 0, 3, 0, 5, 7]; P = [24, None, 27, None, 31, None, 27, None, 34, None, 31, None, 27, None, 22, None]; roots = (0, 0, -4, -2); memo = {}
    def bass(m):
        if m not in memo: t = _t(q * 1.7); f = hz(m); memo[m] = fades(np.tanh((np.sin(TAU * f * t) + .5 * np.sin(TAU * 2 * f * t) + .2 * filt(saw(np.full(len(t), f)), ("lp", 700))) * 1.5) * np.exp(-t * 3.5), .004, .03)
        return memo[m]
    def pluck(m):
        if ("p", m) not in memo: t = _t(.2); memo["p", m] = fades(filt(saw(np.full(len(t), hz(m))), ("lp", 2300)) * np.exp(-t * 17), .003, .02)
        return memo["p", m]
    for i in range(n):
        s, k, root = i * q, i % 16, key + roots[i // 16 % 4]
        if k % 4 == 0: put(y, st(kick), s)
        if k in (4, 12): put(y, st(clap), s, .8)
        put(y, st(hats[2 if k % 4 == 2 else 0 if k % 2 == 0 else 1], .2), s)
        if B[k] is not None and k % 2 == 0 or k in (5, 13, 15): put(y, st(bass(root + B[k])), s, .55)
        if P[k] is not None: put(y, st(pluck(root + P[k]), -.25), s, .22)
    return y[:_n(length)]
