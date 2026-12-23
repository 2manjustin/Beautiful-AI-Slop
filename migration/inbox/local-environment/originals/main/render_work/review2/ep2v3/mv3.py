import json,subprocess,numpy as np
b=json.load(open('s3/s3/built.json',encoding='utf8'));m=b['mouth']
if isinstance(m,str): m=eval(m)
p=subprocess.run(['ffmpeg','-nostdin','-v','error','-i','s3/s3_sound.mp4','-f','s16le','-ac','1','-ar','48000','-'],capture_output=True).stdout
a=np.frombuffer(p,'<i2').astype(float)
k=[int(np.sqrt((a[i*2000:(i+1)*2000]**2).mean())) for i in range(len(a)//2000)]
for i in range(6,66): print(i+1,k[i] if i<len(k) else None,m['TEEN'][i],end=' | ')
print(json.load(open('timing.json',encoding='utf8'))['clips']['s3']['beats'], b['timing'] if len(str(b['timing']))<900 else str(b['timing'])[:500])
