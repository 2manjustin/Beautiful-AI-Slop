"""Build the full 16-cut sequential animated Episode 1 using ALL 16 original generated action frames + HyperFrames + multi-voice Edge TTS + Whisper."""

import asyncio
import json
import shutil
import subprocess
from pathlib import Path
import edge_tts
import whisper

ART_DIR = Path(r"C:\Users\justi\.gemini\antigravity\brain\a82d7598-6f10-4b17-8232-5b5fa89c6460")
WORK = Path("export/_work/ep1_seq")
PROJ = Path("ep1_seq_hf")
ASSETS = PROJ / "assets"
OUT = Path("export/episode_01_full_sequence.mp4")

BEATS = [
    {
        "id": "walk_in",
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+7%",
        "pitch": "+0Hz",
        "color": "#FFFFFF",
        "text": "Five thirty AM. Every single morning, I walk down this block, unlock the shop, and step straight back into the grind.",
        "highlight": {"five", "thirty", "am", "walk", "unlock", "grind"},
        "badge": None,
        "hud": True,
        "shots": [
            {
                "file": "roblox_boy_chinese_takeout_dawn_1797836083488.jpg",
                "from": {"scale": 1.08, "x": -28, "y": 10},
                "to": {"scale": 1.16, "x": 18, "y": -8},
                "shake": False,
                "bob": True,
            },
            {
                "file": "roblox_takeout_dawn_1797835787171.jpg",
                "from": {"scale": 1.05, "x": -10, "y": 8},
                "to": {"scale": 1.15, "x": 10, "y": -10},
                "shake": False,
                "bob": False,
            },
            {
                "file": "roblox_teen_takeout_entrance_1797836083934.jpg",
                "from": {"scale": 1.14, "x": 18, "y": 0},
                "to": {"scale": 1.04, "x": -12, "y": -10},
                "shake": False,
                "bob": True,
            },
        ],
    },
    {
        "id": "mom_yell",
        "speaker": "mom",
        "voice": "en-US-AvaNeural",
        "rate": "+10%",
        "pitch": "+3Hz",
        "color": "#9EF6FF",
        "text": "Hey! Where have you been? The phone is ringing and table four needs rice right now!",
        "highlight": {"hey", "phone", "rice", "now"},
        "badge": {"label": "MOM", "bg": "#00D4FF", "color": "#06151C"},
        "hud": False,
        "shots": [
            {
                "file": "roblox_chinese_kitchen_mom_1797835777908.jpg",
                "from": {"scale": 1.06, "x": 0, "y": 12},
                "to": {"scale": 1.16, "x": 0, "y": -8},
                "shake": True,
                "bob": False,
            },
            {
                "file": "roblox_chinese_mother_kitchen_scream_1797836094088.jpg",
                "from": {"scale": 1.10, "x": -10, "y": 0},
                "to": {"scale": 1.22, "x": 10, "y": -10},
                "shake": True,
                "bob": False,
            },
            {
                "file": "mother_angry_pointing_spatula_roblox_1797860772178.jpg",
                "from": {"scale": 1.08, "x": 10, "y": 4},
                "to": {"scale": 1.18, "x": -10, "y": -6},
                "shake": True,
                "bob": False,
            },
        ],
    },
    {
        "id": "teen_work",
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+7%",
        "pitch": "-1Hz",
        "color": "#FFFFFF",
        "text": "Ugh... I hate this stuff. Haul the boxes, grab the phone. So I hide my SAT flashcards behind the tip jar and study whenever nobody is looking.",
        "highlight": {"ugh", "hate", "this", "stuff", "sat", "flashcards", "tip", "jar"},
        "badge": None,
        "hud": False,
        "shots": [
            {
                "file": "roblox_boy_carrying_box_1797860755745.jpg",
                "from": {"scale": 1.06, "x": -18, "y": 6},
                "to": {"scale": 1.14, "x": 16, "y": -6},
                "shake": False,
                "bob": True,
            },
            {
                "file": "roblox_boy_frustrated_phone_1797836090322.jpg",
                "from": {"scale": 1.05, "x": 0, "y": -8},
                "to": {"scale": 1.16, "x": 0, "y": 10},
                "shake": True,
                "bob": False,
            },
            {
                "file": "roblox_teen_restaurant_counter_1797835779677.jpg",
                "from": {"scale": 1.04, "x": -14, "y": 0},
                "to": {"scale": 1.14, "x": 12, "y": -10},
                "shake": False,
                "bob": False,
            },
            {
                "file": "scene2_grind_v2_1797835368431.jpg",
                "from": {"scale": 1.12, "x": 12, "y": 6},
                "to": {"scale": 1.03, "x": -10, "y": -6},
                "shake": False,
                "bob": False,
            },
        ],
    },
    {
        "id": "dad_bills",
        "speaker": "dad",
        "voice": "en-US-ChristopherNeural",
        "rate": "-5%",
        "pitch": "-8Hz",
        "color": "#FFD84D",
        "text": "That dream college costs more than this whole building. Do you even see these overdue bills?",
        "highlight": {"dream", "college", "whole", "building", "overdue", "bills"},
        "badge": {"label": "DAD", "bg": "#FFD84D", "color": "#1E1400"},
        "hud": False,
        "shots": [
            {
                "file": "roblox_father_hallway_1797835778466.jpg",
                "from": {"scale": 1.03, "x": 0, "y": -8},
                "to": {"scale": 1.12, "x": 0, "y": 0},
                "shake": True,
                "bob": False,
            },
            {
                "file": "roblox_father_bills_closeup_v3_1797860832710.jpg",
                "from": {"scale": 1.10, "x": 0, "y": 6},
                "to": {"scale": 1.20, "x": 0, "y": -10},
                "shake": False,
                "bob": False,
            },
            {
                "file": "father_hallway_bills_roblox_v2_1797860794005.jpg",
                "from": {"scale": 1.10, "x": 0, "y": -4},
                "to": {"scale": 1.02, "x": 0, "y": 6},
                "shake": False,
                "bob": False,
            },
        ],
    },
    {
        "id": "late_night",
        "speaker": "kid",
        "voice": "en-US-AndrewNeural",
        "rate": "+2%",
        "pitch": "-2Hz",
        "color": "#FFFFFF",
        "text": "He never said he was proud. But at two AM, three hot bao buns always showed up beside my laptop. Episode one starts now.",
        "highlight": {"never", "proud", "two", "am", "bao", "buns", "episode", "one"},
        "badge": None,
        "hud": False,
        "shots": [
            {
                "file": "roblox_restaurant_2am_1797835784970.jpg",
                "from": {"scale": 1.05, "x": -10, "y": 8},
                "to": {"scale": 1.14, "x": 10, "y": -6},
                "shake": False,
                "bob": False,
            },
            {
                "file": "scene3_latenight_v2_1797835357505.jpg",
                "from": {"scale": 1.10, "x": 10, "y": 6},
                "to": {"scale": 1.02, "x": -8, "y": -4},
                "shake": False,
                "bob": False,
            },
            {
                "file": "roblox_teen_bao_buns_smile_1797861371806.jpg",
                "from": {"scale": 1.04, "x": 0, "y": 6},
                "to": {"scale": 1.15, "x": 0, "y": -10},
                "shake": False,
                "bob": False,
            },
        ],
    },
]


