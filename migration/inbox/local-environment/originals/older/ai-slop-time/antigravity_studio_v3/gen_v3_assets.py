"""Generate stimulating Chinese takeout wall decor, neon signs, menu boards,
AND the upgraded '$90,000 vs $14' viral hook audio + Whisper pop-in ASS captions.
"""

import asyncio
import json
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts
import whisper

ROOT = Path("antigravity_studio_v3")
TEX = ROOT / "textures"
AUD = ROOT / "audio"
TEX.mkdir(parents=True, exist_ok=True)
AUD.mkdir(parents=True, exist_ok=True)


def get_font(size: int):
    for p in (r"C:\Windows\Fonts\ariblk.ttf", r"C:\Windows\Fonts\arialbd.ttf"):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def copy_v2_textures():
    src = Path("antigravity_studio_v2/textures")
    for f in src.glob("*.png"):
        shutil.copy2(f, TEX / f.name)


def make_menu_board():
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (242, 224, 186, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, W - 10, H - 10], outline=(168, 28, 32, 255), width=20)
    d.rectangle([30, 30, W - 30, 128], fill=(168, 28, 32, 255))
    d.text((195, 38), "JADE GARDEN", font=get_font(76), fill=(255, 220, 92, 255))
    items = [
        ("1. DUMPLINGS", "$7"),
        ("2. BAO BUNS", "$5"),
        ("3. FRIED RICE", "$9"),
        ("4. LO MEIN", "$10"),
        ("5. HOT TEA", "$2"),
        ("6. FORTUNE", "FREE"),
    ]
    f_it = get_font(42)
    for i, (name, price) in enumerate(items):
        col = i % 2
        row = i // 2
        x = 62 + col * 475
        y = 165 + row * 105
        d.text((x, y), name, font=f_it, fill=(46, 28, 18, 255))
        d.text((x + 315, y), price, font=f_it, fill=(176, 30, 30, 255))
    img.save(TEX / "menu_board.png")


def make_fu_banner():
    S = 512
    img = Image.new("RGBA", (S, S), (186, 24, 28, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([18, 18, S - 18, S - 18], outline=(248, 206, 86, 255), width=18)
    d.rectangle([50, 50, S - 50, S - 50], outline=(248, 206, 86, 255), width=8)
    # Stylized bold golden emblem lines (no CJK font dependency!)
    gold = (248, 210, 92, 255)
    d.rectangle([232, 110, 280, 400], fill=gold)
    d.rectangle([140, 165, 372, 208], fill=gold)
    d.rectangle([120, 250, 392, 290], fill=gold)
    d.rectangle([165, 332, 347, 370], fill=gold)
    img.save(TEX / "fu_banner.png")


def make_neon_open():
    W, H = 768, 384
    img = Image.new("RGBA", (W, H), (14, 14, 26, 255))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([18, 18, W - 18, H - 18], radius=48, outline=(0, 232, 255, 255), width=22)
    d.text((135, 92), "OPEN", font=get_font(168), fill=(255, 76, 138, 255))
    img.save(TEX / "neon_open.png")


def make_poster_dish():
    W, H = 512, 640
    img = Image.new("RGBA", (W, H), (36, 24, 18, 255))
    d = ImageDraw.Draw(img)
    d.rectangle([14, 14, W - 14, H - 14], outline=(232, 186, 68, 255), width=16)
    d.rectangle([42, 42, W - 42, 450], fill=(178, 38, 32, 255))
    # Stylized golden bowl & steam graphic
    d.ellipse([106, 240, 406, 400], fill=(248, 244, 236, 255))
    d.ellipse([126, 210, 386, 300], fill=(244, 198, 92, 255))
    for bx in (176, 246, 316):
        d.ellipse([bx - 38, 195, bx + 38, 255], fill=(255, 252, 244, 255))
    for sx in (180, 256, 332):
        d.arc([sx - 20, 75, sx + 20, 185], start=90, end=270, fill=(255, 255, 255, 220), width=12)
    d.text((92, 488), "HOT BAO", font=get_font(68), fill=(255, 218, 92, 255))
    img.save(TEX / "poster_dish.png")


LINES = [
    {
        "id": "s1_hook",
        "speaker": "LEO",
        "voice": "en-US-AndrewNeural",
        "rate": "+11%",
        "pitch": "+1Hz",
        "text": "Yale costs ninety thousand dollars a year. My family's takeout shop made fourteen dollars last Tuesday.",
        "hl": {"yale", "ninety", "thousand", "fourteen", "dollars", "tuesday"},
    },
    {
        "id": "s2_mom",
        "speaker": "MOM",
        "voice": "en-US-AvaNeural",
        "rate": "+14%",
        "pitch": "+3Hz",
        "text": "Leo! Table four needs hot dumplings right now! Move it!",
        "hl": {"leo", "dumplings", "now", "move"},
    },
    {
        "id": "s3_walk",
        "speaker": "LEO",
        "voice": "en-US-AndrewNeural",
        "rate": "+8%",
        "pitch": "-1Hz",
        "text": "Ugh, I hate this stuff. Plates by day, Ivy League dreams by night.",
        "hl": {"ugh", "hate", "stuff", "ivy", "league"},
    },
    {
        "id": "s4_elders",
        "speaker": "GRANDMA",
        "voice": "en-US-EmmaNeural",
        "rate": "-6%",
        "pitch": "-6Hz",
        "text": "Eat first, study second, grandson. You cannot enter Yale on an empty stomach.",
        "hl": {"eat", "first", "yale", "empty", "stomach"},
    },
    {
        "id": "s5_wu",
        "speaker": "MR_WU",
        "voice": "en-US-ChristopherNeural",
        "rate": "-5%",
        "pitch": "-9Hz",
        "text": "That college costs more than this building. Look at these overdue bills.",
        "hl": {"college", "building", "overdue", "bills"},
    },
    {
        "id": "s6_bot",
        "speaker": "BAOBOT",
        "voice": "en-US-EricNeural",
        "rate": "+14%",
        "pitch": "+12Hz",
        "text": "Beep boop. Emergency bao buns deployed. Comment shift or essay for part two.",
        "hl": {"beep", "boop", "bao", "buns", "shift", "essay", "two"},
    },
]


async def synth(text, out, voice, rate, pitch):
    for attempt in range(4):
        try:
            await edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch).save(str(out))
            return
        except Exception:
            if attempt == 3:
                raise
            await asyncio.sleep(1.5 * (attempt + 1))


def dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
            text=True,
        ).strip()
    )


