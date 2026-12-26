"""fx4.py - effects of Episodes 3 and 4, synthesised here (numpy only, no samples), used like fx3.py: fx("rooster", length=...) -> stereo array, loudest .1 s at -18.
Every effect takes length; the ones that go on (baby_wail, siren_far, crowd_murmur, cheer, table_rattle) fill any length."""
import sys, numpy as np; sys.dont_write_bytecode = True
import sound_kit as K
from sound_kit import _n, _t, _rng, SR, TAU, chirp, filt, noise, fades, put, st, modes, reverb, slow, saw, hz
VOW = {"ah": [(900, 7, 1.), (1400, 8, .7), (2900, 9, .35), (3900, 9, .2)], "eh": [(650, 7, 1.), (2000, 9, .7), (2900, 9, .4), (4000, 9, .2)], "oh": [(560, 7, 1.), (950, 8, .6), (2700, 9, .15)], "oo": [(400, 6, 1.), (850, 8, .35), (2500, 9, .10)], "ee": [(340, 6, 1.), (2500, 10, .6), (3300, 10, .4)], "waa": [(1100, 5, 1.), (1750, 6, .95), (3500, 7, .7), (5000, 8, .35)]}
def _curve(t, pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def _voice(r, f, vowels, breath=.05, size=1., rough=0.):
    """throat (saw with small shakes) through changing vowels. f = pitch per sample, vowels = [(second, name)..]"""
    n = len(f); t = np.arange(n) / SR; f = f * (1 + .006 * slow(r, n, 35)) * (1 + rough * slow(r, n, 170)); x = saw(f) + breath * noise(r, n); y = np.zeros(n); ts = [v[0] for v in vowels]
    for i, (_, v) in enumerate(vowels): w = np.interp(t, ts, np.eye(len(vowels))[i]) if len(vowels) > 1 else 1.; y += w * filt(x, ("res", [(q * size, b, g) for q, b, g in VOW[v]]))
    return filt(y, ("hp", 120), ("lp", 9000))
def _bump(n, a, b): return fades(np.ones(n), a, b)

def cough(length=.75, r=None):
    """toy boy: two short dry "keh-heh", second one smaller, tiny squeak at the end; playful, no throat rattle"""
    y = np.zeros(_n(length))
    for t0, d, f0, g in ((.02, .15, 330, 1.), (.27, .12, 370, .72)):
        n = _n(d); t = _t(d); e = np.exp(-t / (d * .30)); f = f0 * (1.18 - .35 * t / d); put(y, fades(filt(noise(r, n) * e, ("res", [(1150, 2.2, 1.), (2300, 2.5, .8), (4200, 2., .35)])) * 1.5 + 1.1 * _voice(r, f, [(0, "eh"), (d, "ah")], .1, 1.2) * e, .0015, .02), t0, g)
        put(y, fades(filt(noise(r, _n(.02)) * np.exp(-_t(.02) / .004), ("bp", 1800, .8)), .0004, .005), t0, 1.4 * g)
    d = .06; put(y, fades(chirp(np.linspace(640, 900, _n(d))) * np.exp(-_t(d) / .03), .004, .015), .40, .10)
    return fades(reverb(st(y), .12, .4, 5000), .0006, .08)
def dreamy_harp(length=2.6, r=None, key=0, up=True):
    """harp glissando up a soft Lydian scale into a hanging chord, with a breath of shimmer"""
    y = np.zeros((_n(length + .6), 2)); sc = [0, 2, 4, 6, 7, 9, 11]; ns = [55 + key + 12 * (i // 7) + sc[i % 7] for i in range(24)]; ns = ns if up else ns[::-1]; T = .62 * length * np.linspace(0, 1, 24) ** .85
    for i, (m, t0) in enumerate(zip(ns, T)): put(y, st(K.pluck(m, min(1.8, length * .6), .55 + .4 * i / 23), -.5 + i / 23), t0 + r.uniform(0, .006), .8)
    for i, m in enumerate((67, 74, 78, 83, 90)): put(y, st(K.pluck(m + key, min(2., length * .5), .8), -.4 + .2 * i), T[-1] + .05 + .035 * i, .8)
    n = len(y); t = np.arange(n) / SR; e = np.clip(t / (length * .7), 0, 1) ** 2 * np.clip((length + .4 - t) / (.35 * length), 0, 1)
    for i, m in enumerate((79, 83, 86, 90)): put(y, st(np.sin(TAU * hz(m + key) * t + 1.2 * np.sin(TAU * (.7 + .13 * i) * t)) * e, .6 * (-1) ** i), 0, .022)
    return fades(reverb(y, .38, 2.2, 6500)[:_n(length)], .002, min(.5, length * .25))
def rooster(length=1.9, r=None):
    """cartoon rooster, four syllables: cock - a - doodle - doooo, the last one climbs, holds and falls"""
    k = length / 1.9; y = np.zeros(_n(length))
    for t0, d, p, v, g in ((.02, .17, [(0, 520), (.05, 700), (.17, 600)], [(0, "oh"), (.17, "ah")], .85), (.23, .13, [(0, 640), (.13, 720)], [(0, "ah")], .75), (.40, .24, [(0, 720), (.10, 860), (.24, 760)], [(0, "oo"), (.12, "oh"), (.24, "eh")], .9), (.68, 1.05, [(0, 760), (.16, 1060), (.55, 1000), (.85, 800), (1.05, 520)], [(0, "oo"), (.18, "ah"), (.7, "oh"), (1.05, "oo")], 1.)):
        n = _n(d * k); t = np.arange(n) / SR / k; put(y, fades(_voice(r, _curve(t, p), [(a * k, b) for a, b in v], .12, 1.25, .035) * (1 + .18 * np.sin(TAU * 31 * t)), .012, .05), t0 * k, g)
    return fades(reverb(st(np.tanh(1.6 * y)), .22, 1.1, 6000), .002, .12)
def laptop_creak(length=.95, r=None):
    """dry plastic hinge: stick and slip, quick little ticks that speed up and slow down, plus a thin squeal"""
    n = _n(length); y = np.zeros(n); t = .02
    while t < length - .06:
        u = t / length; rate = 26 + 105 * np.sin(np.pi * u) ** 1.3; put(y, fades(modes([(760 + 420 * u, .020, 1.), (1650 + 500 * u, .014, .9), (3100, .008, .5)], .04, r), .0005, .008), t, r.uniform(.5, 1.)); t += r.uniform(.72, 1.28) / rate
    u = np.arange(n) / n; y += .16 * chirp(1080 + 420 * np.sin(np.pi * u) + 50 * slow(r, n, 22)) * np.clip(slow(r, n, 16) - .05, 0, 1) * np.sin(np.pi * u)
    return fades(reverb(st(y), .10, .35, 7000), .002, .05)
def thunderclap(length=2.8, r=None):
    """close dry crack made of torn splits, then a rolling rumble with enough middle to be heard on a phone"""
    n = _n(length); t = _t(length); y = filt(noise(r, n) * np.exp(-t / .010), ("hp", 700)) * 2.4
    for t0 in np.sort(r.exponential(.07, 14)): m = _n(.09); put(y, filt(noise(r, m) * np.exp(-_t(.09) / r.uniform(.008, .03)), ("bp", r.uniform(700, 3200), .7)), .004 + min(t0, .4), r.uniform(.8, 2.))
    b = np.clip(.30 + slow(r, n, 7), 0, 1.2) * np.exp(-t / (length * .30)) * np.clip(t / .05, 0, 1); y += filt(noise(r, n), ("lp", 170), ("hp", 38)) * b * 7 + filt(noise(r, n), ("res", [(260, 1., 1.), (520, 1., .55)])) * b * 1.5 + chirp(46 + 60 * np.exp(-t / .05)) * np.exp(-t / .28) * 1.3
    return fades(reverb(st(np.tanh(1.1 * filt(y, ("hp", 90), ("pk", 700, .5, 7)))), .25, 1.9, 4200), .0004, min(.6, length * .3))

def baby_wail(length=1.8, r=None, muffled=False, drive=2.6, shake=13.):
    """toy baby as an air-raid siren: starts at once at full force, trembling like a jackhammer, overdriven, quick gasps between wails. A toy, never hurt: one steady, comic pattern, no sobbing"""
    y = np.zeros(_n(length)); t0 = 0.; k = 0
    while t0 < length - .02:
        d = [1.25, .95, 1.5, 1.1][k % 4] * r.uniform(.95, 1.05); n = _n(d); t = np.arange(n) / SR; f = _curve(t / d, [(0, 520 if k else 640), (.12, 760), (.6, 800 + 25 * (k % 3)), (.88, 700), (1, 470)]) * (1 + .035 * np.sin(TAU * shake * t)); x = _voice(r, f, [(0, "eh"), (.08, "waa"), (d * .85, "waa"), (d, "eh")], .15, 1.05, .05) * (1 + .38 * np.sin(TAU * shake * t + 1))
        put(y, fades(x, .003 if not k else .02, .05), t0, 1.); g = _n(.13); put(y, fades(filt(noise(r, g) * np.linspace(.2, 1, g), ("bp", 2300, .9)), .02, .02), t0 + d + .02, .35); t0 += d + .17; k += 1
    y = np.tanh(drive * y / (np.abs(y).max() + 1e-9) * 1.4); y = filt(y, ("lp", 520, 4)) if muffled else filt(y, ("hp", 250), ("lp", 8500)); return fades(reverb(st(y), .30 if muffled else .10, .9 if muffled else .5, 1500 if muffled else 6500), .002, .05)
def baby_wail_muffled(length=1.8, r=None):
    """the same wail through a closed door"""
    return baby_wail(length, r, muffled=True)
def siren_far(length=4., r=None, distant=True, period=2.6):
    """rising and falling wail, two cars slightly apart; distant = round the corner, through the window"""
    n = _n(length); t = _t(length); y = np.zeros((n, 2))
    for p0, k, pan, g in ((0., 1., -.35, 1.), (.43, 1.035, .45, .55)): u = (t / period / k + p0) % 1; s = np.where(u < .42, u / .42, 1 - (u - .42) / .58); s = np.convolve(np.pad(s, 1200, mode="edge"), np.hanning(2401) / np.hanning(2401).sum(), "valid"); x = np.tanh(1.8 * saw((560 + 840 * s) * k)); y += g * st(filt(x, ("res", [(900, 1.2, 1.), (1900, 1.5, .7), (3000, 2., .3)])), pan)
    y = reverb(filt(y, ("lp", 1900), ("hp", 300)), .45, 2., 2600) if distant else reverb(y, .15, .9, 6000); e = np.clip(t / (length * .6), 0, 1) ** .8 * .75 + .25 if distant else 1.; return fades(y * (e[:, None] if distant else 1), .15 if distant else .01, .1)
def punt(length=1.0, r=None):
    """huge cartoon kick: rubbery thump, slap of the shoe, then the air rushing off upwards"""
    n = _n(length); t = _t(length); y = np.tanh(2.2 * (chirp(62 + 210 * np.exp(-t / .028)) * np.exp(-t / .09) * .7 + filt(noise(r, n) * np.exp(-t / .020), ("res", [(420, 1.2, 1.), (1000, 1.2, 1.), (2300, 1.3, .5)])) * 5.5)) + 1.1 * chirp(330 + 420 * np.clip(t / .16, 0, 1)) * np.exp(-t / .08)
    m = _n(length - .06); u = np.arange(m) / m; w = noise(r, m) * np.sin(np.pi * u ** .45) ** 2; put(y, filt(w, ("bp", 800, .8)) * (1 - u) + filt(w, ("bp", 2600, .9)) * u, .05, .75); return fades(reverb(st(y), .18, .9, 6000), .0005, .15)
def whistle_fade(length=3.5, r=None):
    """slide whistle of something flying into the sky: a short climb, then it falls ever farther away, thinner and thinner"""
    n = _n(length); t = _t(length); u = t / length; f = _curve(u, [(0, 1100), (.10, 2300), (.25, 2150), (.6, 1500), (1, 900)]) * (1 + .012 * np.sin(TAU * 7 * t)); x = np.sin(TAU * np.cumsum(f) / SR) + .12 * np.sin(2 * TAU * np.cumsum(f) / SR) + .10 * filt(noise(r, n), ("bp", 2400, 1.)); return fades(reverb(st(x * (1 - u) ** 1.5, .15), .30, 1.4, 7000), .02, .2)
def ting(length=1.2, r=None):
    """tiny bright metal ting, far away"""
    x = modes([(3520, .9, 1.), (3531, .8, .5), (7060, .5, .45), (9900, .3, .22), (5270, .35, .2)], length, r); return fades(reverb(st(x, .1), .30, 1.6, 9000), .0006, .3)
def crowd_murmur(length=4., r=None, people=11):
    """guests talking at once, no word to be understood"""
    n = _n(length); y = np.zeros((n, 2)); V = ("ah", "eh", "oh", "oo", "ee")
    for i in range(people):
        base = r.uniform(105, 145) if i % 2 else r.uniform(185, 250); t = r.uniform(-.3, .1); x = np.zeros(n)
        while t < length:
            for _ in range(r.integers(3, 9)):
                d = r.uniform(.11, .24); m = _n(d); f = np.linspace(base * r.uniform(.92, 1.18), base * r.uniform(.85, 1.08), m); put(x, fades(_voice(r, f, [(0, V[r.integers(5)]), (d, V[r.integers(5)])], .08, 1.12 if base > 170 else 1.), .025, .04), t, r.uniform(.5, 1.)); r.random() < .3 and put(x, fades(filt(noise(r, _n(.06)), ("bp", 4500, 1.)), .015, .02), t + d - .02, .10); t += d * r.uniform(.85, 1.05)
            t += r.uniform(.15, .8)
        y += st(x, r.uniform(-.8, .8)) * r.uniform(.6, 1.)
    return fades(reverb(filt(y, ("lp", 3200)), .35, .9, 3200), .12 if length > 1 else .02, .15)
def cheer(length=3., r=None, people=16):
    """standing ovation: claps of a small room, "yeah" and "woo" over each other, two finger whistles"""
    n = _n(length); y = np.zeros((n, 2)); up = np.clip(np.arange(n) / SR / .35, .15, 1)[:, None]
    for i in range(people):
        t = r.uniform(0, .25); p = r.uniform(-.9, .9); q = r.uniform(.19, .27); f = r.uniform(900, 1700); L = []
        while t < length: L.append(t); t += q * r.uniform(.92, 1.08)
        m = _n(.05); c = [st(filt(noise(r, m) * np.exp(-_t(.05) / r.uniform(.004, .008)), ("res", [(f, 1.6, 1.), (f * 2.1, 1.8, .5)])), p) for _ in range(4)]; g = r.uniform(.5, 1.)
        for j, t in enumerate(L): put(y, c[j % 4], t, g)
    v = np.zeros((n, 2))
    for i in range(people):
        t = r.uniform(.02, .5)
        while t < length - .3:
            d = min(r.uniform(.5, 1.1), length - t - .05); m = _n(d); b = r.uniform(170, 260) if i % 2 else r.uniform(300, 430); a = np.arange(m) / m; f = b * (1 + .45 * np.sin(np.pi * a ** .7)); put(v, st(fades(_voice(r, f, [(0, "ee"), (d * .3, "eh"), (d, "ah")] if i % 3 else [(0, "oo"), (d, "oo")], .12, 1.1), .04, .12), r.uniform(-.8, .8)), t, r.uniform(.4, .9)); t += d + r.uniform(.2, .9)
    for t0 in (.45, length * .55): d = .55; u = np.arange(_n(d)) / _n(d); put(v, st(fades(chirp(1900 + 900 * np.sin(np.pi * u) ** 2), .02, .08), .5), t0, .22)
    return fades(reverb((y * 1.0 + v * .9) * up, .30, 1.0, 5500), .01, .3 if length > 1 else .05)
def glass_shatter(length=.9, r=None):
    """a pane (or a cup) cracks from the scream: one crack, then pieces tinkling down"""
    y = np.zeros((_n(length), 2)); put(y, st(filt(noise(r, _n(.05)) * np.exp(-_t(.05) / .006), ("hp", 1200), ("lp", 9000))), 0, 2.2)
    for i in range(34): t = 0 if i < 5 else r.exponential(length * .20); f = r.uniform(1700, 5600); t < length - .12 and put(y, st(fades(modes([(f, r.uniform(.05, .16), 1.), (f * 1.47, .05, .6), (f * 2.2, .03, .3)], .16, r), .0005, .03), r.uniform(-.6, .6)), t, r.uniform(.25, 1.) * np.exp(-t / length * 1.6))
    return fades(reverb(y, .14, .5, 9000), .0004, .10)
def door_chime(length=1.9, r=None):
    """shop door: ding - dong, two soft metal bars"""
    y = np.zeros(_n(length))
    for t0, f, g in ((0., 988., 1.), (.42, 784., .95)): put(y, fades(modes([(f, 1.5, 1.), (f * 1.003, 1.3, .4), (f * 2.76, .5, .30), (f * 5.4, .15, .14)], length, r), .001, .1), t0, g)
    return fades(reverb(st(y), .22, 1.1, 6500), .0008, .3)
def table_rattle(length=1.5, r=None, rate=24.):
    """cup, spoon and plate trembling on the table"""
    y = np.zeros((_n(length), 2)); t = 0.; k = 0
    while t < length - .05: f = (2350, 3120, 1480)[k % 3] * r.uniform(.985, 1.015); put(y, st(fades(modes([(f, .06, 1.), (f * 2.4, .03, .6), (f * .3, .03, .5)], .08, r), .0005, .02), (-.3, .3, 0)[k % 3]), t, r.uniform(.35, 1.)); t += r.uniform(.7, 1.3) / rate; k += 1
    return fades(reverb(y, .10, .35, 7000), .002, .04)
FX = {k: v for k, v in list(globals().items()) if callable(v) and getattr(v, "__module__", "") == __name__ and not k.startswith("_")}
def fx(name, seed=1, **o): return K.level(FX[name](r=_rng("fx4", name, seed), **o), -18, .1)
