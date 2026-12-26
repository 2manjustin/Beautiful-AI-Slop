"""own sounds and music of Episode 14, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + "/lib"]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _t, _rng, filt, noise, modes, fades, put, hz, saw, reverb, chirp, TAU, SR
R = _rng("ep14")
def bell(m, d, k, a=1.): t = _t(d); return st(fades((np.sin(TAU * hz(m) * t) + .35 * np.sin(TAU * hz(m) * 2.76 * t) * np.exp(-t * 9)) * np.exp(-t * k) * a, .002, .06))
def foil_crinkle():      # many tiny bright cracks in bunches
    y = buf(1.0); s = 0.
    while s < .85: a = .35 + .65 * abs(np.sin(s * 9)); put(y, st(nz(.018, R.uniform(.0015, .005), ("bp", R.uniform(3000, 9500), 1.1)) * R.uniform(.4, 1.6) * a), s); s += R.exponential(.006) + .002
    return reverb(y, .05, .3)
def zoom_ding(): y = buf(.9); put(y, bell(76, .8, 7), 0); put(y, bell(83, .8, 6, .9), .11); return reverb(y, .10, .6)
def zoom_ring():      # a friendly rising call tone, twice
    y = buf(3.6)
    for s in (0, 1.8): [put(y, bell(m, .6, 6, .8), s + i * .15) for i, m in enumerate((67, 71, 74, 79, 74, 79))]
    return reverb(y, .15, .8)
def synth_warp():
    d = 3.4; t = _t(d); v = np.sin(TAU * (.9 + .5 * t) * t); f = 92 * 2 ** (v * .55 - t * .12); x = filt(saw(f) * .5 + saw(f * 1.007) * .5 + np.sin(np.cumsum(TAU * f * .5 / SR)) * .8, ("lp", 900)); return reverb(st(fades(x, .05, .35)), .2, 1.2)
def gulps():
    y = buf(2.4)
    for i in range(7): t = _t(.17); put(y, st(fades(chirp(np.linspace(170, 430, len(t)) * (1 + .4 * (t / .17) ** 3)) * np.sin(np.pi * t / .17) * 1.2, .004, .02)), i * .33); put(y, st(nz(.05, .012, ("lp", 700)) * 1.1), i * .33 + .15)
    return y
def rice_crunch():
    y = buf(2.3)
    for s in np.arange(.15, 2.1, .25):
        for _ in range(16): put(y, st(modes([(R.uniform(1500, 4200), .006, 1), (R.uniform(4200, 8000), .004, .7)], .03, R) * R.uniform(.4, 1.4)), max(0, s + R.normal(0, .025)))
        put(y, st(nz(.06, .015, ("bp", 1100, .8)) * .8), s)
    return y
def buzzer(): t = _t(.55); return st(fades(filt(saw(np.full(len(t), 155.)) + saw(np.full(len(t), 164.)), ("lp", 2600)) * .5, .005, .04))
def pad(notes, d, br, vib=.004, a=.7, seedless=0):
    t = _t(d); y = np.zeros((len(t), 2))
    for m in notes:
        for k, (dt, pan) in enumerate(((-.12, .3), (.0, .5), (.13, .7))): f = hz(m + dt) * (1 + vib * np.sin(TAU * (4.6 + k * .3) * t + m)); x = saw(f); y += np.stack([x * (1 - pan), x * pan], 1)
    y = np.stack([filt(y[:, c], ("lp", br)) for c in (0, 1)], 1); e = np.minimum(1, t / a) * np.minimum(1, (d - t) / .5); return y * e[:, None] / len(notes)
def dreamy_pad():      # eerie, floating: two soft chords, slow glassy bells
    y = buf(11.); [put(y, pad(c, 3.4, 850, .007), i * 2.6) for i, c in enumerate(((45, 52, 59, 64), (44, 52, 58, 63), (45, 52, 59, 66), (43, 50, 57, 62)))]
    for i, m in enumerate((88, 83, 90, 86, 81, 88, 85, 92, 83, 87, 90, 86, 81, 88)): put(y, bell(m, 1.2, 3, .10), .4 + i * .74)
    return reverb(y, .35, 2.4)
def choir():      # Aah: a pad through three vowel resonances
    x = pad((57, 60, 64, 69, 72), 4.2, 4200, .009, .35); y = sum(np.stack([filt(x[:, c], ("bp", f, q)) for c in (0, 1)], 1) * g for f, q, g in ((760, 5., 1.), (1180, 6., .7), (2700, 7., .25))); return reverb(y * 2.2, .4, 2.6)
def soup_bubble():
    y = buf(3.); s = 0.
    while s < 2.7: t = _t(.09); f = R.uniform(180, 520); put(y, st(chirp(f * (1 + 5 * t)) * np.exp(-t / .03) * R.uniform(.3, .9)), s); s += R.exponential(.07) + .02
    t = _t(3.); return y + st(filt(noise(R, len(t)), ("lp", 420)) * .25)
def morning_chime():
    y = buf(6.2); [put(y, pad(c, 3.1, 1500, .002, .25) * .55, i * 2.6) for i, c in enumerate(((60, 64, 67, 71), (65, 69, 72, 76)))]
    for i, m in enumerate((84, 79, 76, 79, 84, 88, 86, 84, 81, 77, 81, 84, 89, 88)): put(y, bell(m, 1., 4, .24), .05 + i * .32)
    return reverb(y, .25, 1.6)
def bass_drop():
    t = _t(1.1); return st(fades(chirp(34 + 95 * np.exp(-t / .22)) * np.exp(-t / .5) * 1.4, .003, .2) + np.pad(nz(.06, .012, ("hp", 1500)) * .7, (0, len(t) - len(nz(.06, .012, ("hp", 1500))))))
def laptop_beep(): y = buf(.35); put(y, bell(81, .3, 12, .8), 0); return y
def gasp():      # quick breath in
    t = _t(.42); f = 900 + 1900 * (t / .42); x = filt(noise(R, len(t)), ("bp", 1500, .7)) + .6 * filt(noise(R, len(t)), ("bp", 3200, 1.2)); return st(fades(x * np.sin(np.pi * np.minimum(1, t / .42) ** .6) ** 1.5, .02, .05))
if __name__ == "__main__":
    N = [f for f in "foil_crinkle zoom_ding zoom_ring synth_warp gulps rice_crunch buzzer dreamy_pad choir soup_bubble morning_chime bass_drop laptop_beep gasp".split()]
    for n in N: y = globals()[n](); y = y / max(1e-6, np.abs(y).max()) * .9; K.save(f"{B.O}/{n}.wav", y); print(n, round(len(y) / SR, 2), round(20 * np.log10(np.sqrt((y ** 2).mean())), 1))
