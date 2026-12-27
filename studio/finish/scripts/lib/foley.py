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

def chatter(r, n, voices=14, top=2600):
    """blurred talk of a full room: nobody can be understood"""
    out = np.zeros((n, 2))
    for v in range(voices):
        f = r.uniform(100, 240) * (1 + .12 * slow(r, n, 3.2)); syl = np.clip(slow(r, n, r.uniform(4, 6)) + .2, 0, 1) * np.clip(slow(r, n, .6) + .55, 0, 1); x = saw(f); out += st(sum(filt(x, ("bp", F, q)) for F, q in ((r.uniform(420, 760), 4), (r.uniform(1100, 2100), 5))) * syl, r.uniform(-.9, .9))
    return filt(out, ("lp", top), ("hp", 220))
def scatter(r, y, make, every, lo, hi):
    """single sounds of a place at uneven moments, about one per `every` seconds"""
    s = r.uniform(.1, every)
    while s < len(y) / SR - .1: put(y, make() * r.uniform(lo, hi), s); s += r.uniform(.55, 1.45) * every
def dish(r): b = r.uniform(1900, 4300); return st(modes([(b, .13, 1), (b * 1.6, .09, .6), (b * 2.4, .05, .3), (r.uniform(500, 800), .03, .5)], .3, r), r.uniform(-.8, .8))
def pan(r): return st(modes([(r.uniform(420, 620), .09, 1), (r.uniform(1100, 1500), .07, .7), (r.uniform(2300, 3000), .04, .4)], .35, r) + 0, r.uniform(-.7, .7))
def step(r): t = _t(.12); return st(filt(noise(r, len(t)) * np.exp(-t / .018), ("bp", r.uniform(700, 1300), .8)), r.uniform(-.8, .8))
def locker(r): return st(modes([(240, .06, 1), (610, .08, .7), (1450, .05, .5), (2600, .03, .3)], .4, r) + .5 * filt(noise(r, _n(.4)) * np.exp(-_t(.4) / .02), ("bp", 1800, .7)), r.uniform(-.8, .8))
def car(r):      # one car passing: swells and falls, brighter when it is near
    d = r.uniform(2.2, 3.4); t = _t(d); u = (t / d - .5) / .17; w = np.exp(-u * u / 2); x = filt(noise(r, len(t)), ("bp", 480, .5)) * w + filt(noise(r, len(t)), ("bp", 1500, .6)) * w ** 2 * .8; p = np.clip(.5 + np.sign(r.uniform(-1, 1)) * (t / d - .5) * 1.4, 0, 1); return np.stack([x * np.sqrt(1 - p), x * np.sqrt(p)], 1)
def far_horn(r): d = r.uniform(.25, .6); f = r.uniform(330, 440); x = np.full(_n(d), f); return st(fades(filt(saw(x) + saw(x * 1.26), ("lp", 1500), ("hp", 300)), .02, .06), r.uniform(-.8, .8))
def room(kind, length):
    """one long bed for a place, no seams: air and hum, people, and the single sounds of that place. kitchen, counter, booth4, school, street, none"""
    if kind == "none": return np.zeros((_n(length), 2))
    L = length + .6; n = _n(L); r = _rng("room", kind); live = np.zeros((n, 2)); hiss = np.stack([filt(noise(r, n), ("lp", 1400), ("hp", 110)) for _ in range(2)], 1)
    if kind in ("kitchen", "counter", "booth4"):
        people, cook, plates = dict(kitchen=(.35, 1., 1.1), counter=(1., .35, 1.3), booth4=(1., .28, 1.6))[kind]
        scatter(r, live, lambda: dish(r), plates, .25, .7); scatter(r, live, lambda: pan(r), 1.0 if kind == "kitchen" else 3.2, .2, .6 if kind == "kitchen" else .25)
        parts = [(K.level(reverb(chatter(r, n), .3, .9), -24, .4), people), (K.level(K.effect("sizzle", length=L, density=.9), -26, .4), cook), (K.level(filt(K.effect("hum", length=L), ("hp", 90)), -34, .4), 1.), (reverb(live, .35, 1.) * .22, 1.)]; air = -36
    elif kind == "school":
        scatter(r, live, lambda: locker(r), 2.4, .25, .6); scatter(r, live, lambda: step(r), .27, .15, .5)
        parts = [(K.level(reverb(chatter(r, n, 16, 2200), .5, 1.6), -24, .4), 1.), (reverb(live, .45, 1.6) * .22, 1.)]; air = -33
    else:
        scatter(r, live, lambda: car(r) * .55, 1.5, .5, 1.); scatter(r, live, lambda: far_horn(r) * .3, 3.6, .3, .8)
        parts = [(K.level(live, -22, .4), 1.), (K.level(reverb(chatter(r, n, 8, 1800), .4, 1.4), -36, .4), 1.)]; air = -29
    y = K.level(hiss, air, .4) + sum(x[:n] * g for x, g in parts if len(x)); i = _n(.3); return y[i:i + _n(length)]      # the beds fade at their own ends: cut that off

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
