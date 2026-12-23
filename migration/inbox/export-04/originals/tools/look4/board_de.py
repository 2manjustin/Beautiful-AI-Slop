import os,sys
from PIL import Image,ImageDraw
L=os.path.dirname(os.path.abspath(__file__)); C=os.path.join(L,"..","final_B","retry")
T=["t197.5","t211","t44.5"]
rows=[("YOUR HIGGSFIELD ORIGINAL",[f"{L}/target/{t}.png" for t in T]),("DESIGN D",[f"{L}/D/F{i}.png" for i in(1,2,3)]),("DESIGN E",[f"{L}/E/F{i}.png" for i in(1,2,3)])]
W,H,B=800,450,44
o=Image.new("RGB",(W*3,(H+B)*3),(18,18,22)); d=ImageDraw.Draw(o)
for r,(n,fs) in enumerate(rows):
    y=r*(H+B); d.text((14,y+6),n,fill=(255,214,90) if r==0 else "white",font_size=28)
    for c,f in enumerate(fs): o.paste(Image.open(f).convert("RGB").resize((W-6,H)),(c*W+3,y+B))
o.save(f"{L}/board_DE.jpg",quality=90)
W2="C:/Users/justi/OneDrive/Desktop/AI slop for claude/samples/designs_D_E_board.jpg"; o.save(W2,quality=90)
