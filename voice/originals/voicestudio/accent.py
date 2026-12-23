# light Chinese accent, two ways that keep the voice, plus accented acting for a third way (voice conversion)
import gc,time,torch,soundfile as sf
from common import *
O=f'{ROOT}/takes/accent'
base={'mom':(f'{ROOT}/voices/mom/voice.wav',LINES['mom']),'grandpa':(f'{ROOT}/takes/grandpa_clone_0.wav',LINES['grandpa'])}
zh={'mom':'你什么时候洗碗？我一天工作十二个小时，就问你一件小事。','grandpa':'耶鲁很好。哈佛也很好。坐下来，我们慢慢说。'}
def save(n,w,sr,t): sf.write(f'{O}/{n}.wav',w,sr);print(n,'%.1fs in %.0fs'%(len(w)/sr,time.time()-t),flush=True)
m=load('Qwen3-TTS-12Hz-1.7B-Base')
for c in base:
    p=m.create_voice_clone_prompt(ref_audio=base[c][0],ref_text=base[c][1],x_vector_only_mode=False)
    torch.manual_seed(0);t=time.time();w,sr=m.generate_voice_clone(text=zh[c],language='Chinese',voice_clone_prompt=p,max_new_tokens=300);save(f'{c}_zhref',w[0],sr,t)
    q=m.create_voice_clone_prompt(ref_audio=f'{O}/{c}_zhref.wav',ref_text=zh[c],x_vector_only_mode=False)
    for k in (0,1):
        torch.manual_seed(k);t=time.time();w,sr=m.generate_voice_clone(text=LINES[c],language='English',voice_clone_prompt=q,max_new_tokens=300);save(f'{c}_A{k}',w[0],sr,t)
    torch.manual_seed(0);t=time.time();w,sr=m.generate_voice_clone(text=LINES[c],language='Chinese',voice_clone_prompt=p,max_new_tokens=300);save(f'{c}_B0',w[0],sr,t)
del m,p,q;gc.collect();torch.cuda.empty_cache()
m=load('Qwen3-TTS-12Hz-1.7B-VoiceDesign')
D={'mom':"Female, late 40s, Chinese immigrant mother who speaks fluent English with a light, natural Mandarin accent. Sharp, rapid-fire, mock-offended, pitch rising through a guilt trip. Real person, not a caricature.",
 'grandpa':"Male, late 70s, Chinese immigrant grandfather who speaks English with a light, natural Mandarin accent. Low, warm, calm and deadpan, pausing between the two sentences. Real person, not a caricature."}
for c in D:
    torch.manual_seed(1);t=time.time();w,sr=m.generate_voice_design(text=LINES[c],language='English',instruct=D[c],max_new_tokens=300);save(f'{c}_actC',w[0],sr,t)
print('ACCENT DONE')
