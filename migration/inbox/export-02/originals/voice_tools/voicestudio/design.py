import time,torch,soundfile as sf
from common import *
m=load('Qwen3-TTS-12Hz-1.7B-VoiceDesign')
for c in LINES:
    for k in range(len(LEOS) if c=='leo' else TAKES):
        torch.manual_seed(k);t=time.time()
        w,sr=m.generate_voice_design(text=LINES[c],language='English',instruct=LEOS[k] if c=='leo' else DESIGN[c],max_new_tokens=900)
        sf.write(f'{ROOT}/takes/{c}_design_{k}.wav',w[0],sr);print(c,k,'%.1fs audio in %.1fs'%(len(w[0])/sr,time.time()-t),'peak GB %.1f'%(torch.cuda.max_memory_allocated()/1e9),flush=True)
