"""python overlay.py story_folder picture_folder out_folder [prefix] : the story's panels and captions on finished pictures from elsewhere; nothing is rendered or regraded.
Run `studio.py check story.json` first. Picture names: <prefix><shot>.png or <prefix><shot without its c>.png. Makes out/<same name>.png and out/all_clips.jpg (3 across, to be read on a phone)"""
import hashlib, json, os, subprocess, sys
from PIL import Image, ImageDraw
import finish_kit as K
BOARD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "H1", "board.py"); D, src, out = sys.argv[1:4]; pre = sys.argv[4] if len(sys.argv) > 4 else ""; J = json.load(open(f"{D}/overlay.json")); os.makedirs(out, exist_ok=True); T = []; miss = []; new = []; mem = f"{out}/.done.json"; done = json.load(open(mem)) if os.path.exists(mem) else {}; kit = open(K.__file__, "rb").read()
for i, q in J.items():
    n = next((n for n in (i, i[1:], {"c3a": "3"}.get(i, i)) if os.path.exists(f"{src}/{pre}{n}.png")), None)
    if not n: miss.append(i); continue
    key = hashlib.sha1(open(f"{src}/{pre}{n}.png", "rb").read() + json.dumps(q, sort_keys=True).encode() + kit).hexdigest()
    if done.get(n) == key and os.path.exists(f"{out}/{n}.png"): T.append((i, Image.open(f"{out}/{n}.png").convert("RGB"))); continue      # neither the picture nor its panels changed
    P = [{**{k: v for k, v in p.items() if k != "flash"}, "color": p.get("color", "red" if p.get("flash") else "cyan"), "pop": False} for p in q["panels"]]
    im = K.overlay(Image.open(f"{src}/{pre}{n}.png").convert("RGB"), q["t"], q["subs"], P); im.save(f"{out}/{n}.png"); T.append((i, im)); done[n] = key; new.append(n)
    if os.path.exists(BOARD): os.makedirs(f"{out}/boards", exist_ok=True); subprocess.run([sys.executable, BOARD, f"{out}/{n}.png", f"{out}/boards/{n}.jpg"])
json.dump(done, open(mem, "w"))
if T:
    n = min(3, len(T)); w, h, g, top = 620, 1102, 14, 54; C = Image.new("RGB", (n * (w + g) + g, -(-len(T) // n) * (h + top + g) + g), (24, 20, 18)); d = ImageDraw.Draw(C); f = K.font(38)
    for k, (i, a) in enumerate(T): x, y = g + k % n * (w + g), g + k // n * (h + top + g); d.text((x + 6, y + 2), "Clip " + i[1:], font=f, fill=(255, 220, 150)); C.paste(a.resize((w, h), Image.LANCZOS), (x, y + top))
    C.save(f"{out}/all_clips.jpg", quality=90)
print(len(T), "pictures | made again:", *(new or ["none"]), "| missing:", *miss)
