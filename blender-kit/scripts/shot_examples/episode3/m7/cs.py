from PIL import Image
S = Image.new("RGB", (2160, 1940)); H = "s9/f/crop/"
for i, f in enumerate((4, 9, 18, 42, 58)): S.paste(Image.open(f"{H}{f:04d}.png").convert("RGB").resize((720, 467)), (i % 3 * 720, i // 3 * 467))
S.paste(Image.open(H + "0100.png").convert("RGB"), (0, 940)); S.save("m7/c9.jpg", quality=93)
S = Image.new("RGB", (1620, 1050)); [S.paste(Image.open(f"s10/e/crop/{f:04d}.png").convert("RGB").resize((810, 1050)), (i * 810, 0)) for i, f in enumerate((1, 31))]; S.save("m7/c10.jpg", quality=93)
