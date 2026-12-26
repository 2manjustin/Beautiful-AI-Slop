"""own sounds and music of Episode 12, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz, tone, O
from sound_kit import _t, _n, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
R = _rng("ep12")
def phone_ding():
    y = buf(1.0)
    for m, a in ((88, .8), (95, .5)): t = _t(.9); put(y, st(fades(np.sin(TAU * hz(m) * t) * np.exp(-t * 6) * a, .001, .1)), 0)
    return y
def shovel_clang():      # steel sheet: inharmonic, bright, with a dull body hit under it
    y = buf(1.3); put(y, st(modes([(412, .30, 1), (697, .26, .9), (1130, .20, .9), (1745, .15, .8), (2610, .10, .7), (3920, .06, .6)], 1.2, R)), 0); put(y, st(chirp(60 + 120 * np.exp(-_t(.3) / .03)) * np.exp(-_t(.3) / .07) * 1.6), 0); put(y, st(nz(.05, .006, ("hp", 2000)) * 2), 0); return reverb(y, .12, .7)
def blizzard():
    d = 4.5; t = _t(d); n = len(t); g = K.slow(R, n, 1.2); f = noise(R, n); a = filt(f, ("bp", 420, .8)) * (1.1 + .6 * g); b = filt(noise(R, n), ("bp", 1050, 6.)) * (.6 + .6 * K.slow(R, n, .9)); return st(fades((a + b * 1.3) * .8, .06, .3))
def splash():      # two pots at once: a heavy slap of water, then falling drops
    y = buf(1.8); t = _t(1.2); put(y, st(filt(noise(R, len(t)), ("lp", 1800)) * np.minimum(1, t / .05) * np.exp(-t / .22) * 2.4), 0); put(y, st(filt(noise(R, len(t)), ("bp", 3600, .5)) * np.minimum(1, t / .09) * np.exp(-t / .30) * 1.0), 0)
    for _ in range(60): s = .15 + R.exponential(.35); f = R.uniform(500, 1700); q = _t(.05); s < 1.65 and put(y, st(chirp(f * (1 + 6 * q)) * np.exp(-q / .012) * R.uniform(.1, .45)), s)
    return reverb(y, .10, .8)
def steam_hiss():
    d = 1.6; t = _t(d); return st(fades(filt(noise(R, len(t)), ("hp", 3000)) * np.minimum(1, t / .08) * np.exp(-np.maximum(0, t - .2) / .5), .01, .2))
def ice_crackle():      # cracks run faster and faster, glassy, over a low groan
    y = buf(1.8); s = 0.
    while s < 1.25: put(y, st(modes([(R.uniform(1800, 5200), .018, 1), (R.uniform(5200, 9000), .010, .7), (R.uniform(500, 900), .012, .6)], .08, R)) * R.uniform(.3, 1.1), s); s += R.uniform(.012, .11) * (1.25 - .6 * s)
    t = _t(1.4); put(y, st(fades(chirp(np.linspace(210, 70, len(t)) * (1 + .1 * K.slow(R, len(t), 18))) * .5 * np.exp(-t / .6), .01, .2)), 0); return reverb(y, .22, 1.2, 9500)
def tire_spin():      # wheels spinning on ice: a high whirr that swings round
    d = 3.4; t = _t(d); n = len(t); f = 420 + 160 * np.sin(TAU * .9 * t); x = filt(saw(f) * .4 + filt(noise(R, n), ("bp", 1500, .9)) * 1.2, ("bp", 1100, .5)); p = np.sin(TAU * .8 * t); y = np.stack([x * (1 - .5 * p), x * (1 + .5 * p)], 1); return fades(y * (.7 + .3 * np.sin(TAU * 11 * t))[:, None], .05, .3) if 0 else y * (np.minimum(1, t / .05) * np.minimum(1, (d - t) / .3) * (.7 + .3 * np.sin(TAU * 11 * t)))[:, None]
def beep_beep():
    y = buf(.75)
    for t0, d in ((0, .15), (.22, .26)): t = _t(d); put(y, st(fades(filt(sum(saw(np.full(len(t), f)) for f in (494, 622)), ("lp", 3600), ("hp", 300)) * .4, .006, .03)), t0)
    return reverb(y, .10, .6)
def salt_crunch():
    y = buf(1.1); s = 0.
    while s < .85: put(y, st(nz(.03, .006, ("bp", R.uniform(2600, 8000), .8)) * R.uniform(.3, 1.) * (1 if s % .42 < .2 else .35)), s); s += R.uniform(.006, .02)
    return y
def slurp_own(): return st(K.fx_slurp(1.0, r=R))
def pickaxe():
    y = buf(.7); put(y, st(modes([(2350, .10, 1), (3720, .07, .8), (5400, .04, .5), (300, .03, 1)], .6, R)), 0); put(y, st(nz(.12, .02, ("bp", 3200, .6)) * 1.2), .01); return reverb(y, .15, .8)
def slush_splash():      # tons of wet snow: a rolling low roar with lumps landing
    y = buf(2.4); t = _t(2.3); put(y, st(filt(noise(R, len(t)), ("lp", 700)) * np.minimum(1, t / .25) * np.exp(-np.maximum(0, t - .6) / .6) * 3), 0); put(y, st(filt(noise(R, len(t)), ("bp", 2400, .5)) * np.minimum(1, t / .2) * np.exp(-np.maximum(0, t - .4) / .4) * .7), 0)
    for _ in range(26): s = R.uniform(.25, 1.7); put(y, st(nz(.16, .03, ("lp", R.uniform(300, 900))) * R.uniform(1, 2.6)), s)
    return y
def dnb_winter(d=8.2, bpm=174):      # drum and bass with sleigh bells and an icy arpeggio
    b = 60 / bpm; y = buf(d + .6); k = 0; ch = ((57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67), (52, 56, 59, 64))
    while k * b / 4 < d:
        t = k * b / 4; s = k % 16; c = ch[k // 32 % 4]
        if s in (0, 10): put(y, st(K.kick(1.2, False, R)), t)
        if s in (4, 12): put(y, st(K.snare(1.25, "soft", R)), t); put(y, st(nz(.10, .025, ("bp", 2100, .6)) * 1.2), t)
        if s in (7, 9, 15): put(y, st(K.snare(.35, "soft", R)), t)
        put(y, st(K.hat(.42 if s % 2 == 0 else .22, .03, R)), t)
        if s % 2 == 0: put(y, st(nz(.09, .02, ("bp", 7600, 3.)) * (1.0 if s % 4 == 0 else .55)), t)
        m = c[(k * 3) % 4] + 24; q = _t(.32); put(y, st(fades((np.sin(TAU * hz(m) * q) + .4 * np.sin(TAU * 3 * hz(m) * q)) * np.exp(-q * 11) * .30, .002, .03)), t)
        if s in (0, 6, 10): f = hz(c[0] - 24); q = _t(b * 1.3); x = np.tanh(2.4 * (saw(np.full(len(q), f)) * .5 + np.sin(TAU * f * q))); put(y, st(fades(filt(x, ("lp", 380 + 500 * (s == 6))) * .75, .004, .05)), t)
        k += 1
    return y
def cozy_chord(d=6.6):      # finger-picked warm chords, slow, under the tea
    y = buf(d + 1.2)
    for i, c in enumerate(((48, 55, 64, 67, 71), (53, 57, 60, 64, 69), (48, 55, 60, 64, 72))):
        for j, m in enumerate(c): t = i * 2.2 + j * .16; t < d - .3 and put(y, st(K.pluck(m, 2.4, .8 if j else 1.)), t)
        i * 2.2 < d and put(y, st(K.strings(tuple(c[1:4]), 2.3, .35, R, attack=.4)), i * 2.2)
    return reverb(y, .20, 1.6)
def save(ALL, O=O):
    for f in ALL: x = f(); x = x * (.7 / np.abs(x).max()); K.save(O + f.__name__ + ".wav", x); print(f"  {f.__name__:14} {len(x) / SR:.2f} s  max .1 s {K.lk(x, .1).max():.1f}  nan {np.isnan(x).any()}")
if __name__ == "__main__": save((phone_ding, shovel_clang, blizzard, splash, steam_hiss, ice_crackle, tire_spin, beep_beep, salt_crunch, slurp_own, pickaxe, slush_splash, dnb_winter, cozy_chord))
