import sys; from PIL import Image
out=sys.argv[1]; ims=[]
for a in sys.argv[2:]:
    n,x0,y0,x1,y1=a.split(","); i=Image.open(f"out/{n}.png").convert("RGB"); w,h=i.size; c=i.crop((int(float(x0)*w),int(float(y0)*h),int(float(x1)*w),int(float(y1)*h))); ims.append(c.resize((int(c.width*760/c.height),760),Image.LANCZOS))
S=Image.new("RGB",(sum(i.width for i in ims),760)); x=0
for i in ims: S.paste(i,(x,0)); x+=i.width
S.save(out,quality=92)
