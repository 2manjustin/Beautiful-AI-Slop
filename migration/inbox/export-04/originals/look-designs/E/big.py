"""work/big.png: target left, ours right, full size rows"""
from PIL import Image
S=Image.new('RGB',(1920,1620))
for i,(f,t) in enumerate((('F1','t197.5'),('F2','t211'),('F3','t44.5'))):
    S.paste(Image.open(f'../target/{t}.png').convert('RGB').resize((960,540)),(0,i*540)); S.paste(Image.open(f'work/{f}_d.png').convert('RGB').resize((960,540)),(960,i*540))
S.save('work/big.png')
