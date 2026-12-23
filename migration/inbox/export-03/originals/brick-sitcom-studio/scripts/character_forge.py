#!/usr/bin/env python3
"""character_forge.py: Higgsfield-style character creation, one approved stage at a time.

Every character starts as a Character DNA file (characters/<ID>.json) and is locked in with a set of
approved reference images. Each stage's prompt pack uses the images approved in the stages before it,
so the design is fixed first and everything after it copies it:

  01 hero         full-body front view on the beige cyclorama          (the master design)
  02 turnaround   front / 3/4 / side / back / 3/4-back on one sheet     (identity from every angle)
  03 expressions  3x3 grid of the character's expression range          (face print stays on-model)
  04 actions      2x3 grid of signature poses and props                 (body + hands in motion)
  05 details      2x2 macro close-ups: hair, face print, outfit, hands   (materials and small parts)
  06 lineup       next to the rest of the cast                          (height and style check)
  07 test_clip    8 s Seedance clip: turn around, then say a line       (does it hold up in video?)
  08 voice        a clean 5-10 s voice clip for Seedance audio references

Usage (run from anywhere; paths are relative to the skill):
  character_forge.py status                     table of every character x stage (what is approved)
  character_forge.py new ID "NAME" "brief"      start a new character DNA file from a one-line brief
  character_forge.py pack ID|all [--stage S]    write the prompt pack(s) to characters/ID/forge/
  character_forge.py add ID STAGE FILE          approve an image/clip for a stage (copies it into refs/)
  character_forge.py lock ID                    print the identity lock + drift guards
  character_forge.py board                      build characters/board.html (every character, every ref)
"""
import json, shutil, sys, textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dna  # noqa: E402

STYLE_SHEET = (
    "High-end product photograph of a collectible brick-built toy minifigure, Roblox/brick-toy proportions: "
    "rounded-cube head with a PRINTED face (simple dot eyes with a white glint, thin printed brows, printed mouth), "
    "square block torso, flush square block arms, straight block legs, C-shaped claw hands with no fingers. "
    "Glossy molded ABS plastic with subtle mold seams, sculpted molded hair with real grooves and volume, fabric "
    "clothing rendered as painted and molded plastic with soft fold creases and fine texture (denim weave, knit ribs, "
    "tweed herringbone). Seamless warm beige studio cyclorama (#D9C7AE), soft key light from the upper left, warm fill, "
    "gentle rim light, soft contact shadow, 85mm lens, everything in sharp focus, saturated toy colours. "
    "Match the art style of the attached lineup sheet exactly.")
NEGATIVE = ("No text, no labels, no captions, no watermark, no logos. No real human skin, no realistic fingers, "
            "no extra characters, no props unless asked. Do not change any colour, garment, hairstyle or accessory.")

EXPR = {
    "smile": "gentle closed smile", "grin": "big open grin showing teeth, eyes happy", "open": "mid-sentence talking, mouth open",
    "frown": "small sad frown", "sad": "sad, mouth turned down, brows tilted up", "flat": "deadpan flat line mouth",
    "smirk": "one-sided smug smirk", "worried": "worried wavy mouth, brows tilted up", "shock": "shocked, round open mouth, brows raised high",
    "angry": "angry, brows furrowed down, mouth tight",
}
STAGES = ["hero", "turnaround", "expressions", "actions", "details", "lineup", "test_clip", "voice"]
NUM = {s: f"{i:02d}" for i, s in enumerate(STAGES, 1)}


def die(msg):
    print(msg, file=sys.stderr); sys.exit(1)


def expr_list(d):
    out = []
    for e in d.get("expressions", {}).get("range", []):
        key = e.split(" ")[0]
        out.append(e if d.get("id") == "ROBOT" else f"{e}: {EXPR.get(key, key)}")
    while len(out) < 9:   # fill the 3x3 grid with useful extras
        for extra in ("eyes closed laughing", "sleepy, half-closed eyes", "looking sideways, suspicious", "surprised, eyebrows up"):
            if len(out) < 9 and extra not in out:
                out.append(extra)
    return out[:9]


def actions_list(d):
    acts = list(d.get("signature_poses", []))
    props = d.get("signature_props", [])
    for a in ("walking mid-stride with a stiff toy walk", "sitting upright at a small restaurant table, seen from the front",
              f"holding {props[0]}" if props else "waving with one hand", "pointing to the side, three-quarter view"):
        if len(acts) < 6:
            acts.append(a)
    return acts[:6]