async def synth(text: str, out: Path, voice: str, rate: str, pitch: str) -> None:
    await edge_tts.Communicate(text, voice=voice, rate=rate, pitch=pitch).save(str(out))


def get_dur(path: Path) -> float:
    return float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            text=True,
        ).strip()
    )


def main() -> None:
    WORK.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)

    for cfg in ("hyperframes.json", "package.json", "meta.json"):
        src = Path("ep1_hf_scaffold") / cfg
        if src.exists():
            shutil.copy2(src, PROJ / cfg)

    print("[1/4] Synthesizing multi-voice dialogue & Whisper word timestamps...")
    model = whisper.load_model("base")

    timeline = 0.0
    audio_files = []
    all_shots = []
    captions = []
    beat_meta = []

    for i, b in enumerate(BEATS):
        mp3 = WORK / f"v2_{i}_{b['id']}.mp3"
        asyncio.run(synth(b["text"], mp3, b["voice"], b["rate"], b["pitch"]))
        dur = get_dur(mp3)
        audio_files.append(mp3)

        res = model.transcribe(str(mp3), language="en", word_timestamps=True, temperature=0.0)
        seg_words = [w for s in res.get("segments", []) for w in s.get("words", [])]

        for j in range(0, len(seg_words), 2):
            chunk = seg_words[j : j + 2]
            if not chunk:
                continue
            ws = round(timeline + float(chunk[0]["start"]), 3)
            we = round(timeline + float(chunk[-1]["end"]), 3)
            tokens = [
                {
                    "text": w["word"].strip().upper(),
                    "highlight": w["word"].strip().lower().strip(".,!?\"'") in b["highlight"],
                }
                for w in chunk
            ]
            captions.append({"start": ws, "end": we, "color": b["color"], "tokens": tokens})

        n_shots = len(b["shots"])
        shot_dur = dur / n_shots
        for s_idx, s in enumerate(b["shots"]):
            fname = f"v2_b{i}_s{s_idx}.jpg"
            shutil.copy2(ART_DIR / s["file"], ASSETS / fname)
            all_shots.append(
                {
                    "src": f"assets/{fname}",
                    "start": round(timeline + s_idx * shot_dur, 3),
                    "duration": round(shot_dur, 3),
                    "from": s["from"],
                    "to": s["to"],
                    "shake": s["shake"],
                    "bob": s["bob"],
                }
            )

        beat_meta.append(
            {
                "id": b["id"],
                "start": round(timeline, 3),
                "end": round(timeline + dur, 3),
                "badge": b["badge"],
                "hud": b["hud"],
            }
        )
        print(f"  {b['id']} ({n_shots} action frames): {dur:.2f}s")
        timeline += dur

    concat_txt = WORK / "v2_audio_concat.txt"
    concat_txt.write_text(
        "\n".join(f"file '{p.resolve().as_posix()}'" for p in audio_files), encoding="utf-8"
    )
    full_mp3 = WORK / "ep1_full_vo.mp3"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_txt),
            "-c:a",
            "libmp3lame",
            "-q:a",
            "2",
            str(full_mp3),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    print(f"[2/4] Building HyperFrames HTML ({len(all_shots)} sequential action cuts, {timeline:.2f}s)...")
    shots_html = [
        f'<div class="scene" id="scene-{i}" style="opacity:0; z-index:{i+1};">'
        f'  <img class="scene-img" id="img-{i}" src="{s["src"]}" alt="shot-{i}" />'
        f"</div>"
        for i, s in enumerate(all_shots)
    ]

    particles_html = [
        f'<div class="particle" id="p-{p}" style="left:{(p*53)%100}%; bottom:{-10+(p*17)%110}%; '
        f'width:{6+(p%4)*4}px; height:{6+(p%4)*4}px; '
        f'background:{"rgba(255,214,130,0.45)" if p%2==0 else "rgba(255,140,80,0.32)"};"></div>'
        for p in range(16)
    ]

    caps_html = [
        f'<div class="cap" id="cap-{idx}" style="opacity:0;">'
        + " ".join(
            f'<span style="color:{"#FFD84D" if t["highlight"] else c["color"]};">{t["text"]}</span>'
            for t in c["tokens"]
        )
        + "</div>"
        for idx, c in enumerate(captions)
    ]

    data_json = json.dumps(
        {
            "totalDuration": round(timeline, 3),
            "shots": all_shots,
            "beats": beat_meta,
            "captions": captions,
        }
    )

    html = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #0a0808; font-family: "Arial Black", "Impact", sans-serif; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #0a0808; }}
      .scene {{ position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden; background: #0a0808; }}
      .scene-img {{ width: 100%; height: 100%; object-fit: cover; transform-origin: center center; will-change: transform; }}
      #vignette {{ position: absolute; inset: 0; z-index: 20; pointer-events: none; background: radial-gradient(circle at 50% 42%, rgba(255,150,70,0.05) 0%, rgba(10,6,6,0.22) 62%, rgba(0,0,0,0.68) 100%); }}
      #flash {{ position: absolute; inset: 0; z-index: 25; background: #fff8e7; opacity: 0; pointer-events: none; }}
      #particles {{ position: absolute; inset: 0; z-index: 22; pointer-events: none; overflow: hidden; }}
      .particle {{ position: absolute; border-radius: 50%; filter: blur(1.5px); }}
      #quest-hud {{ position: absolute; top: 120px; left: 50%; transform: translateX(-50%); width: 840px; padding: 24px 34px; z-index: 35; border-radius: 18px; background: rgba(9,18,30,0.88); border: 3px solid #4be3ff; box-shadow: 0 0 36px rgba(75,227,255,0.35); opacity: 0; }}
      #quest-label {{ font-family: "Segoe UI", Arial, sans-serif; font-weight: 800; font-size: 28px; letter-spacing: 0.18em; color: #4be3ff; margin-bottom: 8px; }}
      #quest-title {{ font-size: 50px; color: #ffffff; margin-bottom: 16px; }}
      #quest-bar-bg {{ width: 100%; height: 18px; border-radius: 9px; background: rgba(255,255,255,0.16); overflow: hidden; }}
      #quest-bar-fill {{ width: 0%; height: 100%; border-radius: 9px; background: linear-gradient(90deg, #4be3ff, #ffd84d); }}
      #speaker-badge {{ position: absolute; top: 115px; left: 68px; z-index: 36; padding: 12px 30px; border-radius: 999px; font-size: 36px; letter-spacing: 0.08em; box-shadow: 0 8px 24px rgba(0,0,0,0.45); opacity: 0; }}
      #captions-layer {{ position: absolute; left: 0; right: 0; bottom: 365px; height: 220px; z-index: 40; display: flex; align-items: center; justify-content: center; pointer-events: none; }}
      .cap {{ position: absolute; width: 960px; text-align: center; font-size: 88px; line-height: 1.08; font-weight: 900; text-transform: uppercase; -webkit-text-stroke: 14px #000000; paint-order: stroke fill; filter: drop-shadow(0 10px 18px rgba(0,0,0,0.75)); }}
      #end-card {{ position: absolute; inset: 0; z-index: 50; background: rgba(7,11,20,0.92); display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; opacity: 0; }}
      #end-sub {{ font-family: "Segoe UI", Arial, sans-serif; font-weight: 800; font-size: 36px; letter-spacing: 0.24em; color: #4be3ff; margin-bottom: 20px; }}
      #end-title {{ font-size: 94px; color: #ffffff; letter-spacing: 0.04em; }}
      #end-line {{ width: 240px; height: 8px; background: #ffd84d; border-radius: 4px; margin-top: 28px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{timeline:.3f}" data-width="1080" data-height="1920">
      {"".join(shots_html)}
      <div id="vignette"></div>
      <div id="particles">{"".join(particles_html)}</div>
      <div id="flash"></div>
      <div id="quest-hud">
        <div id="quest-label">MAIN QUEST &bull; EPISODE 1</div>
        <div id="quest-title">GET INTO YALE</div>
        <div id="quest-bar-bg"><div id="quest-bar-fill"></div></div>
      </div>
      <div id="speaker-badge">MOM</div>
      <div id="captions-layer">{"".join(caps_html)}</div>
      <div id="end-card">
        <div id="end-sub">MAIN QUEST: YALE</div>
        <div id="end-title">EPISODE 1</div>
        <div id="end-line"></div>
      </div>
    </div>
    <script>
      const DATA = {data_json};
      const tl = gsap.timeline({{ paused: true }});

      tl.to("#vignette", {{ opacity: 0.85, duration: 1.8, yoyo: true, repeat: Math.ceil(DATA.totalDuration / 1.8), ease: "sine.inOut" }}, 0);

      for (let p = 0; p < 16; p++) {{
        const speed = 5.5 + (p % 4) * 2.0;
        const drift = (p % 2 === 0 ? 1 : -1) * (22 + (p % 3) * 16);
        tl.to(`#p-${{p}}`, {{ y: -920 - (p % 3) * 240, x: drift, opacity: 0.14, duration: speed, repeat: Math.ceil(DATA.totalDuration / speed), ease: "none" }}, (p * 0.25) % 2.0);
      }}

      DATA.shots.forEach((s, i) => {{
        const sSel = `#scene-${{i}}`;
        const iSel = `#img-${{i}}`;

        tl.set(sSel, {{ opacity: 1 }}, s.start);
        if (i > 0) {{
          tl.fromTo("#flash", {{ opacity: 0.42 }}, {{ opacity: 0, duration: 0.11, ease: "power2.out", immediateRender: false }}, s.start);
          tl.set(`#scene-${{i - 1}}`, {{ opacity: 0 }}, s.start + 0.02);
        }}

        tl.fromTo(iSel,
          {{ scale: s.from.scale, x: s.from.x, y: s.from.y }},
          {{ scale: s.to.scale, x: s.to.x, y: s.to.y, duration: s.duration, ease: "power1.inOut", immediateRender: false }},
          s.start
        );

        if (s.bob) {{
          const steps = Math.max(2, Math.floor(s.duration / 0.40));
          tl.to(sSel, {{ y: -15, duration: 0.20, yoyo: true, repeat: steps * 2 - 1, ease: "sine.inOut" }}, s.start);
        }}

        if (s.shake) {{
          tl.fromTo(sSel, {{ x: -12, y: 6 }}, {{ x: 0, y: 0, duration: 0.30, ease: "elastic.out(2.2, 0.25)", immediateRender: false }}, s.start + 0.02);
        }}
      }});

      DATA.beats.forEach((b) => {{
        if (b.hud) {{
          tl.fromTo("#quest-hud", {{ opacity: 0, y: -40, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }}, b.start + 0.5);
          tl.to("#quest-bar-fill", {{ width: "10%", duration: 1.2, ease: "power2.out" }}, b.start + 0.9);
          tl.to("#quest-hud", {{ opacity: 0, y: -20, duration: 0.3, ease: "power2.in" }}, b.end - 0.6);
        }}
        if (b.badge) {{
          tl.set("#speaker-badge", {{ textContent: b.badge.label, backgroundColor: b.badge.bg, color: b.badge.color }}, b.start);
          tl.fromTo("#speaker-badge", {{ opacity: 0, x: -36, scale: 0.85 }}, {{ opacity: 1, x: 0, scale: 1, duration: 0.22, ease: "back.out(1.8)", immediateRender: false }}, b.start + 0.04);
          tl.to("#speaker-badge", {{ opacity: 0, duration: 0.2 }}, b.end - 0.25);
        }}
      }});

      DATA.captions.forEach((c, idx) => {{
        const sel = `#cap-${{idx}}`;
        const dur = Math.max(0.08, c.end - c.start);
        tl.fromTo(sel, {{ opacity: 0, scale: 0.78, y: 18 }}, {{ opacity: 1, scale: 1.06, y: 0, duration: Math.min(0.08, dur * 0.4), ease: "power3.out", immediateRender: false }}, c.start);
        tl.to(sel, {{ scale: 1.0, duration: 0.06, ease: "power1.out" }}, c.start + 0.08);
        tl.set(sel, {{ opacity: 0 }}, c.end);
      }});

      const endStart = Math.max(0, DATA.totalDuration - 1.5);
      tl.fromTo("#end-card", {{ opacity: 0, scale: 1.08 }}, {{ opacity: 1, scale: 1.0, duration: 0.35, ease: "power3.out", immediateRender: false }}, endStart);

      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
    (PROJ / "index.html").write_text(html, encoding="utf-8")
    print(f"[3/4] Wrote {PROJ / 'index.html'}")


if __name__ == "__main__":
    main()
