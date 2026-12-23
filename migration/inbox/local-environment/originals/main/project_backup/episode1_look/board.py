import sys
from PIL import Image
Q="C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark"
H=1400; a=Image.open(sys.argv[1]).convert("RGB"); a=a.resize((int(a.width*H/a.height),H),Image.LANCZOS); h=H//2
f=[Image.open(f"{Q}/floor_{n}.png").convert("RGB") for n in ("F1","F3")]; f=[i.resize((int(i.width*h/i.height),h),Image.LANCZOS) for i in f]
B=Image.new("RGB",(a.width+f[0].width+8,H)); B.paste(a,(0,0)); B.paste(f[0],(a.width+8,0)); B.paste(f[1],(a.width+8,h)); B.save(sys.argv[2],quality=93)
