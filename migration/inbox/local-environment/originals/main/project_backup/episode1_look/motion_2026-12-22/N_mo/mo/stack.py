import sys
from PIL import Image
W=1500; ims=[Image.open(f'mo/{n}.jpg') for n in sys.argv[1:]]; ims=[i.resize((W,int(i.height*W/i.width))) for i in ims]; S=Image.new('RGB',(W,sum(i.height for i in ims))); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height
S.save('mo/look.jpg',quality=90)
