"""labelled sheet from out/*.png -> EP4_cast_sheet.jpg"""
from PIL import Image, ImageDraw, ImageFont
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", s); W = 1700; O = lambda n: Image.open(f"out/{n}.png").convert("RGB"); fit = lambda im, w: im.resize((w, round(im.height * w / im.width)), 3)
R = [("PEOPLE", fit(O("people"), W), [(165, "DAD, Booth Two"), (435, "MUM, Booth Two"), (712, "CUSTOMER 1, whiny"), (988, "CUSTOMER 2, inspector"), (1262, "CUSTOMER 3, review"), (1535, "SLOW-CLAP MAN")]),
     ("POSES", fit(O("acts"), W), [(190, "1 points, shouts"), (590, "2 points, shouts"), (1010, "3 shows the review"), (1460, "slow clap")]),
     ("BABY", fit(O("baby"), W), [(180, "calm / tiny: normal, far face"), (520, "screaming"), (860, "head shake"), (1140, "at arm's length"), (1535, "flying, still screaming")])]
R.append(("HOLD", fit(O("hold"), W), [(400, "arm's length, side"), (1010, "turned"), (1450, "nearly front")]))
b = O("booth"); c = O("close"); h = 1000; b = b.resize((round(b.width * h / b.height), h), 3).crop((0, 0, 1700 - 818, h)) if False else fit(b, 882); c = c.resize((818, 1000), 3); X = Image.new("RGB", (W, 1000), "#2a201a"); X.paste(b, (0, (1000 - b.height) // 2)); X.paste(c, (882, 0)); R.append(("BOOTH", X, [(441, "Booth Two: feeds, no brand"), (1290, "close test, 40 samples")]))
S = Image.new("RGB", (W, sum(i.height + 50 for _, i, _ in R)), "#1c1512"); d = ImageDraw.Draw(S); y = 0
for _, i, T in R:
    S.paste(i, (0, y)); y += i.height
    for x, t in T: d.text((x, y + 25), t, "#F6E3AE", F(23), "mm")
    y += 50
S.save("EP4_cast_sheet.jpg", quality=92); print(S.size)
