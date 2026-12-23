"""sheet2.py : second sheet: the three repairs and the new parts, with approved stills below"""
import os
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); F="C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark/"
N=[("crack1","4  Before the split (unchanged)"),("crack2","4  REPAIR: split"),("dooropen","6  REPAIR: door"),("polwin","9  REPAIR: police car"),("walk0","6  NEW: path start, Booth Two"),("walk1","6  NEW: path middle, side-on"),("walk3","6  NEW: path end, door kick"),
("room0","8  NEW: room frozen"),("room1","8  NEW: first clap"),("room2","8  NEW: everyone claps"),("arcside","7  NEW: arc, side camera"),("archero","7  NEW: arc, low camera"),("polred","9  Police light, red"),("polblue","9  Police light, blue")]
w,h,t=460,818,34; f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",19); S=Image.new("RGB",(w*7,(h+t)*2+430),(24,24,26)); d=ImageDraw.Draw(S)
for i,(n,l) in enumerate(N): x,y=w*(i%7),(h+t)*(i//7); S.paste(Image.open(f"{H}/work/g_{n}.png").convert("RGB").resize((w-6,h),3),(x+3,y+t)); d.text((x+8,y+7),l,(255,236,190),font=f)
x=3; y=(h+t)*2; d.text((8,y+7),"FOR COMPARISON: quality floor F1-F3 and approved stills 1, 3a, 9 (not part of this work)",(150,220,255),font=f)
for p in [F+f"floor_F{i}.png" for i in (1,2,3)]+[f"{H}/../../approved_stills/{q}.png" for q in ("1","3a","9")]:
    im=Image.open(p).convert("RGB"); im=im.resize((int(im.width*390/im.height),390),3); S.paste(im,(x,y+t)); x+=im.width+6
S.save(f"{H}/sheet_places_2.jpg",quality=91)
