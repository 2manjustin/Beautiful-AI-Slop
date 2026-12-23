"""check_final.py : all frames of final/ -> size, whole file, borders between PC and Mac, sudden pictures, sheets"""
import json, numpy as np; from PIL import Image, ImageDraw
by=json.load(open("work/final_by.json")); S={}; Bk=[]; bad=[]
for f in range(1,169):
    try:
        Image.open(f"work/final/{f:04d}.png").load(); im=Image.open(f"final/{f:04d}.png").convert("RGB"); im.load(); assert im.size==(1080,1920)
    except Exception as e: bad.append((f,str(e))); continue
    a=np.asarray(im,float); m=a.mean((0,1)); assert m.mean()>15; S[f]=m; Bk.append(np.asarray(im.resize((27,48),Image.BOX),float)); im.resize((432,768),Image.LANCZOS).save(f"work/fs_{f:04d}.jpg",quality=92)
print("bad frames",bad,"count",len(S),"by",{w:sum(v==w for v in by.values()) for w in ("PC","Mac")}); st={f:abs(S[f]-S[f-1]).max() for f in range(2,169)}; b=[f for f in range(2,169) if by[str(f)]!=by[str(f-1)]]
print("borders",[(f,by[str(f-1)]+">"+by[str(f)],round(st[f],2)) for f in b]); r=[st[f] for f in range(21,169) if f not in b]; print("other steps after frame 20: mean",round(np.mean(r),2),"max",round(max(r),2)); wall=[a[4:9,4:22].mean() for a in Bk]; w=[abs(wall[f-1]-wall[f-2]) for f in b if f>20]; print("wall step at borders",[round(v,2) for v in w],"elsewhere max",round(max(abs(wall[f-1]-wall[f-2]) for f in range(21,169) if f not in b),2))
one=[(f,round(float(np.abs(Bk[f-1]-(Bk[f-2]+Bk[f])/2).mean()),2)) for f in range(21,168)]; print("frames unlike both neighbours, top 5:",sorted(one,key=lambda q:-q[1])[:5],"median",np.median([v for _,v in one]))
def sheet(fr,n,s,o):
    w,h=int(432*s),int(768*s); K=Image.new("RGB",(w*n,h*((len(fr)+n-1)//n)))
    for i,f in enumerate(fr): im=Image.open(f"work/fs_{f:04d}.jpg").resize((w,h)); ImageDraw.Draw(im).text((4,3),str(f),fill="white"); K.paste(im,(i%n*w,i//n*h))
    K.save(o,quality=90)
sheet([1,3,5,7,9,11,13,*range(16,169,6),168][:36],9,.5,"c2_final_sheet.jpg"); sheet(range(1,13),6,.7,"work/fin_a.jpg"); sheet(range(61,103),14,.32,"work/fin_b.jpg"); sheet(range(103,145),14,.32,"work/fin_c.jpg")
E=Image.new("RGB",(1600,800))
for i,f in enumerate((20,40,60,80,100,120,140,160)): E.paste(Image.open(f"final/{f:04d}.png").convert("RGB").crop((250,1025,450,1225)).resize((400,400)),(i%4*400,i//4*400))
E.save("work/ear.jpg",quality=92)
