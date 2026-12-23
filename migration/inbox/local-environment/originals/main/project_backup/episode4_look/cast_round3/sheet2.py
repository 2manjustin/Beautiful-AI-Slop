"""sheet2.py : review round 2 -> EP4_cast_sheet2.jpg"""
import os; from PIL import Image, ImageDraw, ImageFont; H = os.path.dirname(os.path.abspath(__file__)); W = 1800; F = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 26)
R = [("1  High chair, new one-piece tray: from above, and from the clip 2 camera", ["chairtop", "clip2"]), ("2  Leo holding the baby: side-on, 3/4, front (clean sleeve, hands clear of the cuffs)", ["hold"]), ("   ... the same in the room, side-on; scoop at the chair; Customers 1-3 around Booth Four", ["holdr", "scoopr", "angry"]), ("4  Leo: normal, twitch, twitch hard, serene, FOR YALE!", ["faces2"]), ("   Close-ups in the room: twitch, serene; Grandpa slides the tea and nods", ["eye", "calm", "clip9"]), ("   Physics book: open, closing, shut", ["book"]), ("   Closing the book", ["shutting"]), ("   Door kick: knee up, sole on the door, seen from the front", ["kick"]), ("   Punt: ready, drop, contact, follow-through (the toy is stiff, unharmed, still screaming)", ["punt"]), ("   Mom leans out and points; Grandpa slides the tea", ["elders"]), ("5  Same spot, same room light: Leo, Customer 1, 2, 3, clapping man", ["sk_leo", "sk_angry1", "sk_angry2", "sk_angry3", "sk_clapper"])]
B = []
for t, N in R:
    I = [Image.open(f"{H}/out/{n}.png").convert("RGB") for n in N]; h = int(W / sum(i.width / i.height for i in I)); row = Image.new("RGB", (W, h + 44), (24, 22, 22)); ImageDraw.Draw(row).text((12, 8), t, (240, 232, 215), F); x = 0
    for i in I: w = round(i.width * h / i.height); row.paste(i.resize((w, h), Image.LANCZOS), (x, 44)); x += w
    B.append(row)
S = Image.new("RGB", (W, sum(b.height for b in B))); y = 0
for b in B: S.paste(b, (0, y)); y += b.height
S.save(f"{H}/EP4_cast_sheet2.jpg", quality=90); print(S.size)
