from PIL import Image,ImageDraw
import os
S='C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/segs/'
for k,segs in enumerate([[34,37,38,39],[40,41,42,43],[45,46,47,49,50]]):
    W=640;H=360
    im=Image.new('RGB',(W*3,H*len(segs)))
    for r,s in enumerate(segs):
        for c,l in enumerate('amz'):
            p=f'{S}s{s:02d}{l}.png'
            if os.path.exists(p): im.paste(Image.open(p).convert('RGB').resize((W,H)),(c*W,r*H))
        ImageDraw.Draw(im).text((5,r*H+5),str(s),fill=(255,0,0))
    im.save(f'C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad/swarm/look4/S5/ref{k}.jpg',quality=90)
