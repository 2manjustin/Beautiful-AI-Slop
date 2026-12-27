"""own sounds of Episodes 21 to 27, all synthesised (no licence needed) -> assets/sfx_own/NAME.wav
   The functions below are new, the others are taken from the sound files of earlier episodes.
   python3 sounds21.py [NAME ..]"""
import importlib, os, sys, numpy as np
sys.dont_write_bytecode = True; H = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(os.path.dirname(H))
sys.path[:0] = [H, H + "/lib"] + [f"{EP}/{d}/scripts" for d in ("ep11-13", "ep14_voicenote", "ep15_translator", "ep17_page", "ep18_question", "ep14-16")]
import sounds11 as B, sound_kit as K
from sounds11 import buf, st, nz
from sound_kit import _n, _rng, _t, chirp, fades, filt, modes, noise, put, reverb, saw, SR, TAU
R = _rng("ep21"); O = os.environ.get("SFX_OUT") or os.path.dirname(H) + "/assets/sfx_own"
OLD = dict(gasp="sounds14", spy_bass="sounds16", heart_fast="soundspg", marker_write="soundspg", slow_clap="soundspg", paper_flip="soundsut", party_horn="sounds11", sneaker_squeak="soundsvn", tack_thwack="soundsvn", tray_clang="sounds11", wok_whoosh="sounds11", squint_creak="soundsqo")


def camera_flashes():      # six phones, one after the other: click, flash whine
    y = buf(1.5)
    for t, a in ((0, 1.), (.13, .8), (.22, .9), (.36, .7), (.55, .85), (.74, .6)):
        for s, g in ((0, 1.), (.055, .7)): put(y, st(nz(.03, .005, ("bp", 3400 + R.uniform(-500, 500), .7)) * 2.2 * a * g), t + s); put(y, st(modes([(1850, .012, 1), (920, .010, .6)], .05, R) * a * g), t + s)
    return reverb(y, .14, .6)
def tray_crash():      # a full tray of plates: metal on tiles, then china
    y = buf(2.2); put(y, B.tray_clang(), 0)
    for i in range(16): t = .03 + R.exponential(.16); a = R.uniform(.25, .9); f = R.uniform(1500, 3600); t < 1.2 and put(y, st(modes([(f, .07, 1), (f * 1.52, .05, .7), (f * 2.31, .03, .5)], .3, R) * a), t); t < 1.2 and put(y, st(nz(.05, .010, ("hp", 3000)) * a), t)
    return reverb(y, .18, .9)

def mic_feedback():      # a microphone too close to its loudspeaker: thump, then the howl climbs
    d = 1.5; t = _t(d); f = 1150 + 1900 * (1 - np.exp(-t * 3.2)) + 25 * np.sin(TAU * 6 * t); p = np.cumsum(f) / SR * TAU; y = buf(1.8); put(y, st(np.tanh((np.sin(p) + .5 * np.sin(2.01 * p) + .25 * np.sin(3 * p)) * 1.6) * np.minimum(1, t * 7) * np.exp(-np.maximum(0, t - 1.0) * 9) * .8), .05); put(y, st(nz(.12, .025, ("lp", 420)) * 4), 0); return reverb(y, .28, 1.3)