def detail_list(d):
    out = []
    hair = d.get("hair", {})
    if hair.get("style") and hair["style"] != "none":
        out.append(f"the sculpted hair piece from above and the side: {hair['style']}")
    else:
        out.append("the head from a high three-quarter angle, showing its shape and every seam")
    out.append(f"the printed face, straight on: {d['head'].get('eyes', '')}; {d['head'].get('brows', '')}; {d['head'].get('mouth', '')}")
    main = d.get("outfit", [{}])[0]
    out.append(f"the {main.get('item', 'outfit')} close up: {main.get('detail', '')}, {main.get('material', '')} texture")
    out.append(f"hands and shoes: {d.get('hands', 'C-shaped claw hands')}; " + "; ".join(
        f"{o['color']} {o['item']}" for o in d.get("outfit", []) if any(w in o["item"] for w in ("shoe", "sneaker", "clog", "flat", "tray"))))
    return out


def refs_before(cid, stage, d):
    """Reference images to attach for a stage: approved earlier stages first, then the lineup sheet."""
    want = {"hero": [], "turnaround": ["hero"], "expressions": ["hero", "turnaround"], "actions": ["hero", "turnaround"],
            "details": ["hero", "turnaround"], "lineup": ["hero", "turnaround"],
            "test_clip": ["turnaround", "expressions", "hero", "details"], "voice": []}[stage]
    out = [p for p in (dna.ref_file(cid, s) for s in want) if p]
    sheet = dna.lineup_sheet(d)
    if stage in ("hero", "turnaround", "lineup") or not out:
        if sheet:
            out.append(sheet)
        elif stage in ("hero", "lineup"):   # a new character: borrow the series sheets for the art style
            out += [p for p in (dna.ASSETS / "sheet_A.png", dna.ASSETS / "sheet_B.png") if p.exists()]
    if stage == "lineup":
        out += [p for p in (dna.ASSETS / "sheet_A.png", dna.ASSETS / "sheet_B.png") if p.exists() and p not in out]
    return out


