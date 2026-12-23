# stronger Chinese accent: S = Chinese reference + Chinese reading mode; T = strongly accented acting, converted to the character afterwards
import gc,time,torch,soundfile as sf
from common import *
O=f'{ROOT}/takes/accent'
zh={'mom':'你什么时候洗碗？我一天工作十二个小时，就问你一件小事。','grandpa':'耶鲁很好。哈佛也很好。坐下来，我们慢慢说。'}
def save(n,w,sr,t): sf.write(f'{O}/{n}.wav',w,sr);print(n,'%.1fs in %.0fs'%(len(w)/sr,time.time()-t),flush=True)
D={'mom':"Female, late 40s, Chinese immigrant mother speaking English as a second language with a strong, thick Mandarin Chinese accent: Mandarin vowels and rhythm, clipped syllables, softened final consonants, tonal pitch. Sharp, rapid-fire, mock-offended, building a guilt trip. Every word understandable. Real person, not a caricature.",
 'grandpa':"Male, late 70s, Chinese immigrant grandfather speaking English as a second language with a strong, thick Mandarin Chinese accent: Mandarin vowels and rhythm, clipped syllables, softened final consonants, tonal pitch. Low, warm, slow and deadpan. Every word understandable. Real person, not a caricature."}
m=load('Qwen3-TTS-12Hz-1.7B-VoiceDesign')
for c in D:
    for k in (0,1,2):
        torch.manual_seed(20+k);t=time.time();w,sr=m.generate_voice_design(text=LINES[c],language='English',instruct=D[c],max_new_tokens=300);save(f'{c}_actT{k}',w[0],sr,t)
del m;gc.collect();torch.cuda.empty_cache()
m=load('Qwen3-TTS-12Hz-1.7B-Base')
for c in zh:
    q=m.create_voice_clone_prompt(ref_audio=f'{O}/{c}_zhref.wav',ref_text=zh[c],x_vector_only_mode=False)
    torch.manual_seed(5);t=time.time();w,sr=m.generate_voice_clone(text=LINES[c],language='Chinese',voice_clone_prompt=q,max_new_tokens=300);save(f'{c}_S0',w[0],sr,t)
print('ACCENT2 DONE',flush=True)
