import sys; sys.path[:0]=['.','skill/scripts']
import bpy, props_kit as PK, props_desk as K
nb=PK.get("notebook",loc=(0,0,0),rot=0)
for q in nb["track"]: print([round(x,3) for x in q])
for v in (0,.1,.3,.5,.56,.67,.8,.93,1): print(v,[round(x,2) for x in K.ink_pos(nb,v)])
