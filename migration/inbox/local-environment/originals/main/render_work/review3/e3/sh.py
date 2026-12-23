import sys,glob,os
from PIL import Image,ImageDraw
d,name,n,w=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); st=int(sys.argv[5]) if len(sys.argv)>5 else 1
P=sorted(glob.glob(d+'/*.png'))[::st]; a=Image.open(P[0]); print(name,a.size,len(P)); h=w*a.size[1]//a.size[0]
im=Image.new('RGB',(n*w,((len(P)+n-1)//n)*h)); g=ImageDraw.Draw(im)
for i,p in enumerate(P):
    im.paste(Image.open(p).convert('RGB').resize((w-2,h-2),1),((i%n)*w,(i//n)*h)); g.text(((i%n)*w+3,(i//n)*h+2),os.path.basename(p)[:4],fill='yellow')
im.save(os.path.dirname(os.path.abspath(sys.argv[0]))+'/'+name+'.jpg',quality=92)
