#!/usr/bin/env python3
"""
make_series.py - turn one clip into a multi-part series.

The whole series lives in series_plan.json (episodes -> shots -> prompts).
Video clips live in clips/epNN/shotNN.mp4  (e.g. clips/ep01/shot02.mp4).

Commands
  python make_series.py status                     # which clips exist / are missing
  python make_series.py script                     # write SERIES_SCRIPT.md + prompts/*.txt
  python make_series.py generate --episode 1       # make missing clips with Google Veo (paid API)
  python make_series.py build                      # assemble every episode -> episodes/
  python make_series.py build --episode 2          # just one episode
  python make_series.py build --placeholders       # fill missing shots with labeled slates (preview)
  python make_series.py build --size 4k --best     # bigger + best quality
  python make_series.py build --vertical           # 9:16 versions for TikTok/Reels/Shorts
  python make_series.py build --season             # also join all episodes into one long video

Requires: ffmpeg + ffprobe on PATH, Python 3.8+.
'generate' also needs:  pip install google-genai   and  GEMINI_API_KEY set.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from upscale import SIZES, need, probe, target_size, video_filter  # noqa: E402

PLAN = HERE / "series_plan.json"
CLIPS = HERE / "clips"
EPISODES = HERE / "episodes"
PROMPTS = HERE / "prompts"
FPS = "24"

# Colors (ffmpeg 0xRRGGBB)
NAVY = "0x0b1f3a"
CYAN = "0x5ee7ff"
WHITE = "0xffffff"

FONT_CANDIDATES = [
    # macOS
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    # Windows
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    # Linux
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
]


# ---------------------------------------------------------------- helpers
def load_plan():
    with open(PLAN, encoding="utf-8") as f:
        return json.load(f)


def clip_path(ep, shot):
    return CLIPS / f"ep{ep['number']:02d}" / f"{shot['id']}.mp4"


def full_prompt(plan, shot):
    """Style + character sheet + shot action. Same style text every time keeps shots consistent."""
    chars = " ".join(plan["characters"][c] for c in shot.get("characters", []) if c in plan["characters"])
    return f"{plan['style']} {chars} {shot['prompt']}".strip()


def find_font(user_font=None):
    for f in ([user_font] if user_font else []) + FONT_CANDIDATES:
        if f and Path(f).exists():
            return Path(f)
    return None


def ff(cmd, cwd):
    """Run ffmpeg quietly in cwd (text/font files are referenced by relative name -> no path escaping)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + [str(c) for c in cmd],
                       cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ffmpeg failed:\n  ffmpeg " + " ".join(str(c) for c in cmd) + "\n" + r.stderr)


def enc():
    return ["-c:v", "libx264", "-preset", ENC_PRESET, "-crf", ENC_CRF, "-r", FPS,
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]


ENC_PRESET, ENC_CRF = "veryfast", "18"


class Text:
    """Writes text to small files in the temp dir so drawtext never needs quoting tricks."""

    def __init__(self, tmp, font):
        self.tmp, self.n = tmp, 0
        self.font_opt = ""
        if font:
            shutil.copy(font, tmp / ("font" + font.suffix))
            self.font_opt = f"fontfile=font{font.suffix}:"

    def draw(self, text, size, color, x, y, extra=""):
        self.n += 1
        name = f"t{self.n}.txt"
        (self.tmp / name).write_text(text, encoding="utf-8")
        return (f"drawtext={self.font_opt}textfile={name}:expansion=none:fontsize={size}:"
                f"fontcolor={color}:x={x}:y={y}:line_spacing={int(size * 0.35)}{extra}")

    def centered(self, text, size, color, y, wrap=None):
        """Each wrapped line drawn separately and centered (works on any ffmpeg version).
        Returns (filters, y_after_last_line)."""
        out = []
        for para in text.split("\n"):
            for line in (textwrap.wrap(para, wrap) if wrap and para else [para]):
                if line:
                    out.append(self.draw(line, size, color, "(w-text_w)/2", str(int(y))))
                y += size * 1.3
        return out, y


