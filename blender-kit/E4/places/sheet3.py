"""sheet3.py : round 3 sheet"""
import os
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); F="C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark/"
N=[("room0","8  room frozen"),("room1","8  first clap"),("room2","8  everyone claps"),("walk3","6  door kick"),("arcside","7  arc, side camera"),("archero","7  arc, low camera (thicker)"),("walk0","6  path start (check)"),("walk1","6  path middle (check)"),("walk2","6  path, u .74 (check)")]
w,h,t=460,818,34; f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",19); S=Image.new("RGB",(w*5,(h+t)*2+430),(24,24,26)); d=ImageDraw.Draw(S)
for i,(n,l) in enumerate(N): x,y=w*(i%5),(h+t)*(i//5); S.paste(Image.open(f"{H}/work/g_{n}.png").convert("RGB").resize((w-6,h),3),(x+3,y+t)); d.text((x+8,y+7),l,(255,236,190),font=f)
x=3; y=(h+t)*2; d.text((8,y+7),"FOR COMPARISON: quality floor F1-F3 and approved stills 1, 3a, 9 (not part of this work)",(150,220,255),font=f)
for p in [F+f"floor_F{i}.png" for i in (1,2,3)]+[f"{H}/../../approved_stills/{q}.png" for q in ("1","3a","9")]:
    im=Image.open(p).convert("RGB"); im=im.resize((int(im.width*390/im.height),390),3); S.paste(im,(x,y+t)); x+=im.width+6
S.save(f"{H}/sheet_places_3.jpg",quality=91)
