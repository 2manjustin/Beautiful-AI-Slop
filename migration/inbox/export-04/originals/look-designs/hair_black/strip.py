"""python strip.py out.jpg view... -> original crop above, ours below"""
import sys
from PIL import Image
R="C:/Users/justi/OneDrive/Desktop/AI slop for claude/src_extract/brick-sitcom-studio/characters/"
O={"leo1":("t197.5",(1280,20,1800,540)),"leo2":("t211",(1330,40,1830,540)),"mom":("t44.5",(0,20,520,540)),"mei":("t44.5",(640,300,1180,840)),
"leo_f":("t40",(810,190,1130,510)),"leo_b":("t8",(400,230,860,690)),"leo_l":("t14",(300,210,700,610)),"mom_f":("MOM",(95,20,290,215)),"mom_w":("t14",(1360,190,1780,610)),"mei_f":("GIRL",(50,20,460,430)),"mei_s":("GIRL",(1210,60,1676,526)),"mei_c":("t57",(300,40,1120,860))}
def orig(n):
    t,b=O[n]; return Image.open(f"../target/{t}.png" if t[0]=="t" else R+t+"/refs/turnaround.png").convert("RGB").crop(b)
if __name__=="__main__":
    out,*v=sys.argv[1:]; s=640 if len(v)>2 else 900; im=Image.new("RGB",(s*len(v),2*s))
    for i,n in enumerate(v):
        for j,p in enumerate((orig(n),Image.open(f"w/{n}.png").convert("RGB"))): p=p.resize((int(p.width*s/max(p.size)),int(p.height*s/max(p.size))),3); im.paste(p,(i*s,j*s))
    im.save(out,quality=93)
