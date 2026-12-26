"""own sounds and music of Episode 11, all synthesised (no licence needed; Auld Lang Syne is public domain) -> assets/sfx_own/NAME.wav"""
import os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/lib")
import sound_kit as K
from sound_kit import _t, _n, _rng, filt, noise, modes, fades, put, hz, saw, pulse, reverb, chirp, TAU, SR
R = _rng("ep11"); O = os.path.dirname(H) + "/assets/sfx_own/"
buf = lambda s: np.zeros((_n(s), 2)); st = lambda x: np.stack([x, x], 1) if x.ndim == 1 else x
nz = lambda d, tau, *f: filt(noise(R, _n(d)) * np.exp(-_t(d) / tau), *f)
def tone(f, d, a=.4, sq=.35): t = _t(d); return fades((np.sin(TAU * f * t) + sq * np.sign(np.sin(TAU * f * t))) * a, .003, .02)
def batt_beep():
    y = buf(.42)
    for t in (0, .15): put(y, st(tone(1320, .11)), t)
    return y
def alarm_beep():      # warning siren, two tones, three times
    y = buf(1.0)
    for k in range(3): put(y, st(tone(980, .14, .45, .6)), k * .30); put(y, st(tone(1470, .13, .45, .6)), k * .30 + .145)
    return y
def firework(d=1.6, whistle=True):
    y = buf(d); put(y, st(chirp(34 + 95 * np.exp(-_t(.8) / .06)) * np.exp(-_t(.8) / .22) * 1.3), 0); put(y, st(nz(.7, .13, ("lp", 1500)) * 1.4), 0)
    for _ in range(60): t = .16 + R.exponential(.32); g = R.uniform(.1, .5); t < d - .1 and put(y, st(nz(.03, .004, ("bp", R.uniform(2500, 7000), .8)) * g), t)
    return reverb(y, .30, 1.8)
def fireworks():
    y = buf(3.4)
    for t, g in ((0, 1), (.55, .7), (.95, .9), (1.7, .8), (2.1, .6)): put(y, firework(1.25) * g, t)
    return y
def bags_crash():
    y = buf(1.5)
    for i in range(12): t = .075 * i + R.uniform(-.02, .02); t = max(0, t); put(y, st(nz(.22, .035, ("bp", R.uniform(500, 1600), .5)) * 1.5 + np.pad(modes([(R.uniform(80, 130), .05, 1.3)], .12, R), (0, _n(.22) - _n(.12)))) * R.uniform(.6, 1), t)
    return reverb(y, .12, .6)
