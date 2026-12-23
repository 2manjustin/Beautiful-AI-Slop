import studio_build as SB
from PIL import Image
K=SB.kits(); import move_kit as M
S=Image.new('RGB',(6*265,240),(200,160,130))
for i,(c,n,lid,mo) in enumerate((("TEEN","manic",0.,(0,0,0)),("TEEN","manic",0.,(.5,.3,0)),("TEEN","manic_closed",0.,(0,0,0)),("TEEN","smirk",0.,(0,0,0)),("GRANDPA","sipping_shut",0.,(0,0,0)),("GRANDPA","deadpan",0.,(0,0,0)))):
    m=M._paint(c,"smile",lid,(0,0),mo,0.,((n,1.),),0).resize((264,236)); S.paste(m,(i*265,2),m)
S.save('work/faces.jpg')
