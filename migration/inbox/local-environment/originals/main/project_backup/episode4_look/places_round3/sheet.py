"""sheet.py : labelled sheet of the places, with quality floor pictures in the last row"""
import os
from PIL import Image, ImageDraw, ImageFont
H=os.path.dirname(os.path.abspath(__file__)); F="C:/Users/justi/OneDrive/Desktop/AI slop for claude/quality_benchmark/"
N=[("waves","1  Sound rings, cup hops"),("b2leo","2/6  Booth Two from Booth Four (stand-ins)"),("b2cast","2  Booth Two, CAST people + rings"),("crack0","4  Crack starts"),("crack1","4  Crack runs, holds"),("crack2","4  Cup splits"),("doorin","6  Front door, inside"),("dooropen","6  Door open, bell rings"),
("front","7  Outside, wide"),("hero","7  Outside, low punt angle"),("sky","7  Clouds"),("space","7  Space, trail to the sun"),("sun","7  TING"),("polred","9  Police light, red"),("polblue","9  Police light, blue"),("polwin","9  Car outside the window")]
w,h,t=405,720,34; f=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",18); S=Image.new("RGB",(w*8,(h+t)*2+430),(24,24,26)); d=ImageDraw.Draw(S)
for i,(n,l) in enumerate(N): x,y=w*(i%8),(h+t)*(i//8); S.paste(Image.open(f"{H}/work/g_{n}.png").convert("RGB").resize((w-6,h),3),(x+3,y+t)); d.text((x+8,y+7),l,(255,236,190),font=f)
x=3; y=(h+t)*2; d.text((8,y+7),"FOR COMPARISON: quality floor F1-F3 and approved stills 1, 3a, 9 (not part of this work)",(150,220,255),font=f)
for p in [F+f"floor_F{i}.png" for i in (1,2,3)]+[f"{H}/../../approved_stills/{q}.png" for q in ("1","3a","9")]:
    im=Image.open(p).convert("RGB"); im=im.resize((int(im.width*390/im.height),390),3); S.paste(im,(x,y+t)); x+=im.width+6
S.save(f"{H}/sheet_places.jpg",quality=91); print(S.size,x)
