"""the opening sign of Episodes 11 and 12: a flashing neon board in the front window of Episode 6 (night, snow behind it)"""
from lib import *
own=lambda n,c,e,base: P7.own_glow(n,c,e,base)
def _mats(c):
    a,b,e={"red":("#FF1808","#7A0802",.95),"gold":("#FFB010","#8A4E02",.95),"blue":("#1E8CFF","#062E80",.95),"white":("#FFF1D8","#9A8A70",.9)}[c]
    return own("neon_"+c,a,e,b), FS.pmat("neon_off_"+c,b,.4,.3)
def board(lines,tube,name="nsign"):
    """lines: (text, width, letter height, x, z, colour). Returns the maker for P6.sign and the flash function"""
    G={}; P6.FONT=UP+"/fonts/"
    def sign(parent=None,loc=(0,0,0),name=name):
        w,h=P6.SIGN["w"],P6.SIGN["h"]; g=SK.empty(name,loc,parent); t=SK.empty(name+"_turn",(0,0,0),g); G.update(obj=g,turn=t,front=[],back=[],t=0.,on=[[],[]],off=[[],[]])
        bd=FS.pmat("n_board","#17131C",.38,.3); rim=FS.pmat("n_rim","#5A2A18",.45,.25); st=P5.chrome(); SK.block(name+"_board",(w,.14,h),(0,0,0),bd,t,.05)
        for x,z,a,b in ((0,h/2-.04,w+.06,.12),(0,-h/2+.04,w+.06,.12),(-w/2+.03,0,.12,h+.04),(w/2-.03,0,.12,h+.04)): SK.block(name+"_rim",(a,.22,b),(x,0,z),rim,t,.04)
        R=K.rrect(w-.34,h-.34,.16)
        for k,m in zip(("on","off"),_mats(tube)): G[k][1].append(P6.stroke(f"{name}_{k}_tube",[(x,-.115,z) for x,z in R],.030,m,t,True))
        for i,(s,ww,hh,x,z,c) in enumerate(lines):
            for k,m in zip(("on","off"),_mats(c)): G[k][0].append(P6._word(f"{name}_{k}_{i}",s,ww,hh,(x,-.115,z),m,t,"Inter-ExtraBold.otf"))
        for x in (-w/2-.17,w/2+.17): E.cyl(name+"_ch",.03,1.0,(x,0,.5),st,g,seg=12)
        return G
    def flash(t):      # letters stay lit from picture 1; frame and letters take turns, one short dark blink
        d=.30<t%.62<.40; f=int(t/.16)%2==0
        for q,v in ((0,not d),(1,f)): [setattr(o,"hide_render",not v) for o in G["on"][q]]; [setattr(o,"hide_render",v) for o in G["off"][q]]
    return sign,flash
def sign_shot(s,lines,tube,w=3.3,h=2.3):
    """the whole first shot: sign large in the picture, small push in, whip-pan at the beat 'whip'"""
    P6.SIGN.update(w=w,h=h,z=5.05); mk,flash=board(lines,tube); P6.sign=mk; P6.sign_at=lambda S,t:None; s.S=P6.window(0,False); s.wake(); X,Y,Z=P6.SIGN["x"],P6.SIGN["y"],P6.SIGN["z"]; T=s.b.get("whip",.95); eye=(X,-5.2,4.9)
    SK.light(s.S,eye,(X,Y,Z)); s.hooks.append(flash); s.hooks.append(lambda t:P6.snow_at(s.S,t*1.6)); s.kind="window"
    s.camk(0,(X+.25,-5.9,4.75),(X,Y,Z-.24),36); s.camk(T-.06,(X+.05,-6.5,4.85),(X,Y,Z-.26),36); s.camk(T+.10,(X-.4,-6.3,4.4),(X-3.2,Y+1.6,Z-1.6),36)      # sign high in the picture: its last line stays above the caption
