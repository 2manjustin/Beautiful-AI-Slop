"""real captions and panels of the Episode 1 overlay (S5/finish_kit) on the stills -> work/cap.jpg"""
import sys; sys.path[:0]=['../S5','../S5/skill/scripts']; sys.dont_write_bytecode=True
import finish_kit as K
from PIL import Image
import numpy as np
C=Image.new('RGB',(2100,1244)); 
for i,(n,t,pn) in enumerate((("3","at a leftover Crab Rangoon","BRAIN POWER: 1000%"),("4","Waiting to be dipped in the sauce","EPIPHANY UNLOCKED"),("8","being deep-fried at 375 degrees?!","YALE ODDS: -12%"))):
    a=Image.open(sys.argv[i+1] if len(sys.argv)>i+1 else f'final/{n}.png').convert('RGB').resize((1080,1920)); b=K.overlay(a.copy(),1.0,[dict(x=.5,y=.742,w=.8,t0=0,t1=3,text=t,who=None)],[]); d=np.abs(np.asarray(a).astype(int)-np.asarray(b)).sum(2)>60; y=np.where(d.any(1))[0]; print(n,'caption px y',y.min(),y.max()); b=K.overlay(b,1.0,[],[dict(title=pn,lines=[],pos="topright",size=.75,t0=0,t1=3,color="cyan",pop=False)]); C.paste(b.resize((700,1244)),(i*700,0))
C.save('work/cap.jpg')
