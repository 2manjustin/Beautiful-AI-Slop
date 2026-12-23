import sys; sys.path[:0]=['skill/scripts','.']
import facepaint as FP, texb as TB
from PIL import Image
I=[]
for a in ((("blink"),0.,None),("blink",1.,None),("smile",1.,None),("flat",1.,(0,.15,0)),("smile",1.,(0,.9,.5))):
    im=FP.paint("GRANDPA",a[0],a[1],(0,0),a[2],0.,((a[0] if a[0]!='blink' else 'smile',1.),),0.); I.append(im)
for n in ("blink",):
    for fn in ("face","draw","paint"):
        if hasattr(TB,fn): print(fn)
import studio_build
x=TB.face("GRANDPA","blink")
print(type(x), x and x.size)
if x: I[0]=x
S=Image.new('RGB',(400*len(I),400),(225,170,130)); 
for k,i in enumerate(I): i=i.convert('RGBA').resize((400,400)); S.paste(i,(400*k,0),i)
S.save('work/tface.jpg'); print(I[0].size)
