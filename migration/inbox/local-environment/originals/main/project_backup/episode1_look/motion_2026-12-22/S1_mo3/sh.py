"""sh.py DIR OUT W cols f,f,f : contact sheet with frame numbers"""
import sys; from PIL import Image, ImageDraw
d,o,w,c,f=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),[int(x) for x in sys.argv[5].split(",")]; h=w*16//9; s=Image.new("RGB",(w*c,h*-(-len(f)//c)))
for i,k in enumerate(f):
    im=Image.open(f"{d}/{k:05d}.png").convert("RGB").resize((w,h),1); ImageDraw.Draw(im).text((5,5),str(k),fill=(255,255,0)); s.paste(im,(i%c*w,i//c*h))
s.save(o,quality=92)
