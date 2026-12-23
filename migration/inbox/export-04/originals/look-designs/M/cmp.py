from PIL import Image
import os
T={"F1":"t197.5","F2":"t211","F3":"t44.5"}
W=Image.new("RGB",(2880,1080))
for i,(k,v) in enumerate(T.items()):
    W.paste(Image.open(f"../target/{v}.png").convert("RGB").resize((960,540),Image.LANCZOS),(i*960,0))
    if os.path.exists(f"w/{k}.png"): W.paste(Image.open(f"w/{k}.png").convert("RGB").resize((960,540),Image.LANCZOS),(i*960,540))
W.save("compare.jpg",quality=92)