def stage_prompt(cid, stage, d):
    L = dna.lock(d)
    never = "; ".join(dna.guards(d))
    sheet = d.get("sheet") or {}
    who = (f" This is the character shown {sheet['position']} on the attached lineup sheet; copy that design exactly."
           if sheet.get("position") else "")
    if stage == "hero":
        body = (f"Full-body FRONT view of ONE figure, standing straight in a neutral relaxed pose, arms down at the sides, "
                f"feet together, centred, filling 80% of the frame height.{who}\nCharacter: {L}")
        return STYLE_SHEET + "\n\n" + body + f"\nNever: {never}.\n{NEGATIVE}", {"model": "nano_banana_pro", "aspect_ratio": "3:4", "resolution": "2k"}
    if stage == "turnaround":
        body = ("Character TURNAROUND model sheet of the SAME figure from the attached hero image, shown 5 times in one row, "
                "evenly spaced, same scale, same height, feet on one ground line, neutral pose, arms down: "
                "(1) front, (2) three-quarter left, (3) full side profile facing left, (4) back, (5) three-quarter back right. "
                "Show the back of the hair, the back of the clothing and how the face print wraps on the head. "
                f"Identical design in every view.{who}\nCharacter: {L}")
        return STYLE_SHEET + "\n\n" + body + f"\nNever: {never}.\n{NEGATIVE}", {"model": "nano_banana_pro", "aspect_ratio": "21:9", "resolution": "4k"}
    if stage == "expressions":
        grid = "\n".join(f"  {i + 1}. {e}" for i, e in enumerate(expr_list(d)))
        body = ("EXPRESSION SHEET: a 3x3 grid of head-and-shoulders close-ups of the SAME figure from the attached references, "
                "front view, same lighting and scale in every cell, thin beige gutters between cells. Only the printed face "
                "changes (eyes, brows, mouth); hair, head shape and clothing stay identical.\n"
                f"{grid}\nCharacter: {L}")
        return STYLE_SHEET + "\n\n" + body + f"\nNever: {never}.\n{NEGATIVE}", {"model": "nano_banana_pro", "aspect_ratio": "1:1", "resolution": "4k"}
    if stage == "actions":
        grid = "\n".join(f"  {i + 1}. {a}" for i, a in enumerate(actions_list(d)))
        body = ("ACTION SHEET: a 2x3 grid of full-body shots of the SAME figure from the attached references in different poses. "
                "Toy-like rigid limbs that rotate at the shoulder and hip only, C-shaped claw hands gripping props. "
                f"Same design in every cell.\n{grid}\nCharacter: {L}")
        return STYLE_SHEET + "\n\n" + body + f"\nNever: {never}.\n{NEGATIVE.replace('no props unless asked', 'only the props named')}", \
            {"model": "nano_banana_pro", "aspect_ratio": "16:9", "resolution": "4k"}
    if stage == "details":
        grid = "\n".join(f"  {i + 1}. {a}" for i, a in enumerate(detail_list(d)))
        body = ("DETAIL SHEET: a 2x2 grid of macro close-ups of the SAME figure from the attached references, showing materials and "
                f"small parts sharply: molded plastic sheen, seams, printed lines, fabric texture.\n{grid}\nCharacter: {L}")
        return STYLE_SHEET + "\n\n" + body + f"\nNever: {never}.\n{NEGATIVE}", {"model": "nano_banana_pro", "aspect_ratio": "1:1", "resolution": "4k"}
    if stage == "lineup":
        others = [x for x in dna.ids() if x != cid]
        body = (f"CAST LINEUP: {d['display']} from the first attached image standing in a row with the existing cast from the attached "
                f"lineup sheets ({', '.join(dna.load(o)['display'] for o in others)}), all front view, same scale, same ground line, "
                f"so relative heights are clear. {d['display']} stands in the middle. Everyone keeps their exact design.\n"
                f"{d['display']}: {L}")
        return STYLE_SHEET + "\n\n" + body + f"\n{NEGATIVE}", {"model": "nano_banana_pro", "aspect_ratio": "21:9", "resolution": "4k"}
    if stage == "test_clip":
        line = d.get("test_line") or {"TEEN": "Okay. Table four, then the essay. I've got this.", "MOM": "LEO! Table four! Now!",
                                      "GRANDMA": "More dumplings? You look thin.", "GRANDPA": "In my day, we wrote essays by candlelight.",
                                      "CHEF": "Who touched my steamer?!", "ROBOT": "Beep. Your tea is ready.",
                                      "GIRL": "Pop quiz, Tenacious!", "MR_WU": "Just one dumpling. Thank you."}.get(cid, "Hi. Nice to meet you.")
        voice = d.get("voice", {}).get("higgsfield", "a voice that fits the character")
        body = (f"Stylized 3D stop-motion toy animation. {d['display']}, the brick-built toy minifigure from the reference images, "
                "stands on a seamless warm beige studio cyclorama. 0-3 s: the figure slowly turns a full 360 degrees on the spot "
                "(camera static, medium-full shot) so front, side and back are all seen. 3-8 s: slow push-in to a medium close-up; "
                f"the figure faces camera, does one signature gesture and says, in {voice}:\n  \"{line}\"\n"
                f"The printed mouth changes shape while talking. Character: {L}\nNever: {never}. "
                "Identical design to the references in every frame. No subtitles, no music.")
        return body, {"model": "seedance_2_5", "mode": "omni_reference", "duration": 8, "aspect_ratio": "16:9",
                      "resolution": "480p (draft; finalize only if it passes)", "generate_audio": True}
    if stage == "voice":
        v = d.get("voice", {})
        body = (f"Voice reference for {d['display']}: {v.get('higgsfield', '')}.\n"
                f"Make a clean 5-10 s clip of the character speaking with no music or background noise. Two easy sources:\n"
                f"  a) Lane A's local Kokoro voice ({v.get('kokoro')}, speed {v.get('speed')}, pitch {v.get('cents')} cents): run "
                f"scripts/voices.py on any episode and take one of {cid}'s line files from OUT/voice/.\n"
                f"  b) The approved test clip: ffmpeg -i characters/{cid}/refs/test_clip.mp4 -ss 3 -t 5 -vn -ac 1 -ar 44100 voice.wav\n"
                f"Then: character_forge.py add {cid} voice voice.wav. Episode packs attach it to Seedance as an audio reference.")
        return body, {"model": "none (local file)"}
    die(f"unknown stage {stage}")


