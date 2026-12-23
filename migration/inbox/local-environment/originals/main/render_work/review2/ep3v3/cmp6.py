from PIL import Image, ImageChops, ImageStat
R = 'D:/AI slop for claude/render_work/swarm/look4/E3_v3/s6/'
def d(a, b):
    a = Image.open(R + a).convert('RGB'); b = Image.open(R + b).convert('RGB')
    if a.size != b.size: return a.size, b.size
    x = ImageChops.difference(a, b); s = ImageStat.Stat(x)
    return round(sum(s.mean) / 3, 3), max(e[1] for e in x.getextrema()), x.convert('L').point(lambda v: 255 * (v > 20)).getbbox()
for f in range(38, 47):
    print(f, 'c-e', d(f'c/motion/{f:04d}.png', f'e/motion/{f:04d}.png'))
print('c36-c37', d('c/motion/0036.png', 'c/motion/0037.png'))
print('c36-e38', d('c/motion/0036.png', 'e/motion/0038.png'))
print('c37-e38', d('c/motion/0037.png', 'e/motion/0038.png'))
print('c37-c38', d('c/motion/0037.png', 'c/motion/0038.png'))