def fmt_ass(seconds: float) -> str:
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    cs = int(round((seconds - int(seconds)) * 100))
    if cs >= 100:
        secs += 1
        cs -= 100
    return f"{hrs}:{mins:02d}:{secs:02d}.{cs:02d}"


def build_audio():
    model = whisper.load_model("base")
    t = 0.0
    files, beats, events = [], [], []
    for i, ln in enumerate(LINES):
        mp3 = AUD / f"{i}_{ln['id']}.mp3"
        if not mp3.exists() or mp3.stat().st_size == 0:
            asyncio.run(synth(ln["text"], mp3, ln["voice"], ln["rate"], ln["pitch"]))
        d = dur(mp3)
        files.append(mp3)
        beats.append({"id": ln["id"], "speaker": ln["speaker"], "start": round(t, 3), "duration": round(d, 3), "end": round(t + d, 3)})
        res = model.transcribe(str(mp3), language="en", word_timestamps=True, temperature=0.0)
        words = [w for s in res.get("segments", []) for w in s.get("words", [])]
        for j in range(0, len(words), 2):
            ch = words[j : j + 2]
            if not ch:
                continue
            ws, we = t + float(ch[0]["start"]), t + float(ch[-1]["end"])
            base_col = {"MOM": r"&H00FFFF&", "GRANDMA": r"&H00FFAA&", "MR_WU": r"&H00D7FF&", "BAOBOT": r"&H00FFD8&"}.get(ln["speaker"], r"&H00FFFFFF&")
            toks = []
            for w in ch:
                raw = w["word"].strip()
                clean = raw.lower().strip(".,!?\"'")
                toks.append((r"{\c&H00D7FF&}" + raw.upper() + r"{\c" + base_col + "}") if clean in ln["hl"] else raw.upper())
            anim = r"{\fscx86\fscy86\t(0,65,\fscx107\fscy107)\t(65,120,\fscx100\fscy100)}"
            events.append(f"Dialogue: 0,{fmt_ass(ws)},{fmt_ass(we)},Pop,,0,0,0,,{anim}{' '.join(toks)}")
        print(f"  {ln['id']} ({ln['speaker']}): {d:.2f}s")
        t += d

    concat = AUD / "concat.txt"
    concat.write_text("\n".join(f"file '{p.resolve().as_posix()}'" for p in files), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c:a", "libmp3lame", "-q:a", "2", str(AUD / "v3_vo.mp3")], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Pop,Arial Black,84,&H00FFFFFF,&H0000FFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,9,3,2,60,60,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    caps = (header + "\n".join(events) + "\n").replace("BELL BUNS", "BAO BUNS").replace("BOW BUNS", "BAO BUNS").replace("BAOBUN'S", "BAO BUNS")
    (AUD / "v3_caps.ass").write_text(caps, encoding="utf-8")
    (AUD / "beats.json").write_text(json.dumps({"total": round(t, 3), "beats": beats}, indent=2), encoding="utf-8")
    print(f"DONE V3 AUDIO: {t:.2f}s")


def main():
    copy_v2_textures()
    make_menu_board()
    make_fu_banner()
    make_neon_open()
    make_poster_dish()
    print(f"Prepared {len(list(TEX.glob('*.png')))} v3 textures")
    build_audio()


if __name__ == "__main__":
    main()
