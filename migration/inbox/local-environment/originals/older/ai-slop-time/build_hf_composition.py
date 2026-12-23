"""Generate a 100% original animated Episode 1 HyperFrames composition."""

import json
import shutil
from pathlib import Path

WORK = Path("export/_work/orig_ep1")
PROJ = Path("ep1_hf_scaffold")
ASSETS = PROJ / "assets"

SHOT_MOTION = {
    "shot1_dawn": {
        "from": {"scale": 1.04, "x": 0, "y": 15},
        "to": {"scale": 1.15, "x": -18, "y": -20},
        "shake": False,
        "badge": None,
        "hud": True,
    },
    "shot2_wok": {
        "from": {"scale": 1.14, "x": 15, "y": 10},
        "to": {"scale": 1.05, "x": -10, "y": -10},
        "shake": True,
        "badge": {"label": "MOM", "bg": "#00D4FF", "color": "#06151C"},
        "hud": False,
    },
    "shot3_register": {
        "from": {"scale": 1.05, "x": -15, "y": 0},
        "to": {"scale": 1.17, "x": 18, "y": -18},
        "shake": False,
        "badge": None,
        "hud": False,
    },
    "shot4_dad": {
        "from": {"scale": 1.03, "x": 0, "y": -12},
        "to": {"scale": 1.16, "x": 0, "y": 14},
        "shake": True,
        "badge": {"label": "DAD", "bg": "#FFD84D", "color": "#1E1400"},
        "hud": False,
    },
    "shot5_buns": {
        "from": {"scale": 1.12, "x": 14, "y": 10},
        "to": {"scale": 1.03, "x": -10, "y": -8},
        "shake": False,
        "badge": None,
        "hud": False,
    },
}


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    # Copy the 5 original generated images
    src_assets = Path("ep1_original_hf/assets")
    for name in SHOT_MOTION:
        shutil.copy2(src_assets / f"{name}.jpg", ASSETS / f"{name}.jpg")

    manifest = json.loads((WORK / "manifest.json").read_text(encoding="utf-8"))
    total_dur = manifest["totalDuration"]
    beats = manifest["beats"]
    captions = manifest["captions"]

    # Build HTML for scenes
    scenes_html = []
    for i, b in enumerate(beats):
        img = f"assets/{b['id']}.jpg"
        scenes_html.append(
            f'<div class="scene" id="scene-{i}" style="opacity:0; z-index:{i+1};">'
            f'  <img class="scene-img" id="img-{i}" src="{img}" alt="{b["id"]}" />'
            f'</div>'
        )

    # Build floating particles HTML
    particles_html = []
    for p in range(18):
        left = (p * 57) % 100
        size = 6 + (p % 5) * 4
        bottom = -10 + (p * 19) % 110
        color = "rgba(255,214,130,0.45)" if p % 2 == 0 else "rgba(255,140,80,0.32)"
        particles_html.append(
            f'<div class="particle" id="p-{p}" style="left:{left}%; bottom:{bottom}%; '
            f'width:{size}px; height:{size}px; background:{color};"></div>'
        )

    # Build caption DOM elements
    caps_html = []
    for idx, c in enumerate(captions):
        spans = []
        for t in c["tokens"]:
            col = "#FFD84D" if t["highlight"] else c["color"]
            spans.append(f'<span style="color:{col};">{t["text"]}</span>')
        caps_html.append(
            f'<div class="cap" id="cap-{idx}" style="opacity:0;">{" ".join(spans)}</div>'
        )

    # Serialize timeline data for JS
    data_json = json.dumps(
        {
            "totalDuration": total_dur,
            "beats": beats,
            "captions": captions,
            "motion": SHOT_MOTION,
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
      html, body {{
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #0a0808;
        font-family: "Arial Black", "Impact", sans-serif;
      }}
      #root {{
        position: relative;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #0a0808;
      }}
      .scene {{
        position: absolute;
        inset: 0;
        width: 1080px;
        height: 1920px;
        overflow: hidden;
        background: #0a0808;
      }}
      .scene-img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        transform-origin: center center;
        will-change: transform;
      }}
      /* Warm cinematic lantern glow & vignette */
      #vignette {{
        position: absolute;
        inset: 0;
        z-index: 20;
        pointer-events: none;
        background: radial-gradient(circle at 50% 42%, rgba(255,150,70,0.06) 0%, rgba(10,6,6,0.22) 60%, rgba(0,0,0,0.68) 100%);
      }}
      #flash {{
        position: absolute;
        inset: 0;
        z-index: 25;
        background: #fff8e7;
        opacity: 0;
        pointer-events: none;
      }}
      /* Floating dust / steam particles */
      #particles {{
        position: absolute;
        inset: 0;
        z-index: 22;
        pointer-events: none;
        overflow: hidden;
      }}
      .particle {{
        position: absolute;
        border-radius: 50%;
        filter: blur(1.5px);
      }}
      /* RPG Main Quest HUD card */
      #quest-hud {{
        position: absolute;
        top: 130px;
        left: 50%;
        transform: translateX(-50%);
        width: 840px;
        padding: 26px 34px;
        z-index: 35;
        border-radius: 18px;
        background: rgba(9, 18, 30, 0.86);
        border: 3px solid #4be3ff;
        box-shadow: 0 0 38px rgba(75, 227, 255, 0.35), inset 0 0 22px rgba(75, 227, 255, 0.14);
        opacity: 0;
      }}
      #quest-label {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-weight: 800;
        font-size: 28px;
        letter-spacing: 0.18em;
        color: #4be3ff;
        margin-bottom: 8px;
      }}
      #quest-title {{
        font-size: 50px;
        color: #ffffff;
        letter-spacing: 0.02em;
        margin-bottom: 18px;
      }}
      #quest-bar-bg {{
        width: 100%;
        height: 18px;
        border-radius: 9px;
        background: rgba(255,255,255,0.16);
        overflow: hidden;
      }}
      #quest-bar-fill {{
        width: 0%;
        height: 100%;
        border-radius: 9px;
        background: linear-gradient(90deg, #4be3ff, #ffd84d);
      }}
      /* Speaker Badge */
      #speaker-badge {{
        position: absolute;
        top: 120px;
        left: 70px;
        z-index: 36;
        padding: 12px 30px;
        border-radius: 999px;
        font-size: 36px;
        letter-spacing: 0.08em;
        box-shadow: 0 8px 24px rgba(0,0,0,0.45);
        opacity: 0;
      }}
      /* Viral bold centered pop-in captions */
      #captions-layer {{
        position: absolute;
        left: 0;
        right: 0;
        bottom: 370px;
        height: 220px;
        z-index: 40;
        display: flex;
        align-items: center;
        justify-content: center;
        pointer-events: none;
      }}
      .cap {{
        position: absolute;
        width: 960px;
        text-align: center;
        font-size: 90px;
        line-height: 1.08;
        font-weight: 900;
        text-transform: uppercase;
        -webkit-text-stroke: 14px #000000;
        paint-order: stroke fill;
        filter: drop-shadow(0 10px 18px rgba(0,0,0,0.75));
      }}
      /* Final Episode Title Card */
      #end-card {{
        position: absolute;
        inset: 0;
        z-index: 50;
        background: rgba(7, 11, 20, 0.92);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        opacity: 0;
      }}
      #end-sub {{
        font-family: "Segoe UI", Arial, sans-serif;
        font-weight: 800;
        font-size: 36px;
        letter-spacing: 0.24em;
        color: #4be3ff;
        margin-bottom: 20px;
      }}
      #end-title {{
        font-size: 94px;
        color: #ffffff;
        letter-spacing: 0.04em;
      }}
      #end-line {{
        width: 240px;
        height: 8px;
        background: #ffd84d;
        border-radius: 4px;
        margin-top: 28px;
      }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{total_dur:.3f}"
      data-width="1080"
      data-height="1920"
    >
      {"".join(scenes_html)}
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

      // Ambient lantern glow pulse
      tl.to("#vignette", {{
        opacity: 0.85,
        duration: 1.8,
        yoyo: true,
        repeat: Math.ceil(DATA.totalDuration / 1.8),
        ease: "sine.inOut"
      }}, 0);

      // Animate floating dust/steam particles upward
      for (let p = 0; p < 18; p++) {{
        const speed = 6 + (p % 5) * 2.2;
        const drift = (p % 2 === 0 ? 1 : -1) * (25 + (p % 4) * 15);
        tl.to(`#p-${{p}}`, {{
          y: -900 - (p % 3) * 250,
          x: drift,
          opacity: 0.15,
          duration: speed,
          repeat: Math.ceil(DATA.totalDuration / speed),
          ease: "none"
        }}, (p * 0.23) % 2.0);
      }}

      // Animate each scene with cinematic camera push, whip-cut flash, and talking shake
      DATA.beats.forEach((b, i) => {{
        const m = DATA.motion[b.id];
        const sSel = `#scene-${{i}}`;
        const iSel = `#img-${{i}}`;

        // Cut in sharply
        tl.set(sSel, {{ opacity: 1 }}, b.start);
        if (i > 0) {{
          tl.fromTo("#flash", {{ opacity: 0.55 }}, {{ opacity: 0, duration: 0.16, ease: "power2.out", immediateRender: false }}, b.start);
          tl.set(`#scene-${{i - 1}}`, {{ opacity: 0 }}, b.start + 0.02);
        }}

        // Smooth camera push/pan across the full beat
        tl.fromTo(
          iSel,
          {{ scale: m.from.scale, x: m.from.x, y: m.from.y }},
          {{ scale: m.to.scale, x: m.to.x, y: m.to.y, duration: b.duration, ease: "power1.inOut" }},
          b.start
        );

        // Energy micro-shake for shouted/intense lines (Mom & Dad)
        if (m.shake) {{
          tl.fromTo(
            sSel,
            {{ x: -12, y: 6 }},
            {{ x: 0, y: 0, duration: 0.35, ease: "elastic.out(2.2, 0.25)" }},
            b.start + 0.04
          );
        }}

        // RPG Main Quest HUD on Shot 1
        if (m.hud) {{
          tl.fromTo(
            "#quest-hud",
            {{ opacity: 0, y: -45, scale: 0.92 }},
            {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.6)" }},
            b.start + 0.6
          );
          tl.to("#quest-bar-fill", {{ width: "8%", duration: 1.2, ease: "power2.out" }}, b.start + 1.0);
          tl.to("#quest-hud", {{ opacity: 0, y: -25, duration: 0.35, ease: "power2.in" }}, b.end - 0.5);
        }}

        // Speaker badge pill when Mom or Dad speaks
        if (m.badge) {{
          tl.set("#speaker-badge", {{
            textContent: m.badge.label,
            backgroundColor: m.badge.bg,
            color: m.badge.color
          }}, b.start);
          tl.fromTo(
            "#speaker-badge",
            {{ opacity: 0, x: -40, scale: 0.85 }},
            {{ opacity: 1, x: 0, scale: 1, duration: 0.22, ease: "back.out(1.8)" }},
            b.start + 0.05
          );
          tl.to("#speaker-badge", {{ opacity: 0, duration: 0.2 }}, b.end - 0.25);
        }}
      }});

      // Kinetic pop-in captions synced to Whisper word timestamps
      DATA.captions.forEach((c, idx) => {{
        const sel = `#cap-${{idx}}`;
        const dur = Math.max(0.08, c.end - c.start);
        tl.fromTo(
          sel,
          {{ opacity: 0, scale: 0.78, y: 18 }},
          {{ opacity: 1, scale: 1.06, y: 0, duration: Math.min(0.08, dur * 0.4), ease: "power3.out" }},
          c.start
        );
        tl.to(sel, {{ scale: 1.0, duration: 0.06, ease: "power1.out" }}, c.start + 0.08);
        tl.set(sel, {{ opacity: 0 }}, c.end);
      }});

      // Final Episode 1 end-card punch in during last 1.6s
      const endStart = Math.max(0, DATA.totalDuration - 1.55);
      tl.fromTo(
        "#end-card",
        {{ opacity: 0, scale: 1.08 }},
        {{ opacity: 1, scale: 1.0, duration: 0.35, ease: "power3.out" }},
        endStart
      );

      window.__timelines["main"] = tl;
      tl.seek(0);
    </script>
  </body>
</html>
"""
    (PROJ / "index.html").write_text(html, encoding="utf-8")
    print(f"Wrote {PROJ / 'index.html'} ({total_dur:.2f}s, {len(captions)} captions)")


if __name__ == "__main__":
    main()
