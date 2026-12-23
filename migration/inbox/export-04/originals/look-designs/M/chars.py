from PIL import Image
import os
W=Image.new("RGB",(5*480,540))
for i,c in enumerate(["TEEN","GRANDPA","GRANDMA","MOM","GIRL"]):
    p=f"w/C_{c}.png"
    if os.path.exists(p):
        m=Image.open(p).convert("RGB").resize((960,540),Image.LANCZOS); W.paste(m.crop((240,0,720,540)),(i*480,0))
W.save("chars.jpg",quality=92)
