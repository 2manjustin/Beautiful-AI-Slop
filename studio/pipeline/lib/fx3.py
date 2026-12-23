"""fx3.py - the new effects of Episode 2 V3, synthesised here like sound_kit.py (no samples). fx("slap") -> stereo array, loudest .1 s at -18 like K.effect"""
import sys, numpy as np; sys.dont_write_bytecode = True
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sound_kit as K
from sound_kit import _n, _t, _rng, SR, TAU, chirp, filt, noise, fades, put, st, modes, reverb, slow
def _drop(r, f0, d, up=1.8): q = _n(d); return fades(chirp(np.linspace(f0, f0 * up, q)) * np.exp(-np.arange(q) / SR / (d * .35)), .001, .004)
def slap(length=1.05, r=None, hard=1.):
    """soaked sponge hits a wooden table: crack, flat wet splat, low thump, squelch, then drops"""
    n = _n(length); t = _t(length); y = np.zeros(n)
    y += filt(noise(r, n) * np.exp(-t / .0018), ("hp", 1500), ("lp", 11000)) * 2.2 * hard
    y += filt(noise(r, n) * (np.exp(-t / .016) + .30 * np.exp(-t / .055)), ("res", [(520, 1.4, 1.), (1350, 1.5, 1.1), (2900, 1.3, 1.)])) * 4.2
    y += chirp(58 + 120 * np.exp(-t / .018)) * np.exp(-t / .060) * .75 * hard + modes([(205, .12, .4), (330, .10, .5), (610, .06, .4)], length)[:n] * hard
    y = np.tanh(1.8 * y); m = _n(.30); u = np.arange(m) / m; g = np.clip(slow(r, m, 48) + .15, 0, 1) * np.exp(-u * 3.2); put(y, filt(noise(r, m) * g, ("bp", 1100, 1.1), ("lp", 4500)) * 1.5, .035)
    for _ in range(26): put(y, _drop(r, r.uniform(420, 1500), r.uniform(.012, .035)), .03 + r.exponential(.09), r.uniform(.12, .4))
    for t0, f in ((.40, 900), (.53, 1250), (.71, 1040)): put(y, _drop(r, f, .045, 1.9), t0, .30)
    return fades(reverb(st(y), .10, .45, 6000), .0004, .10)
def plop(length=.5, r=None):
    """clean, squeezed sponge put down: soft"""
    n = _n(length); t = _t(length); y = filt(noise(r, n) * np.exp(-t / .022), ("res", [(380, 1.4, 1.), (980, 1.3, .7)]), ("lp", 3000)) * 3.2 + .40 * chirp(70 + 60 * np.exp(-t / .02)) * np.exp(-t / .05); return fades(reverb(st(y), .12, .4, 3500), .001, .08)
def _click(r, f=1900, d=.012, g=1.): q = _n(.05); u = _t(.05); return g * (modes([(f, d * 3, 1), (f * 1.62, d * 2, .6), (f * .43, d * 5, .7)], .05, r)[:q] + .9 * filt(noise(r, q) * np.exp(-u / .0022), ("bp", f * 1.4, .8)))
def twist(length=.50, r=None, clicks=13):
    """plastic dial turned hard: a run of ratchet teeth getting quicker, spring creak under it, stop"""
    y = np.zeros(_n(length + .15)); u = np.linspace(0, 1, clicks) ** .82 * (length - .03)
    for i, t0 in enumerate(u): put(y, fades(_click(r, 1500 + 45 * i + r.uniform(-60, 60)), .0006, .01), t0, r.uniform(.75, 1.) * (1 + .5 * i / clicks))
    m = _n(length); v = np.arange(m) / m; put(y, filt(chirp(210 + 190 * v + 14 * slow(r, m, 60)) * np.clip(slow(r, m, 90), 0, 1), ("bp", 900, .8)) * .35 * np.sin(np.pi * v), 0)
    put(y, _click(r, 900, .02, 1.6), length); return fades(reverb(st(y), .10, .35, 7000), .001, .05)
