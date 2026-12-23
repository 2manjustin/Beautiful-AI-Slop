import wave, numpy as np
from PIL import Image, ImageDraw, ImageStat
O='D:/AI slop for claude/render_work/review2/ep3v3/'
w=wave.open(O+'ep3.wav'); a=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; sr=16000
def lv(t0,t1):
    x=a[int(t0*sr):int(t1*sr)]; return round(20*np.log10(np.sqrt((x**2).mean())+1e-6),1)
print('peak',abs(a).max())
for t in np.arange(20.3,21.2,.05):
    x=a[int(t*sr):int((t+.05)*sr)]*np.hanning(800); s=abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(800,1/sr); print(round(t,2),lv(t,t+.05),'1k share',round(s[(f>940)&(f<1060)].sum()/s.sum(),2),end=' | ')
print()
L=[Image.open(f'{O}film/{f:04d}.png').convert('L') for f in range(748,796)]
print('luma s8b',[round(ImageStat.Stat(i).mean[0]) for i in L])
fr=list(range(833,953,3)); S=Image.new('RGB',(10*200,4*180))
for i,f in enumerate(fr):
    im=Image.open(f'{O}film/{f:04d}.png').convert('RGB').crop((0,130,135,250)).resize((200,178)); ImageDraw.Draw(im).text((3,2),f'{f} {lv((f-1)/24,(f+1)/24):.0f}',fill='yellow'); S.paste(im,(i%10*200,i//10*180))
S.save(O+'mom.png')
for f in (215,218,221,224,227,230,234,238): pass
S=Image.new('RGB',(8*250,445))
for i,f in enumerate((239,245,248,754,757,762,786,795)):
    S.paste(Image.open(f'{O}film/{f:04d}.png').convert('RGB').resize((250,445)),(i*250,0))
S.save(O+'cap.png')
