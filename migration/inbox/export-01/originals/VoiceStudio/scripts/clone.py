import time,json,torch,soundfile as sf
from common import *
T=json.load(open(f'{ROOT}/takes/ref_text.json'))
m=load('Qwen3-TTS-12Hz-1.7B-Base')
for c in ('mom','grandpa'):
    p=m.create_voice_clone_prompt(ref_audio=f'{ROOT}/takes/ref_{c}.wav',ref_text=T[c],x_vector_only_mode=False)
    for k in range(TAKES):
        torch.manual_seed(k);t=time.time()
        w,sr=m.generate_voice_clone(text=LINES[c],language='English',voice_clone_prompt=p,max_new_tokens=900)
        sf.write(f'{ROOT}/takes/{c}_clone_{k}.wav',w[0],sr);print(c,k,'%.1fs audio in %.1fs'%(len(w[0])/sr,time.time()-t),'peak GB %.1f'%(torch.cuda.max_memory_allocated()/1e9),flush=True)
