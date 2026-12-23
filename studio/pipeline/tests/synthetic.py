"""synthetic.py: an invented mini series for the tests. Pictures are drawn shapes, "voices" are tones with known word times. Nothing here is a real voice or a real shot."""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import manifest as M, sound_kit as K

SERIES, EP = "lighthouse-mail", "ep01"
FRAMES = 24      # per shot


def write(p, d): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(json.dumps(d, indent=1, ensure_ascii=False))


def voice(path, text, seed=1, word=.24, gap=.05, lead=.1):
    """one tone per word; NAME.json beside it holds the exact word times"""
    T = M.tokens(text); n = K._n(lead + len(T) * (word + gap) + .1); y = np.zeros(n); W = []
    for i, w in enumerate(T):
        a = lead + i * (word + gap); t = K._t(word); f = 170 + 35 * ((i + seed) % 4); K.put(y, K.fades(sum(np.sin(K.TAU * f * h * t) / h for h in range(1, 7)), .01, .02), a, .2); W.append([w.strip(".,?!—…"), round(a, 3), round(a + word, 3)])
    os.makedirs(os.path.dirname(path), exist_ok=True); K.save(path, K.st(y)); write(path[:-4] + ".json", dict(words=W, heard="synthetic")); return W


def shot(folder, n, colour, frames=FRAMES, size=(1080, 1920)):
    os.makedirs(folder, exist_ok=True)
    for f in range(1, frames + 1):
        im = Image.new("RGB", size, colour); d = ImageDraw.Draw(im); x = 200 + 25 * f; d.ellipse((x, 700 + 40 * n, x + 260, 960 + 40 * n), fill=(240, 220, 150)); im.save(f"{folder}/{f:04d}.png", compress_level=1)


def config():
    words = dict(status="approved", by="tester", user_words="invented for the test", date="2026-01-01")
    line = lambda i, who, text, at, **k: dict(dict(id=i, character=who, text=text, at=at, delivery="", take="t1", import_from=f"voices/takes/{i}.wav", voice_settings=dict(language="English"), on_camera=True, approval=words), **k)
    return dict(episode=1, title="The Wrong Letter", fps=24, size=[1080, 1920], max_seconds=45.0, loudness=dict(lufs=-14.0, true_peak=-1.0), open_loop=dict(question="Who wrote it?", opens="a", second_loop="c", answered="d.open"), props=[dict(name="letter", planted="a.drop", returns="d.open")],
                shots=[dict(id=i, beat=i, frames=FRAMES, visual="shape " + i, beats=b, speaker=s, expressions=e, pictures=dict(final=f"pictures/{i}/graded", tests=[f"tests/{i}/**/motion"]), approval=words) for i, b, s, e in (("a", {"drop": .3}, None, {}), ("b", {}, "keeper", {"keeper": "tired"}), ("c", {}, "gull", {"gull": "smug"}), ("d", {"open": .2}, None, {"keeper": "shocked"}))],
                vo_lines=[line("1_keeper", "keeper", "Not my letter.", "b+0.05"), line("2_gull", "gull", "Then READ IT!", "c+0.05", yell_from="READ")],
                sfx=[dict(sound="vine_boom", at="a.drop", gain=2, bus="front"), dict(sound="buoy", at="2_gull:READ", gain=-3), dict(sound="timer_tick", at="d", until="d.end", fill=True, gain=-10)],
                music=[{"style": "lofi", "from": "a.drop+0.2", "until": "d", "gain": -4, "fade_in": .3}], music_mute_windows=[dict(before="d", seconds=.2, why="the answer")],
                hud_states=[{"title": "MAIL: 1/2", "color": "cyan", "from": "a.drop", "to": "a.end"}, {"title": "MOOD: 5%", "color": "red", "bar": .05, "flash": True, "from": "2_gull:READ", "to": "c.end"}],
                graphics=[{"file": "art/stamp.png", "from": "d.open", "to": "d.end", "xy": [.5, .6], "w": .4}], captions=dict(strict=True, overrides=[]))


def series(root, pictures=True, voices=True):
    """a whole small series in root: projects/, media/, build/, voice_cache/"""
    P = f"{root}/projects/{SERIES}"; E = f"{P}/episodes/{EP}"; media = f"{root}/media/{SERIES}/{EP}"; d = config(); write(E + "/config.json", d)
    write(P + "/captions.json", dict(colors=dict(keeper="#FFFFFF", gull="#FFD84A"))); write(P + "/voices/pronunciations.json", {"_": "written -> spoken", "letter": "let-ter"})
    os.makedirs(P + "/sounds", exist_ok=True); t = K._t(.4); K.save(P + "/sounds/buoy.wav", K.st(K.fades(np.sin(K.TAU * 620 * t) * np.exp(-t / .12) * .5, .002, .05)))
    os.makedirs(E + "/art", exist_ok=True); Image.new("RGBA", (400, 200), (200, 40, 40, 255)).save(E + "/art/stamp.png")
    if voices:
        for k, l in enumerate(d["vo_lines"]): voice(f"{P}/{l['import_from']}", l["text"], k + 1)
    if pictures:
        for n, c in enumerate(d["shots"]): shot(f"{media}/pictures/{c['id']}/graded", n, (40 + 40 * n, 70, 120 - 20 * n)); write(f"{media}/pictures/{c['id']}/check.json", dict(ok=True))
    return P, E, media


def env(root):
    e = {k: v for k, v in os.environ.items() if not k.startswith("STUDIO_")}; none = f"{root}/machine.json"; write(none, {}); os.makedirs(root + "/tmp", exist_ok=True)
    e.update(TMPDIR=f"{root}/tmp", STUDIO_MACHINE=none, STUDIO_PROJECTS_ROOT=f"{root}/projects", STUDIO_BUILD_ROOT=f"{root}/build", STUDIO_MEDIA_ROOT=f"{root}/media", STUDIO_VOICE_CACHE=f"{root}/voice_cache", STUDIO_TEMP_DIR=f"{root}/tmp", PYTHONDONTWRITEBYTECODE="1"); return e
