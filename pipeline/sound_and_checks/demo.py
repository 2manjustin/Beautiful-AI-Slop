"""demo.py : a small film that shows the captions, with humming tones as voices. No graphics card, no real voice, under a minute.

It makes episode 99 in the work folder: Leo and Mom talk at the same time, then Mom and Grandpa, who normally have the same colour.
Result: film/preview.mp4 and captions.jpg. The full check is run at the end. It must say NOT CHECKED or FAIL for everything the demo
does not have (finished pictures, real voices): that is correct."""
import sys
from pathlib import Path

import build_audio, captions, check, common, make_film
from common import Stop, paths
from episode import Episode, tokens
import numpy as np
from PIL import Image

NAME = 99
SETTINGS = {
    "demo": True, "episode": 99, "title": "Caption demo", "fps": 24, "size": [1080, 1920], "max_seconds": 45.0,
    "loudness": {"lufs": -14.0, "true_peak": -1.0},
    "open_loop": {"question": "What is the essay about?", "opens": "s1", "answered": "s3", "hidden": ["dumpling"], "hidden_until": "s3"},
    "shots": [{"id": "s1", "frames": 96}, {"id": "s2", "frames": 108, "beats": {"pop": 0.2}}, {"id": "s3", "frames": 132, "beats": {"scratch": 0.1}}],
    "vo_lines": [
        {"id": "1_leo", "character": "leo", "text": "One hour left. This essay is my whole life.", "at": "s1+0.3"},
        {"id": "2_leo", "character": "leo", "text": "I only need five more minutes, I promise you!", "yell_from": "FIVE", "at": "s2+0.3"},
        {"id": "3_mom", "character": "mom", "text": "You said that an hour ago. Dishes. Now.", "at": "s2+0.9"},
        {"id": "4_mom", "character": "mom", "text": "Who eats a giant dumpling at midnight?", "at": "s3+0.4", "punch": "midnight"},
        {"id": "5_grandpa", "character": "grandpa", "text": "I was hungry, leave me alone.", "say": "我饿了，别管我。", "at": "s3+1.3"}],
    "sfx": [{"sound": "cartoon_pop", "at": "s2.pop", "gain": 3}, {"sound": "record_scratch", "at": "s3.scratch", "gain": 2}],
    "music": [{"style": "lofi", "from": "s1", "until": "s2", "gain": -4, "fade_in": 0.3}],
    "music_mute_windows": [{"before": "s2", "seconds": 0.2, "why": "Mom starts"}],
    "hud_states": [{"title": "MOM AGGRO: 80%", "color": "orange", "bar": 0.8, "from": "s2.pop", "to": "s2.end"}]}


def hum(line, word=.30, gap=.02, stop=.20):
    """one hum per word, with true word times. "heard" stays empty: a tone says no words, and the check must say so"""
    K = common.sound_kit()
    t, W, S = .05, [], tokens(line["text"])
    pitch = {"leo": 170, "mom": 230}.get(line["character"], 120)
    y = np.zeros(K._n(.15 + sum(word + gap + (stop if w[-1] in ".?!" else 0) for w in S)))
    for w in S:
        a = np.arange(K._n(word)) / K.SR * 2 * np.pi * pitch
        K.put(y, K.fades(sum(np.sin(a * k) / k for k in (1, 2, 3)), .03, .05), t, .3)
        W.append([w.strip(".,?!\u2014\u2026:"), round(t, 3), round(t + word, 3)])
        t += word + gap + (stop if w[-1] in ".?!" else 0)
    K.save(line["wav"], K.st(y))
    common.save(Path(line["wav"]).with_suffix(".json"), dict(line=line["id"], text=line["text"], lead=.05, end=W[-1][2], words=W, heard="",
                                                             sound=common.file_sha(line["wav"]), source="demo hum"))


def write(n, settings, **k):
    """makes the episode with humming voices"""
    file = paths.episode_config(n)
    if file.exists() and not common.load(file).get("demo"):
        raise Stop(f"{file} is a real episode. The demo does not touch it")
    common.save(file, settings)
    for line in Episode(n).lines.values():
        hum(line, **k)
    return Episode(n)


def stand_in(E):
    """backgrounds: slices of a benchmark picture, never a new render"""
    with Image.open(paths.kit("quality_benchmark", "original_F2.png")) as im:
        im = im.convert("RGB")
        w = im.height * 9 // 16
        for i, c in enumerate(E.shots):
            x = (im.width - w) * i // max(1, len(E.shots) - 1)
            folder = E.folder / "stand_in" / c["id"]
            folder.mkdir(parents=True, exist_ok=True)
            tile = im.crop((x, 0, x + w, im.height)).resize((540, 960), Image.LANCZOS)
            for f in range(1, c["frames"] + 1):
                tile.save(folder / f"{f:04d}.png", compress_level=1)


def run(a):
    for c in SETTINGS["shots"]:
        c["pictures"] = {"tests": [f"EPISODE_FOLDER/stand_in/{c['id']}"]}
    E = write(NAME, SETTINGS)
    stand_in(E)
    build_audio.mix(E)
    film = make_film.make(E, False)
    C = captions.make(E)
    for q in C:
        print(f"  {q['t0']:5.2f}-{q['t1']:5.2f} s  row {q['row'] + 1}  {q['color']}  {q['who']:8} {q['text']}")
    captions.sheet(E, C, E.folder / "captions.jpg", paths.kit("quality_benchmark", "floor_F1.png"))
    check.report(NAME)
    print("look at:", film, "and", E.folder / "captions.jpg")
    return 0


if __name__ == "__main__":
    common.main(run)