def ticks(length=2., r=None, rate=.25):
    """small wind-up kitchen timer: light, quick, tick and tock"""
    y = np.zeros(_n(length)); k = 0
    while k * rate < length - .04: put(y, fades(_click(r, 2650 if k % 2 == 0 else 2200, .007), .0006, .01), k * rate, 1. if k % 2 == 0 else .8); k += 1
    return fades(reverb(st(y), .12, .35, 6500), 0, .02)
def thunk(length=.45, r=None, hard=1.):
    """plastic timer put or slammed on a table; the bell inside answers a little"""
    n = _n(length); t = _t(length); y = np.tanh(1.5 * (filt(noise(r, n) * np.exp(-t / .004), ("res", [(700, 1.4, 1.), (1900, 1.5, 1.1)])) * 4.5 + modes([(215, .10, .5), (390, .08, .6), (820, .05, .5)], length)[:n] + .40 * hard * chirp(62 + 70 * np.exp(-t / .015)) * np.exp(-t / .06)))
    y += .07 * hard * modes([(2480, .4, 1), (3910, .3, .6)], length)[:n]; return fades(reverb(st(y), .10, .4, 5000), .0005, .06)
def ring(length=1.35, r=None, on=1.0):
    """BRRRING: a little hammer 24 times a second on a small steel bell, plastic case rattles, then the bell dies away"""
    n = _n(length); y = np.zeros(n); k = 0
    while k / 24 < on: put(y, fades(modes([(2350, .34, 1.), (2372, .30, .7), (4730, .20, .55), (6980, .12, .35), (1180, .10, .25)], .36, r), .0006, .05), k / 24 + r.uniform(-.0015, .0015), r.uniform(.8, 1.)); put(y, _click(r, 1250, .008), k / 24, .35); k += 1
    return fades(reverb(st(np.tanh(.7 * y)), .14, .7, 8000), .001, .15)
def _key(r, big=False): f = r.uniform(1500, 2100) * (.72 if big else 1); x = np.zeros(_n(.14)); put(x, _click(r, f, .010), 0, 1.); put(x, modes([(r.uniform(190, 260), .05, 1.)], .08), 0, .55); put(x, _click(r, f * 1.25, .006), r.uniform(.055, .075), .33); return x
def keys(length=1.2, r=None, rate=9.5, times=None):
    """crisp confident laptop keys; every few strokes the bigger space bar"""
    y = np.zeros((_n(length + .1), 2)); t = 0.; k = 0; T = []
    if times is None:
        while t < length - .08: T.append(t); t += (1 / rate) * r.uniform(.72, 1.28) + (.07 if k % 6 == 5 else 0); k += 1
    else: T = times
    for i, t0 in enumerate(T): put(y, st(_key(r, i % 6 == 5), r.uniform(-.25, .25)), t0, r.uniform(.75, 1.))
    return fades(reverb(y, .09, .3, 7000), .0005, .03)
def plates(length=1.25, r=None, n=10, every=2.6 / 24):
    """clean plates landing on a tower one after the other: short china clacks, damped by the pile, rising a little"""
    y = np.zeros((_n(length), 2))
    for i in range(n): f = 1450 * (1 + .025 * i) * r.uniform(.97, 1.03); x = modes([(f, .10, 1.), (f * 2.31, .06, .7), (f * 3.9, .035, .45), (f * .37, .05, .6)], .2, r); put(x, filt(noise(r, _n(.02)) * np.exp(-_t(.02) / .003), ("bp", 3200, .8)), 0, 1.2); put(y, st(fades(x, .0006, .03), r.uniform(-.1, .1)), i * every, r.uniform(.8, 1.) * (1.35 if i == n - 1 else 1))
    return fades(reverb(y, .10, .4, 7000), .0005, .05)