def silent_card(tmp, out, w, h, secs, filters):
    vf = ",".join(filters) if filters else "null"
    ff(["-f", "lavfi", "-i", f"color=c={NAVY}:s={w}x{h}:r={FPS}:d={secs}",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-vf", vf + ",format=yuv420p", "-t", secs, *enc(), out.name], cwd=tmp)


# ---------------------------------------------------------------- cards
def scale_and_wrap(w, h):
    """Font scale from the short side; wrap long lines on vertical video."""
    return min(w, h) / 1080, (w < h)


def title_card(tmp, txt, plan, ep, w, h, out):
    s, vert = scale_and_wrap(w, h)
    top = h * (0.36 if vert else 0.30)
    f, y = txt.centered(plan["series_title"], int(44 * s), CYAN, top + 40 * s, 26 if vert else None)
    f2, y = txt.centered(f"EPISODE {ep['number']}", int(64 * s), WHITE, y + 20 * s)
    f3, y = txt.centered(ep["title"].upper(), int(92 * s), WHITE, y + 10 * s, 14 if vert else None)
    box = (f"drawbox=x={int(w*0.06)}:y={int(top)}:w={int(w*0.88)}:h={int(y - top + 30*s)}:"
           f"color={CYAN}@0.9:t={max(2,int(4*s))}")
    silent_card(tmp, out, w, h, "3", [box] + f + f2 + f3 +
                ["fade=t=in:st=0:d=0.4,fade=t=out:st=2.6:d=0.4"])


def progress_card(tmp, txt, plan, ep, next_ep, w, h, out):
    s, vert = scale_and_wrap(w, h)
    pct = ep["progress_end"]
    label = "MAIN QUEST COMPLETE" if pct >= 100 else "QUEST PROGRESS"
    f, y = txt.centered(label, int(56 * s), CYAN, h * (0.36 if vert else 0.30), 16 if vert else None)
    f2, y = txt.centered(f"{pct}%", int(110 * s), WHITE, y)
    f += f2
    bw, bh = int(w * (0.80 if vert else 0.64)), int(60 * s)
    bx, by = (w - bw) // 2, int(y + 10 * s)
    fill = max(1, int(bw * pct / 100))
    f += [f"drawbox=x={bx}:y={by}:w={bw}:h={bh}:color={CYAN}@0.9:t={max(2,int(4*s))}",
          f"drawbox=x={bx}:y={by}:w={fill}:h={bh}:color={CYAN}@0.75:t=fill"]
    nxt = (f"NEXT: EPISODE {next_ep['number']} - {next_ep['title'].upper()}" if next_ep else
           plan.get("finale_text", "NEW QUEST UNLOCKED: SURVIVE FRESHMAN YEAR") if pct >= 100 else "")
    if nxt:
        f += txt.centered(nxt, int(40 * s), WHITE, by + bh + 70 * s, 28 if vert else None)[0]
    f.append("fade=t=in:st=0:d=0.4,fade=t=out:st=3.1:d=0.4")
    silent_card(tmp, out, w, h, "3.5", f)


def placeholder(tmp, txt, plan, ep, shot, w, h, out):
    s, vert = scale_and_wrap(w, h)
    secs = str(plan.get("default_shot_seconds", 8))
    width = 36 if vert else 62
    body = textwrap.fill(shot["description"], width=width)
    if shot.get("dialogue"):
        body += "\n\n" + textwrap.fill(shot["dialogue"], width=width)
    f = [
        txt.draw(f"PLACEHOLDER  |  EP{ep['number']:02d} {shot['id'].upper()}", int(40 * s), CYAN,
                 "(w-text_w)/2", f"{int(h*0.12)}"),
        txt.draw(body, int(38 * s), WHITE, "(w-text_w)/2", "(h-text_h)/2"),
        txt.draw(f"add clip: clips/ep{ep['number']:02d}/{shot['id']}.mp4", int(30 * s), CYAN,
                 "(w-text_w)/2", f"{int(h*0.85)}"),
    ]
    silent_card(tmp, out, w, h, secs, f)


def normalize(tmp, src, w, h, vertical, out):
    """Upscale/fit any clip to the episode format, guarantee an audio track."""
    info = probe(src)
    vf = video_filter(w, h, vertical, sharpen=(info["h"] < h))
    cmd = ["-i", Path(src).resolve()]
    if info["has_audio"]:
        amap = "0:a:0"
    else:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = "1:a:0"
    cmd += ["-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", amap,
            "-shortest", *enc(), out.name]
    ff(cmd, cwd=tmp)


def concat(tmp, parts, out):
    lst = tmp / "list.txt"
    lst.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    ff(["-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy",
        "-movflags", "+faststart", Path(out).resolve()], cwd=tmp)


# ---------------------------------------------------------------- commands
def cmd_status(plan, _a):
    total = have = 0
    for ep in plan["episodes"]:
        print(f"\nEpisode {ep['number']}: {ep['title']}  ({ep['progress_start']}% -> {ep['progress_end']}%)")
        for shot in ep["shots"]:
            p = clip_path(ep, shot)
            ok = p.exists()
            total += 1
            have += ok
            print(f"  [{'x' if ok else ' '}] {p.relative_to(HERE)}  - {shot['description'][:70]}")
    print(f"\n{have}/{total} clips ready. Missing clips can be generated (generate) "
          f"or previewed as slates (build --placeholders).")


def cmd_script(plan, _a):
    PROMPTS.mkdir(exist_ok=True)
    lines = [f"# {plan['series_title']}", "", f"*{plan['tagline']}*", "",
             f"{len(plan['episodes'])} episodes, about {plan['default_shot_seconds']} seconds per shot.", "",
             "## Characters", ""]
    lines += [f"- **{k}**: {v}" for k, v in plan["characters"].items()]
    lines += ["", "## Visual style", "", plan["style"], ""]
    for ep in plan["episodes"]:
        lines += [f"## Episode {ep['number']}: {ep['title']}", "",
                  f"*{ep['logline']}*  Quest progress: {ep['progress_start']}% to {ep['progress_end']}%", ""]
        for i, shot in enumerate(ep["shots"], 1):
            lines += [f"### Shot {i} (`clips/ep{ep['number']:02d}/{shot['id']}.mp4`)", "",
                      shot["description"], ""]
            if shot.get("dialogue"):
                lines += [f"> {shot['dialogue']}", ""]
            if shot.get("hud"):
                lines += [f"HUD: `{shot['hud']}`", ""]
            if shot.get("generate", True) and shot.get("prompt"):
                fp = full_prompt(plan, shot)
                name = f"ep{ep['number']:02d}_{shot['id']}.txt"
                (PROMPTS / name).write_text(fp + "\n", encoding="utf-8")
                lines += [f"Video prompt (`prompts/{name}`):", "", "```", fp, "```", ""]
            else:
                lines += ["*(Uses your original clip.)*", ""]
    (HERE / "SERIES_SCRIPT.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote SERIES_SCRIPT.md and {len(list(PROMPTS.glob('*.txt')))} prompt files in prompts/")


def cmd_generate(plan, a):
    try:
        from google import genai
        from google.genai import types
    except ImportError:
        sys.exit("generate needs the Google GenAI SDK:  pip install google-genai")
    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        sys.exit("Set GEMINI_API_KEY first (get one at https://aistudio.google.com/apikey).")
    client = genai.Client()
    model = a.model or os.environ.get("VEO_MODEL", "veo-3.1-generate-preview")
    todo = [(ep, s) for ep in plan["episodes"] if a.episode in (None, ep["number"])
            for s in ep["shots"] if s.get("generate", True) and s.get("prompt")
            and (a.force or not clip_path(ep, s).exists())]
    if not todo:
        print("Nothing to generate - all clips exist (use --force to redo).")
        return
    print(f"Generating {len(todo)} clip(s) with {model}. This uses paid API credits.")
    for ep, shot in todo:
        out = clip_path(ep, shot)
        out.parent.mkdir(parents=True, exist_ok=True)
        print(f"  EP{ep['number']:02d} {shot['id']} ...", flush=True)
        op = client.models.generate_videos(
            model=model, prompt=full_prompt(plan, shot),
            config=types.GenerateVideosConfig(aspect_ratio=plan.get("aspect_ratio", "16:9")))
        while not op.done:
            time.sleep(10)
            op = client.operations.get(op)
        if getattr(op, "error", None):
            print(f"    FAILED: {op.error}")
            continue
        vids = getattr(op.response, "generated_videos", None) or []
        if not vids:
            print("    FAILED: no video returned (prompt may have been filtered). Edit the prompt and retry.")
            continue
        client.files.download(file=vids[0].video)
        vids[0].video.save(str(out))
        print(f"    saved {out.relative_to(HERE)}")


def build_episode(plan, ep, next_ep, a, font):
    w, h = target_size(a.size, a.vertical)
    tag = f"{a.size}" + ("_vertical" if a.vertical else "")
    safe_title = "".join(c if c.isalnum() else "_" for c in ep["title"]).strip("_")
    out = EPISODES / f"EP{ep['number']:02d}_{safe_title}_{tag}.mp4"
    missing = [s["id"] for s in ep["shots"] if not clip_path(ep, s).exists()]
    if missing and not a.placeholders:
        print(f"Episode {ep['number']}: SKIPPED - missing {', '.join(missing)} "
              f"(generate them, add them, or use --placeholders)")
        return None
    print(f"Episode {ep['number']}: {ep['title']} -> {out.relative_to(HERE)}")
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        txt = Text(tmp, font)
        parts = []
        if not a.no_cards:
            p = tmp / "00_title.mp4"
            title_card(tmp, txt, plan, ep, w, h, p)
            parts.append(p)
        for i, shot in enumerate(ep["shots"], 1):
            p = tmp / f"{i:02d}_{shot['id']}.mp4"
            src = clip_path(ep, shot)
            if src.exists():
                normalize(tmp, src, w, h, a.vertical, p)
            else:
                placeholder(tmp, txt, plan, ep, shot, w, h, p)
            print(f"   - {shot['id']} {'ok' if src.exists() else '(placeholder)'}")
            parts.append(p)
        if not a.no_cards:
            p = tmp / "99_progress.mp4"
            progress_card(tmp, txt, plan, ep, next_ep, w, h, p)
            parts.append(p)
        EPISODES.mkdir(exist_ok=True)
        concat(tmp, parts, out)
    print(f"   done ({probe(out)['duration']:.1f}s)")
    return out


def cmd_build(plan, a):
    global ENC_PRESET, ENC_CRF
    if a.best:
        ENC_PRESET, ENC_CRF = "slow", "16"
    font = find_font(a.font)
    if not font:
        print("Note: no font file found; using ffmpeg's default font (pass --font path/to/font.ttf).")
    eps = plan["episodes"]
    built = []
    for i, ep in enumerate(eps):
        if a.episode not in (None, ep["number"]):
            continue
        nxt = eps[i + 1] if i + 1 < len(eps) else None
        r = build_episode(plan, ep, nxt, a, font)
        if r:
            built.append(r)
    if a.season and len(built) > 1:
        tag = f"{a.size}" + ("_vertical" if a.vertical else "")
        out = EPISODES / f"FULL_SEASON_{tag}.mp4"
        with tempfile.TemporaryDirectory() as t:
            tmp = Path(t)
            parts = []
            for b in built:
                dst = tmp / b.name
                shutil.copy(b, dst)
                parts.append(dst)
            concat(tmp, parts, out)
        print(f"Full season -> {out.relative_to(HERE)} ({probe(out)['duration']:.1f}s)")
    print(f"\nBuilt {len(built)} episode(s) in {EPISODES.relative_to(HERE)}/")


def main():
    p = argparse.ArgumentParser(description="Build a multi-part video series from series_plan.json")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="show which clips exist")
    sub.add_parser("script", help="write SERIES_SCRIPT.md and prompts/*.txt")
    g = sub.add_parser("generate", help="generate missing clips with Google Veo (paid)")
    g.add_argument("--episode", type=int)
    g.add_argument("--model", help="Veo model id (default: $VEO_MODEL or veo-3.1-generate-preview)")
    g.add_argument("--force", action="store_true", help="regenerate even if the clip exists")
    b = sub.add_parser("build", help="assemble episodes")
    b.add_argument("--episode", type=int)
    b.add_argument("--size", choices=list(SIZES), default="1080p")
    b.add_argument("--vertical", action="store_true")
    b.add_argument("--best", action="store_true")
    b.add_argument("--placeholders", action="store_true")
    b.add_argument("--season", action="store_true")
    b.add_argument("--no-cards", action="store_true", help="skip title and progress cards")
    b.add_argument("--font")
    a = p.parse_args()
    need("ffmpeg")
    need("ffprobe")
    plan = load_plan()
    {"status": cmd_status, "script": cmd_script, "generate": cmd_generate, "build": cmd_build}[a.cmd](plan, a)


if __name__ == "__main__":
    main()
