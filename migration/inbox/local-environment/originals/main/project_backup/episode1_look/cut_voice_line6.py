import wave,numpy as np,subprocess
def rd(f):
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
A,sr=rd('src2.wav');B,_=rd('src.wav');T=10**(-37/20)
# id: source, pieces, longest pause kept, pitch, tempo, slot in the script
L={'1_leo':(A,[(1.50,7.40)],.20,1.10,1.04,5.3),'2_leo':(A,[(7.84,17.95)],.16,1.10,1.06,7.2),'3a_leo':(A,[(18.38,20.95)],.3,1.10,1,3.6),'4_leo':(A,[(21.60,32.45)],.12,1.10,1.08,7.7),
'5a_leo':(A,[(33.40,37.0)],.22,1.12,1,3.7),'5b_leo':(A,[(37.36,41.14)],.16,1.10,1.03,3.0),'6_leo':(A,[(42.70,47.22),(48.22,54.92)],.24,1.10,1.05,7.7),'7_leo':(A,[(55.58,64.52)],.26,1.10,1.02,7.2),'9_leo':(A,[(65.0,69.32)],.45,1.08,1,4.0),'3b_mom':(B,[(9.98,12.72)],.5,1.08,1,2.7)}
L={'6_leo':L['6_leo']}
for k,(x,ps,mp,pit,tmp,slot) in L.items():
    y=np.concatenate([x[int(a*sr):int(b*sr)] for a,b in ps]);n=int(.01*sr);e=np.sqrt((y[:len(y)//n*n].reshape(-1,n)**2).mean(1));q=np.convolve(e,np.ones(3)/3,'same')<T
    keep=np.ones(len(e),bool);i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            ex=(j-i)-int(mp*100)
            if ex>0: m=(i+j)//2; keep[m-ex//2:m-ex//2+ex]=False
            i=j
        else: i+=1
    o=[];f=int(.005*sr);c=np.flatnonzero(np.diff(np.r_[0,keep.astype(int),0]))
    for a,b in zip(c[::2],c[1::2]):
        s=y[a*n:b*n].copy();s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f);o.append(s)
    z=np.concatenate(o);w=wave.open(f'ep1/r_{k}.wav','w');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((z*32767).astype(np.int16).tobytes());w.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'ep1/r_{k}.wav','-af',f'highpass=f=80,afftdn=nr=10:nf=-48,asetrate={int(sr*pit)},aresample=48000,rubberband=tempo={tmp/pit:.4f},acompressor=threshold=-20dB:ratio=2.2:attack=8:release=120,loudnorm=I=-16:TP=-1.5,aresample=48000','-ac','1',f'ep1/{k}.wav'],check=True)
    d=len(rd(f'ep1/{k}.wav')[0])/48000;print(f'{k}: {d:.2f}s slot {slot} {"OVER %.1f"%(d-slot) if d>slot else "fits"}')
