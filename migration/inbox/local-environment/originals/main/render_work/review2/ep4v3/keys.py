from PIL import Image
R='D:/AI slop for claude/render_work/swarm/look4/E4_v3/'
for k in ('c4b_r3','c4d_r3','c4c_r1','c5a_r1','c5b_r1','c6a_r1','c6b_r1','c6c_r1'):
    print(k,Image.open(f'{R}{k}/keys.jpg').size)
def row(n,ks):
    I=[]
    for k in ks:
        i=Image.open(f'{R}{k}/keys.jpg').convert('RGB'); I.append(i.resize((int(i.width*760/i.height),760)))
    S=Image.new('RGB',(sum(i.width for i in I)+10*len(I),760)); x=0
    for i in I: S.paste(i,(x,0)); x+=i.width+10
    S.save('D:/AI slop for claude/render_work/review2/ep4v3/'+n); print(n,S.size)
row('k4.png',('c4b_r3','c4d_r3','c4c_r1')); row('k5.png',('c5a_r1','c5b_r1')); row('k6.png',('c6a_r1','c6b_r1','c6c_r1'))
