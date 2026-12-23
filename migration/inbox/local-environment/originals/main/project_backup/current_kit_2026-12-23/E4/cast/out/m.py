import sys; from PIL import Image
ims=[Image.open(f"out/{n}.png").convert("RGB") for n in sys.argv[2:]]; W=1300; ims=[i.resize((W,int(i.height*W/i.width))) if i.width>i.height else i.resize((int(i.width*650/i.height),650)) for i in ims]
S=Image.new("RGB",(W,sum(i.height for i in ims))); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height
S.save(sys.argv[1])
