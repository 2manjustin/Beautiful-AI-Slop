"""foley.py: real-contact sounds instead of cartoon ones and the driving beat, made here; the places and crowds are natural sounds from rooms/ (rooms/SOURCES.md). fx(name, **options) like fx3 and fx4."""
import os, numpy as np, sound_kit as K
from sound_kit import _t, _n, _rng, st, filt, noise, modes, fades, put, chirp, slow, reverb, hz, saw, TAU, SR
_ROOMS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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

def place(name, length):
    """a natural sound from rooms/, repeated with a .5 s crossfade until it fills the length"""
    x = K.load(next(p for p in (f"{_ROOMS}/assets/rooms/{name}.ogg", f"{_ROOMS}/rooms/{name}.ogg") if os.path.exists(p))); n = _n(length); f = _n(.5); y = np.zeros((n + len(x), 2)); up = np.sin(np.pi / 2 * np.arange(f) / f)[:, None]; i = 0
    while i < n:
        z = x.copy(); z[-f:] *= up[::-1]
        if i: z[:f] *= up
        y[i:i + len(z)] += z; i += len(z) - f
    return y[:n]
ROOMS = dict(kitchen="kitchen", counter="restaurant_quiet", booth4="restaurant_quiet", school="school_quiet", street="street", restaurant_people="restaurant", school_people="school")      # nobody talks in the background (user, 2026-12-27: "Take out the customer chatting"); *_people are the older ones with chatter
def room(kind, length):
    """the bed of a place: kitchen, counter, booth4, school, street, none. Never a crowd, dish or car made by code: the user heard that as a weird noise (2026-12-27)"""
    return np.zeros((_n(length), 2)) if kind == "none" else place(ROOMS[kind], length)
def crowd_murmur(r, length=4.): return fades(place("school", length), .05, .3)
def cheer(r, length=3.): return fades(place("cheer", 8.)[:_n(length)], .01, .3)
FX.update(crowd_murmur=crowd_murmur, cheer=cheer)      # these two replace the made-up people of fx4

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
