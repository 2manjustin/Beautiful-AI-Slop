import sys, glob
from PIL import Image, ImageDraw
F=sorted(glob.glob(sys.argv[1]+'/*.png')); S=Image.new('RGB',(2160,1280)); d=ImageDraw.Draw(S)
for k in range(12): i=round(k*(len(F)-1)/11); x,y=360*(k%6),640*(k//6); S.paste(Image.open(F[i]).convert('RGB').resize((360,640)),(x,y)); d.text((x+5,y+5),str(i+1),fill='lime')
S.save(sys.argv[2],quality=92)
