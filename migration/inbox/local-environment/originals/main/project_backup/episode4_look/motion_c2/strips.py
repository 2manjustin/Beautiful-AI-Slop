from PIL import Image
def strip(fr,box,name,n,s):
    w,h=int((box[2]-box[0])*s),int((box[3]-box[1])*s); S=Image.new("RGB",(w*n,h*((len(fr)+n-1)//n)))
    for i,f in enumerate(fr): S.paste(Image.open(f"work/look_g/{f:04d}.png").convert("RGB").crop(box).resize((w,h)),((i%n)*w,(i//n)*h))
    S.save(f"work/{name}.jpg",quality=92)
strip([*range(33,49),*range(152,168)],(90,330,340,520),"s4",8,1.0); strip([*range(37,53)],(0,60,432,768),"s5",8,.55)