def lid(length=.4, r=None):
    """laptop shut: puff of air, soft body, clear click of the latch"""
    n = _n(length); t = _t(length); y = filt(noise(r, n) * np.exp(-((t - .035) / .02) ** 2), ("lp", 1400)) * .7; put(y, chirp(75 + 60 * np.exp(-_t(.2) / .015)) * np.exp(-_t(.2) / .035), .05, .9); put(y, _click(r, 2300, .010), .05, 1.5); put(y, _click(r, 1500, .010), .066, .7); return fades(reverb(st(y), .10, .35, 7000), .002, .05)
def whoosh(length=.34, r=None):
    n = _n(length); u = np.arange(n) / n; e = np.sin(np.pi * u ** .8) ** 2; x = noise(r, n) * e; y = np.stack([filt(x, ("bp", 700, .7)) * (1 - u) + filt(x, ("bp", 1900, .8)) * u] * 2, 1) * np.stack([1 - .5 * u, .5 + .5 * u], 1); return fades(y, .01, .02)
def slurp(length=1.0, r=None):
    """crisp wet tea slurp: the kit's slurp with the bright, fizzing edge of thin hot tea over it and a clean lip smack"""
    a = K.fx_slurp(length=length, r=_rng("slurp", 3)).mean(1); n = len(a); u = np.arange(n) / n; w = _n(.006); e = np.sqrt(np.convolve(a ** 2, np.ones(w) / w, "same")); g = np.clip(.35 + .8 * slow(r, n, 75), 0, 1.3)
    fizz = filt(noise(r, n) * e * g, ("hp", 2200), ("pk", 4300 , .8, 6), ("lp", 9500)); y = filt(a, ("pk", 1500, .7, 3)) + 1.3 * fizz
    for _ in range(34): put(y, _drop(r, r.uniform(1300, 3400), r.uniform(.006, .016), 1.6), r.uniform(.05, length - .16), r.uniform(.05, .22))
    put(y, _click(r, 1700, .006), length - .09, .8); return fades(st(np.tanh(1.2 * y)), .003, .02)
FX = {k: v for k, v in list(globals().items()) if callable(v) and getattr(v, "__module__", "") == __name__ and not k.startswith("_")}
def fx(name, seed=1, **o): return K.level(FX[name](r=_rng("ep2v3", name, seed), **o), -18, .1)
if __name__ == "__main__":
    import json; y = [np.zeros((_n(.3), 2))]; T = []; t = .3
    for nm, x in [("sponge slap", fx("slap")), ("low boom", K.effect("boom")), ("timer twist", fx("twist")), ("timer slam", fx("thunk")), ("ticking", fx("ticks", length=2.)), ("key clacks", fx("keys", length=1.6)), ("pop", K.effect("pop")), ("tea slurp", fx("slurp")), ("laptop shut", fx("lid")), ("scrubbing", K.effect("scrub", length=2., speed=1.35)), ("sponge put down", fx("plop")), ("timer ring", fx("ring")), ("victory chime", K.effect("quest", key=5)), ("record scratch", K.effect("scratch")), ("computer shutdown", K.effect("shutdown", length=1.8)), ("whip pan", fx("whoosh"))]:
        m = x.mean(1); S = np.abs(np.fft.rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); print(f"{t:6.2f} s {nm:18s} {len(x)/SR:.2f} s, peak {20*np.log10(np.abs(x).max()):5.1f} dB, centre {(S*f).sum()/S.sum():5.0f} Hz, under 200 Hz {S[f<200].sum()/S.sum()*100:3.0f} %, clicks {len(K.clicks(x))}, reaches half its peak after {np.flatnonzero(np.abs(m)>np.abs(m).max()*.5)[0]/48:.1f} ms"); T.append((round(t, 2), nm)); y += [x, np.zeros((_n(.5), 2))]; t += len(x) / SR + .5
    K.save("effects_sampler.wav", K.limit(np.concatenate(y) * K.db(6), -1.3)); print(T)
