import sys, os; H = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path[:0] = [H, H + "/kit", H + "/kit/skill/scripts"]; sys.dont_write_bytecode = True
import kit_env; from kit_env import *; import cast_ep4 as C4; from PIL import Image
CF=C4.CF; ims=[]
def go(m, mo=None, lid=0.): CF.MOODS["zz"]=m; C4.LEO["zz"]=("zz",0); ims.append(C4.family_paint("TEEN","zz",lid,(0,0),mo))
A_=dict(base="angry",eye="big")
for mo in ((1.25,.35,-.15),(1.9,.6,0),(2.4,1.0,.1),(2.8,.8,-.1)): go(A_,mo)
for m,l in ((dict(base="flat",browup=1.5,mouth="flat"),0),(dict(base="flat",browup=1.5,mouth="flat"),.3),(dict(base="flat",browup=2,mouth=(0,0,.35)),.22),(dict(base="flat",browup=2,mouth="tiny"),.3)):
    try: go(m,None,l)
    except Exception as e: print(e)
print(ims[0].size); w=300; S=Image.new("RGB",(w*len(ims),w),(236,180,140))
for i,m in enumerate(ims): m=m.convert("RGBA").resize((w,w)); S.paste(m,(i*w,0),m)
S.save("out/ft.png")