def party():      # muffled dance floor behind the phone screen
    d = 1.9; y = buf(d); b = 60 / 128; k = 0
    while k * b / 2 < d - .1: t = k * b / 2; k % 2 == 0 and put(y, st(K.kick(1., True, R)), t); k % 2 and put(y, st(K.hat(.4, .04, R)), t); put(y, st(K.bass((45, 45, 48, 43)[k // 2 % 4], b * .4, .8)), t); k += 1
    n = _n(d); w = noise(R, n); c = sum(filt(w * (1 + .5 * np.sin(TAU * r * _t(d))), ("bp", f, 2.)) for f, r in ((800, 5), (1250, 7), (2400, 6))); return y * .9 + st(fades(c * .55, .05, .1))
def cash_slap():
    x = nz(.12, .010, ("bp", 2300, .5)) * 2.4; y = buf(.4); put(y, st(x), 0); put(y, st(modes([(190, .03, 1), (420, .02, .7)], .12, R)), 0)
    for i in range(6): put(y, st(nz(.02, .004, ("hp", 3000)) * .4), .05 + i * .022)
    return reverb(y, .10, .5)
def stapler():
    y = buf(.35); put(y, st(modes([(1700, .012, 1), (3100, .008, .8), (420, .02, .9)], .1, R)), 0); put(y, st(modes([(900, .02, 1.1), (2300, .01, .9), (160, .035, 1.2)], .16, R)), .055); return y
def ding_dong():
    y = buf(1.7); b = lambda m, d: sum(a * np.sin(TAU * hz(m) * k * _t(d)) * np.exp(-_t(d) * q) for k, a, q in ((1, 1, 3), (2, .35, 5), (3.01, .15, 8)))
    put(y, st(fades(b(76, 1.2), .002, .1)), 0); put(y, st(fades(b(72, 1.3), .002, .1)), .36); return reverb(y, .18, 1.)
def screech(d=1.0, f0=1100, f1=760):
    t = _t(d); f = np.linspace(f0, f1, len(t)) * (1 + .03 * np.sin(TAU * 23 * t) + .02 * K.slow(R, len(t), 40)); x = saw(f) * .5 + filt(noise(R, len(t)), ("bp", 1300, 2.)) * 1.2; return st(fades(filt(x, ("hp", 500), ("lp", 4200)) * np.exp(-((t / d - .25) / .5) ** 2), .01, .08))
def tire_chirp(): return screech(.42, 1350, 980)
def tire_screech(): return screech(1.25, 1050, 700)
def wok_whoosh():
    d = 1.5; t = _t(d); e = np.minimum(1, t / .10) * np.exp(-np.maximum(0, t - .12) / .42); x = filt(noise(R, len(t)), ("lp", 900)) * 2.2 * e + filt(noise(R, len(t)), ("bp", 2200, .6)) * .5 * e * (1 + .4 * np.sin(TAU * 9 * t)); return st(fades(x, .005, .2))
def horn():
    y = buf(1.0)
    for t0, d in ((0, .18), (.26, .52)): t = _t(d); put(y, st(fades(filt(sum(saw(f * np.ones(len(t))) for f in (415, 523)), ("lp", 3200), ("hp", 250)) * .4, .008, .04)), t0)
    return reverb(y, .15, .8)
def paper_rip():
    y = buf(.75); t = 0.
    while t < .55: put(y, st(nz(.03, .006, ("bp", R.uniform(2200, 6500), .6)) * R.uniform(.5, 1.2) * (.5 + t)), t); t += R.uniform(.006, .016)
    return y
def plug_ding():      # a click, then the charging chime
    y = buf(1.2); put(y, st(modes([(1100, .012, 1), (240, .035, 1.2), (2700, .006, .7)], .12, R)), 0)
    for t0, m in ((.10, 76), (.21, 83)): t = _t(.8); put(y, st(fades((np.sin(TAU * hz(m) * t) + .3 * np.sin(TAU * 2 * hz(m) * t)) * np.exp(-t * 5) * .8, .002, .1)), t0)
    return reverb(y, .15, .8)
def button_slam():
    y = buf(.4); put(y, st(modes([(110, .06, 1.3), (330, .03, .8), (1600, .01, .8)], .25, R)), 0); put(y, st(nz(.05, .006, ("bp", 1800, .6)) * 1.5), 0); return y
def light_click():
    y = buf(.30); put(y, st(modes([(1450, .014, 1.2), (3100, .007, .9), (260, .03, 1.)], .12, R)), 0); put(y, st(modes([(980, .012, .7), (2100, .008, .6)], .10, R)), .06); return y
def vroom():
    d = 2.6; t = _t(d); g = np.piecewise(t, [t < .9, (t >= .9) & (t < 1.6), t >= 1.6], [lambda q: 55 + 120 * (q / .9) ** 1.3, lambda q: 95 + 90 * ((q - .9) / .7), lambda q: 115 + 75 * ((q - 1.6) / 1.)]); x = np.tanh(2.2 * (saw(g) + .6 * saw(g * .5) + .3 * pulse(g * 2.01))); x = filt(x, ("lp", 1500)) + filt(noise(R, len(t)), ("bp", 700, .6)) * .5; return st(fades(x * np.minimum(1, t / .08) * (.7 + .3 * t / d), .01, .15))
def scream_wind():
    d = 2.6; t = _t(d); return st(fades(filt(noise(R, len(t)), ("bp", 900, .5)) * np.minimum(1, t / .8) * .9, .05, .15))
# Auld Lang Syne: (scale note as midi, beats)
AULD = [(60, 1), (65, 1.5), (65, .5), (65, 1), (69, 1), (67, 1.5), (65, .5), (67, 1), (69, 1), (65, 1.5), (65, .5), (69, 1), (72, 1), (74, 3), (74, 1), (72, 1.5), (69, .5), (69, 1), (65, 1), (67, 1.5), (65, .5), (67, 1), (69, 1), (65, 1.5), (62, .5), (62, 1), (60, 1), (65, 3)]
CH = (53, 48, 53, 46, 53, 48, 50, 53)
def lead(f, d, a=.34): t = _t(d); return fades(filt((saw(np.full(len(t), f)) + saw(np.full(len(t), f * 1.006)) + .6 * pulse(np.full(len(t), f * 2))), ("lp", 5200)) * np.exp(-t * 1.8) * a, .004, .03)
def trap_auld(d=8.4, bpm=164):      # high tempo trap: the tune on a bright lead, rolling hats, 808 and claps
    b = 60 / bpm; y = buf(d + .6); t = 0.
    for m, q in AULD:
        if t > d: break
        put(y, st(lead(hz(m + 12), q * b * .95)), t); put(y, st(lead(hz(m + 24), q * b * .5, .10)), t); t += q * b
    k = 0
    while k * b / 4 < d:
        t = k * b / 4; s = k % 16; bar = k // 16
        if s in (0, 6, 10): put(y, st(K.kick(1.15, False, R)), t); f = hz(CH[bar % 8] - 12); u = _t(b * .9); put(y, st(fades(np.tanh(2 * np.sin(TAU * np.cumsum(f * (1 + .8 * np.exp(-u / .03))) / SR)) * np.exp(-u * 3) * .8, .003, .03)), t)
        if s == 8: put(y, st(K.snare(1.1, "soft", R)), t); put(y, st(nz(.12, .03, ("bp", 1700, .6)) * 1.3), t)
        put(y, st(K.hat(.45 if s % 2 == 0 else .28, .03, R)), t)
        if s in (13, 14, 15): put(y, st(K.hat(.3, .02, R)), t + b / 8)
        k += 1
    return y
def triumph(d=6.2, bpm=112):      # the last line of the tune as a brass and choir swell
    b = 60 / bpm; y = buf(d + .8); t = 0.
    for m, q in ((69, 1), (72, 1.5), (74, .5), (72, 1), (69, 1), (67, 1.5), (65, .5), (67, 1), (69, 1), (72, 1), (77, 3)):
        if t > d - .2: break
        for o, a in ((0, .30), (12, .20), (-5, .14)): put(y, st(lead(hz(m + o), q * b * .98, a)), t)
        t += q * b
    for i, c in enumerate(((53, 57, 60), (50, 57, 62), (46, 58, 62), (48, 60, 67), (53, 60, 69))): 
        if i * 2.5 * b < d: put(y, st(K.strings(c, 2.6 * b, .9, R, attack=.12)), i * 2.5 * b); put(y, st(K.kick(1., True, R)), i * 2.5 * b); put(y, st(K.crash(.35, R)), i * 2.5 * b) if i % 2 == 0 else None
    y[:_n(d)] *= np.linspace(.65, 1.1, _n(d))[:, None]; return reverb(y, .16, 1.4)
def party_horn():      # paper party blower: buzzy reed that rises, wobbles and is cut off
    d = .95; t = _t(d); f = 370 + 130 * np.minimum(1, t / .18) + 9 * np.sin(TAU * 27 * t); p = np.cumsum(f) / SR; y = sum(np.sin(TAU * p * k) / k ** .7 for k in range(1, 9)) * (1 + .35 * np.sin(TAU * 27 * t))
    return reverb(st(fades(filt(y, ("bp", 1500, .5)) + .25 * y, .02, .03)), .10, .5)
def tray_clang():      # metal tray hits the floor and rattles out
    y = buf(1.5)
    for t, a in ((0, 1.), (.17, .5), (.29, .34), (.38, .24), (.45, .17), (.51, .12)): put(y, st(modes([(612, .34, 1), (1130, .26, .8), (1874, .20, .7), (2790, .13, .5), (4210, .07, .35)], .8, R)) * a, t); put(y, st(nz(.03, .006, ("hp", 2500)) * a), t)
    return reverb(y, .14, .8)
ALL = (party_horn, tray_clang, batt_beep, alarm_beep, firework, fireworks, bags_crash, party, cash_slap, stapler, ding_dong, tire_chirp, tire_screech, wok_whoosh, horn, paper_rip, plug_ding, button_slam, light_click, vroom, scream_wind, trap_auld, triumph)
if __name__ == "__main__":
    os.makedirs(O, exist_ok=True); J = [(f.__name__, f()) for f in ALL] + [("printer_brrt", st(K.fx_printer(1.8, r=R))), ("register", st(K.fx_register(1.5, r=R)))]
    for n, x in J: x = x * (.7 / np.abs(x).max()); K.save(O + n + ".wav", x); print(f"  {n:14} {len(x) / SR:.2f} s  max .1 s {K.lk(x, .1).max():.1f}  nan {np.isnan(x).any()}")