QA = {
    "hero": ["Matches the lineup sheet design (hair shape, every colour, every garment)", "C-claw hands, printed face, no nose unless the DNA says so",
             "Clean beige background, whole body in frame, nothing cropped"],
    "turnaround": ["All 5 views are the same figure (count the buttons, stripes, hair locks)", "Back of the hair and clothing look intentional",
                   "Same height in every view; feet on one line"],
    "expressions": ["Only the face print changes between cells", "Every expression reads at thumbnail size", "Glasses/moustache/blush stay where the DNA says"],
    "actions": ["Limbs move like a toy (shoulder/hip only)", "Props held in the C-claw, not with fingers", "Outfit identical in all 6 cells"],
    "details": ["Materials read correctly (denim / knit / tweed / glossy plastic)", "Small parts match: buttons, stripes, ties, buttons count"],
    "lineup": ["Height matches the DNA build.height", "Style matches the existing cast (no one looks like a different toy line)"],
    "test_clip": ["Back view during the turn still matches the turnaround", "Face print stays printed (no realistic mouth)", "Voice fits; mouth moves with speech",
                  "No drift into anything in the Never list"],
    "voice": ["5-10 s, one speaker, no music, no room noise"],
}


def skydive(cid, stage, d, settings, refs):
    if stage in ("voice",):
        return None
    gen = "Seedance 2.5 video generator (omni reference mode)" if settings["model"] == "seedance_2_5" else "Nano Banana Pro image generator"
    up = "\n".join(f"   {{HERE}}/refs_in/{p.name}" for p in refs) or "   (no reference images for this stage)"
    return textwrap.dedent(f"""\
        Make the {stage.replace('_', ' ')} for my cartoon character {d['display']} on Higgsfield.
        1. In the web browser, go to higgsfield.ai (I am already signed in) and open the {gen}.
        2. Upload these reference images:
        {up}
        3. Settings: {', '.join(f'{k} {v}' for k, v in settings.items() if k != 'model')}.
        4. Open the text file {{HERE}}/{NUM[stage]}_{stage}.txt, copy all of its text, and paste it into the prompt box.
        5. STOP and ask me before pressing Generate, because it spends credits.
        6. After I say yes, press Generate, wait for it to finish, then download the result.
        """)


