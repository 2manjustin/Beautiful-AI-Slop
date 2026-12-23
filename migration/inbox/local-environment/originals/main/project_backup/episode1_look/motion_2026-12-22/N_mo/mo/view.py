"""view.py sheet DIR OUT.jpg cols width f1,f2,.. [x0,y0,x1,y1 in 0..1]"""
import sys; from PIL import Image, ImageDraw
d,o,c,w,fr=sys.argv[1:6]; c=int(c); w=int(w); fr=[int(v) for v in fr.split(",")] if "," in fr else list(range(*[int(v) for v in fr.split(":")])); b=[float(v) for v in sys.argv[6].split(",")] if len(sys.argv)>6 else [0,0,1,1]; S=None
for i,f in enumerate(fr):
    im=Image.open(f"{d}/{f:04d}.png").convert("RGB"); im=im.crop((int(b[0]*im.width),int(b[1]*im.height),int(b[2]*im.width),int(b[3]*im.height))); h=int(im.height*w/im.width); im=im.resize((w,h),Image.LANCZOS)
    if S is None: S=Image.new("RGB",(c*w,h*((len(fr)+c-1)//c)))
    ImageDraw.Draw(im).text((4,4),str(f),fill=(0,255,0)); S.paste(im,((i%c)*w,(i//c)*h))
S.save(o,quality=90)