def pa_static():      # the school loudspeaker wakes up: click, crackle, hum
    y = buf(1.3); put(y, st(nz(.03, .005, ("bp", 1800, .8)) * 5), 0); x = filt(noise(R, _n(1.1)), ("bp", 2300, .7)) * (.35 + .65 * (np.repeat(R.random(_n(1.1) // 700 + 1), 700)[:_n(1.1)] > .45)) * np.exp(-_t(1.1) * 1.9); put(y, st(x * 2.4), .03); put(y, st(fades(np.sign(np.sin(TAU * 120 * _t(1.1))) * .10, .01, .3)), .03); return reverb(y, .20, .9)
def pa_chime():      # ding-dong out of a bad loudspeaker
    y = buf(2.0); [put(y, st(filt(np.sin(TAU * f * _t(1.1)) * np.exp(-_t(1.1) * 3.2) + .4 * np.sin(TAU * f * 2.76 * _t(1.1)) * np.exp(-_t(1.1) * 6), ("bp", 1100, .5))), s) for f, s in ((784, 0), (622, .42))]; return reverb(y, .35, 1.6)
def home_phone():      # a cordless phone of 1998: two warbling rings
    y = buf(2.0); [put(y, st(fades(np.tanh(np.sin(TAU * np.where(np.sin(TAU * 13 * _t(.62)) > 0, 1480., 1180.) * _t(.62)) * 2.2) * .8, .006, .03)), s) for s in (0, .86)]; return reverb(y, .22, 1.0)
def zipper():
    d = .42; t = _t(d); y = buf(.6); put(y, st(filt(noise(R, len(t)), ("bp", 3200, .7)) * (np.sin(TAU * np.cumsum(60 + 190 * t / d) / SR) > 0) * fades(np.ones(len(t)), .02, .05) * 2), 0); return y
def antenna():      # a telescopic antenna clicks out
    y = buf(.6); [put(y, st(modes([(2100 + 340 * i, .02, 1), (4300 + 500 * i, .012, .6)], .08, R)), .02 + i * .085) for i in range(5)]; return reverb(y, .10, .4)
def school_bell():
    y = buf(2.2); [put(y, st(modes([(1240, .20, 1), (2480, .12, .7), (3390, .08, .6), (5200, .05, .4)], .3, R)), i * .045) for i in range(34)]; return reverb(y, .30, 1.4)
def crowd_ooh():      # forty kids: ooooh!, voices as filtered saws that slide up and fall
    d = 1.8; t = _t(d); y = buf(2.4)
    for i in range(26): f = R.choice([1, 1.5, 2]) * R.uniform(150, 215) * (1 + .32 * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 + .008 * np.sin(TAU * R.uniform(4, 6) * t + i)); x = saw(f); put(y, st(fades(filt(x, ("bp", 430, 1.4)) + .5 * filt(x, ("bp", 820, 1.8)), .10, .7)) * R.uniform(.5, 1) * np.array([1 - (i % 5) / 6, .3 + (i % 5) / 6]), R.uniform(0, .13))
    return reverb(y, .30, 1.4)
def ring_drop():      # glass clink, slow fall, wet plop
    y = buf(1.5); put(y, st(modes([(3950, .30, 1), (6320, .20, .6), (8100, .12, .4)], 1., R)), 0); put(y, st(chirp(1500 * np.exp(-_t(.5) * 2.2) + 300) * .18 * np.exp(-_t(.5) * 2)), .10); put(y, st(nz(.25, .05, ("lp", 900)) * 4), .62); put(y, st(chirp(180 + 420 * _t(.16) / .16) * np.exp(-_t(.16) * 12) * 1.2), .66); return reverb(y, .20, .9)


ALL = ["camera_flashes", "tray_crash", "mic_feedback", "pa_static", "pa_chime", "home_phone", "zipper", "antenna", "school_bell", "crowd_ooh", "ring_drop", *OLD]
if __name__ == "__main__":
    os.makedirs(O, exist_ok=True)
    for n in sys.argv[1:] or ALL:
        y = (globals()[n] if n not in OLD else getattr(importlib.import_module(OLD[n]), n))(); m = max(1e-6, np.abs(y).max()); y = y / m
        if n in ("slow_clap", "camera_flashes", "tray_crash"): y = np.tanh(y * 3.5); y /= np.abs(y).max()
        assert np.isfinite(y).all(), n; K.save(f"{O}/{n}.wav", y * .9); print(f"{n:16} {len(y) / SR:.2f} s  {20 * np.log10(np.sqrt((y ** 2).mean())):.1f} dB")