def pack(cid, only=None):
    d = dna.load(cid)
    out = dna.CHARS / cid / "forge"; out.mkdir(parents=True, exist_ok=True)
    rin = out / "refs_in"; rin.mkdir(exist_ok=True)
    lines = [f"# {d['display']} ({cid}): character forge pack", "",
             "Do the stages in order. Approve each one before the next, because each stage uses the images approved before it:",
             f"`python scripts/character_forge.py add {cid} <stage> <downloaded file>`", "",
             "The images to attach are copied into `refs_in/` each time this pack is written. If `refs_in/` is missing "
             f"(e.g. after unzipping), run `python scripts/character_forge.py pack {cid}` again.", ""]
    for stage in STAGES:
        if only and stage != only:
            continue
        refs = refs_before(cid, stage, d)
        for p in refs:
            shutil.copy2(p, rin / p.name)
        text, settings = stage_prompt(cid, stage, d)
        settings = dict(settings, image_references=[p.name for p in refs])
        if stage == "test_clip" and dna.voice_ref(cid):
            settings["audio_references"] = [dna.voice_ref(cid).name]
            shutil.copy2(dna.voice_ref(cid), rin / dna.voice_ref(cid).name)
        n = NUM[stage]
        (out / f"{n}_{stage}.txt").write_text(text, encoding="utf-8")
        (out / f"{n}_{stage}.json").write_text(json.dumps(settings, indent=2), encoding="utf-8")
        task = skydive(cid, stage, d, settings, refs)
        if task:
            (out / f"{n}_{stage}_skydive_task.txt").write_text(task, encoding="utf-8")
        done = dna.ref_file(cid, stage) or (dna.CHARS / cid / "refs" / "test_clip.mp4" if stage == "test_clip" and (dna.CHARS / cid / "refs" / "test_clip.mp4").exists() else None) \
            or (dna.voice_ref(cid) if stage == "voice" else None)
        lines += [f"## {n} {stage} {'(approved)' if done else ''}".rstrip(),
                  f"- Model: {settings['model']}  " + " ".join(f"{k}={v}" for k, v in settings.items() if k not in ('model', 'image_references', 'audio_references')),
                  f"- Attach: {', '.join(settings['image_references']) or 'nothing'}" + (f" + audio {settings['audio_references'][0]}" if settings.get("audio_references") else ""),
                  f"- Prompt: `{n}_{stage}.txt`", "- Check before approving:"] + [f"  - [ ] {q}" for q in QA[stage]] + [""]
    if not only:
        (out / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{cid}: pack -> {out}")


def status():
    cols = STAGES
    print(f"{'character':10} " + " ".join(f"{s[:11]:11}" for s in cols))
    for cid in dna.ids():
        row = []
        for s in cols:
            if s == "voice":
                ok = dna.voice_ref(cid)
            elif s == "test_clip":
                ok = (dna.ref_dir(cid) / "test_clip.mp4").exists()
            else:
                ok = dna.ref_file(cid, s)
            row.append(f"{'yes' if ok else '-':11}")
        print(f"{cid:10} " + " ".join(row))


def add(cid, stage, src):
    dna.load(cid)
    if stage not in STAGES:
        die(f"stage must be one of {', '.join(STAGES)}")
    src = Path(src).expanduser()
    if not src.exists():
        die(f"missing {src}")
    dst_dir = dna.ref_dir(cid); dst_dir.mkdir(parents=True, exist_ok=True)
    ext = src.suffix.lower()
    if stage == "test_clip" and ext != ".mp4":
        die("test_clip must be an .mp4")
    if stage == "voice" and ext not in (".wav", ".mp3", ".m4a"):
        die("voice must be .wav, .mp3 or .m4a")
    if stage not in ("test_clip", "voice") and ext not in dna.REF_EXT:
        die(f"{stage} must be an image ({', '.join(dna.REF_EXT)})")
    for old in dst_dir.glob(f"{stage}.*"):
        old.unlink()
    dst = dst_dir / f"{stage}{ext}"
    shutil.copy2(src, dst)
    print(f"{cid}: {stage} approved -> {dst}")
    nxt = STAGES[STAGES.index(stage) + 1] if stage != STAGES[-1] else None
    if nxt:
        pack(cid)
        print(f"next: characters/{cid}/forge/{NUM[nxt]}_{nxt}.txt")


def new(cid, display, brief):
    cid = cid.upper()
    f = dna.CHARS / f"{cid}.json"
    if f.exists():
        die(f"{f} already exists")
    tmpl = {
        "id": cid, "display": display.upper(), "brief": brief,
        "role": "TODO", "age": "TODO", "personality": "TODO",
        "silhouette": "TODO: one line that makes the character recognisable at thumbnail size",
        "build": {"height": "TODO (1.00 = Leo)", "body": "TODO", "head": "Rounded-cube head about 0.85x torso width including hair"},
        "head": {"skin": "TODO", "skin_hex": "#F2C29B", "eyes": "black oval printed dot eyes with a white glint", "brows": "TODO",
                 "mouth": "TODO", "nose": "none", "extras": "TODO or none"},
        "hair": {"style": "TODO", "color": "TODO", "hex": "#000000", "detail": "one fused sculpted piece"},
        "outfit": [{"item": "TODO", "color": "TODO", "hex": "#000000", "material": "TODO", "detail": "TODO"}],
        "hands": "peach C-shaped claw hands", "accessories": [], "signature_props": [],
        "expressions": {"default": "smile", "range": ["smile", "grin", "open", "worried", "shock", "angry"]},
        "signature_poses": ["TODO", "TODO", "TODO"],
        "never": ["TODO: what must never change"],
        "voice": {"kokoro": "am_michael", "speed": 1.0, "cents": 0, "higgsfield": "TODO: voice description"},
        "sheet": {},
        "blender": {"skin": "#F2C29B", "hair": "short", "hair_color": "#1A1A1A", "shirt": "#FFFFFF", "pants": "#2B3F6B", "shoes": "#1C1C1C"},
    }
    f.write_text(json.dumps(tmpl, indent=2), encoding="utf-8")
    order_f = dna.CHARS / "_order.json"
    order = json.loads(order_f.read_text()) if order_f.exists() else []
    if cid not in order:
        order_f.write_text(json.dumps(order + [cid]) + "\n")
    print(f"{cid}: DNA template -> {f}\nFill in every TODO (Claude can do it from the brief), then: character_forge.py pack {cid}")


def board():
    cards = []
    for cid in dna.ids():
        d = dna.load(cid)
        sw = [(d["head"].get("skin", "skin"), d["head"].get("skin_hex"))] + [(d["hair"].get("color", ""), d["hair"].get("hex"))] + \
             [(f"{o['color']} {o['item']}", o.get("hex")) for o in d.get("outfit", [])]
        swatches = "".join(f'<span class="sw" title="{t}"><i style="background:{h}"></i>{t}</span>' for t, h in sw if h)
        imgs = []
        sheet = dna.lineup_sheet(d)
        if sheet:
            imgs.append(f'<figure><img src="../assets/{sheet.name}" loading="lazy"><figcaption>lineup ({d["sheet"].get("position", "")})</figcaption></figure>')
        for s in ("hero", "turnaround", "expressions", "actions", "details", "lineup"):
            p = dna.ref_file(cid, s)
            imgs.append(f'<figure><img src="{cid}/refs/{p.name}" loading="lazy"><figcaption>{s}</figcaption></figure>' if p else
                        f'<figure class="todo"><div>not made yet<br><code>{NUM[s]}_{s}.txt</code></div><figcaption>{s}</figcaption></figure>')
        clip = dna.ref_dir(cid) / "test_clip.mp4"
        imgs.append(f'<figure><video controls preload="metadata" src="{cid}/refs/test_clip.mp4"></video><figcaption>test clip</figcaption></figure>' if clip.exists()
                    else '<figure class="todo"><div>not made yet<br><code>07_test_clip.txt</code></div><figcaption>test clip</figcaption></figure>')
        never = "".join(f"<li>{x}</li>" for x in dna.guards(d))
        cards.append(f"""
<section class="card" id="{cid}">
  <header><h2>{d['display']} <small>{cid}</small></h2><p>{d.get('role', '')}</p></header>
  <p class="sil">{d.get('silhouette', '')}</p>
  <div class="sws">{swatches}</div>
  <div class="refs">{''.join(imgs)}</div>
  <details><summary>Identity lock (pasted into every prompt)</summary><p class="lock">{dna.lock(d)}</p><ul>{never}</ul></details>
</section>""")
    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Cast board</title><style>
:root{{--bg:#16120f;--card:#221b16;--ink:#f3ebe2;--dim:#b7a899;--line:#3a2f27}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}}
main{{max-width:1240px;margin:0 auto;padding:28px 16px 60px}} h1{{margin:0 0 4px;font-size:26px}} .lede{{color:var(--dim);margin:0 0 22px}}
.card{{background:var(--card);border-radius:14px;padding:18px;margin:0 0 18px}}
h2{{margin:0;font-size:20px}} h2 small{{color:var(--dim);font-weight:400;font-size:13px}} header p{{margin:2px 0 0;color:var(--dim)}}
.sil{{margin:10px 0}} .sws{{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:12.5px;color:var(--dim)}}
.sw i{{display:inline-block;width:14px;height:14px;border-radius:4px;vertical-align:-2px;margin-right:5px;border:1px solid #0004}}
.refs{{display:grid;grid-template-columns:repeat(auto-fill,minmax(170px,1fr));gap:10px;margin-top:14px}}
figure{{margin:0}} img,video{{width:100%;aspect-ratio:4/3;object-fit:contain;background:#d9c7ae;border-radius:8px;display:block}}
figcaption{{font-size:12px;color:var(--dim);margin-top:4px}}
.todo div{{aspect-ratio:4/3;border:1px dashed #5a4a3e;border-radius:8px;display:flex;align-items:center;justify-content:center;text-align:center;color:var(--dim);font-size:12.5px}}
code{{background:#120e0b;padding:1px 5px;border-radius:4px;font-size:12px}}
details{{margin-top:12px}} summary{{cursor:pointer;color:var(--dim)}} .lock{{font-size:13.5px}} ul{{font-size:13px;color:var(--dim)}}
</style></head><body><main><h1>Cast board</h1>
<p class="lede">Every character's DNA and approved reference images. Make missing ones with <code>character_forge.py pack ID</code>.</p>
{''.join(cards)}</main></body></html>"""
    (dna.CHARS / "board.html").write_text(html, encoding="utf-8")
    print(f"board -> {dna.CHARS / 'board.html'}")


def main(argv):
    if len(argv) < 2 or argv[1] in ("-h", "--help"):
        print(__doc__); return
    cmd, rest = argv[1], argv[2:]
    if cmd == "status":
        status()
    elif cmd == "new" and len(rest) >= 3:
        new(rest[0], rest[1], rest[2])
    elif cmd == "pack" and rest:
        only = rest[rest.index("--stage") + 1] if "--stage" in rest else None
        targets = dna.ids() if rest[0] == "all" else [rest[0].upper()]
        for cid in targets:
            pack(cid, only)
    elif cmd == "add" and len(rest) == 3:
        add(rest[0].upper(), rest[1], rest[2])
    elif cmd == "lock" and rest:
        d = dna.load(rest[0].upper())
        print(dna.lock(d)); print("\nShort: " + dna.lock(d, short=True)); print("\nNever: " + "; ".join(dna.guards(d)))
    elif cmd == "board":
        board()
    else:
        die(__doc__)


if __name__ == "__main__":
    main(sys.argv)
