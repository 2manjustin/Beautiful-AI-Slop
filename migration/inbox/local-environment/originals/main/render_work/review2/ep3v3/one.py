from PIL import Image
R='D:/AI slop for claude/render_work/swarm/look4/E3_v3/'
L=[('s4/d',1),('s4/d',60),('s4/d',105),('s5a/a',1),('s5a/a',101),('s5b/c',1),('s5b/d',70),('s6/b',1),('s6/c',25),('s7/d',1),('s7/e',60),('s7/d',108),('s1/d',10),('s2a/a',30)]
S=Image.new('RGB',(7*300,2*534))
for i,(s,f) in enumerate(L):
    S.paste(Image.open(f'{R}{s}/motion/{f:04d}.png').convert('RGB').resize((300,533)),(i%7*300,i//7*534))
S.save(R+'../../../review2/ep3v3/one.png')
