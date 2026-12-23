from PIL import Image
F='D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/'; O='D:/AI slop for claude/render_work/review2/ep4v3/'
op=lambda s,f:Image.open(f'{F}{s}/final_raw/{f:04d}.png').convert('RGB')
i=[op('c9',f) for f in (20,24,94)]; print(i[0].size)
def join(n,ims):
    S=Image.new('RGB',(sum(x.width for x in ims),max(x.height for x in ims))); x=0
    for a in ims: S.paste(a,(x,0)); x+=a.width
    S.save(O+n)
join('F_c9.png',[a.resize((675,1200)) for a in i])
b=(400,980,680,1260)
join('F_c9z.png',[a.crop(b).resize((660,660)) for a in i])
join('F_c9y.png',[i[0].crop((180,820,480,1120)).resize((660,660)),i[2].crop((560,820,860,1120)).resize((660,660)),i[2].crop((0,980,280,1260)).resize((660,660))])
h=[op('h1',1),op('h1',14),op('h3a',28),op('h3a',37)]
join('F_h.png',[a.resize((540,960)) for a in h])
