from PIL import Image
F='D:/AI slop for claude/render_work/swarm/look4/E4_v3/finals/c8a/final_raw/'
I=[Image.open(f'{F}{f:04d}.png').convert('RGB') for f in (3,15,24)]
S=Image.new('RGB',(2100,1240))
for i,a in enumerate(I):
    S.paste(a.crop((80,820,480,1120)).resize((700,525)),(i*700,0)); S.paste(a.crop((0,560,1080,1240)).resize((700,440)),(i*700,560))
S.save('F_c8a.png')
