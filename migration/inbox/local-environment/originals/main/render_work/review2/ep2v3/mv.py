import json,subprocess,sys,numpy as np
t=json.load(open('../V3/timing.json',encoding='utf8')) if 0 else json.load(open(sys.argv[1],encoding='utf8'))
c=t['clips']
for s in('s2','s5a'):
  k=c[s] if isinstance(c,dict) else next((x for x in c if x.get('id',x.get('name'))==s),None)
  print(s,json.dumps(k,ensure_ascii=False)[:1500])
  b=json.load(open(f'{s}/{s}/built.json',encoding='utf8'));print({q:str(v)[:900] for q,v in b.items() if q in('mouth','timing')})
  p=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f'{s}/{s}_sound.mp4','-f','s16le','-ac','1','-ar','48000','-'],capture_output=True).stdout
  a=np.frombuffer(p,'<i2').astype(float);n=len(a)//2000
  print([int(np.sqrt((a[i*2000:(i+1)*2000]**2).mean())) for i in range(n)])
