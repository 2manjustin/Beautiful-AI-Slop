# Episode 2 "The Ten-Minute Timer": 8 raw takes per line; one model load; resumable
import json,os,time,torch,soundfile as sf,torch.nn.functional as F
from common import *
L=[('leo','leo_1',"Ten minutes. Eight words left."),
('leo','leo_2',"Eight minutes fifty-five. Then I'm all yours."),
('mom','mom_1',"Dishes. Now."),
('mom','mom_2',"So… you're not doing the dishes?"),
('mom','mom_4',"Trash. Ten minutes."),
('mom','mom_3',"Am I annoying? Be honest. I work twelve hours, I ask one tiny thing—and you set a timer on your own mother?"),
('mom','mom_3_MANDARIN',"哎呀！Am I annoying? Be honest. I work twelve hours, I ask one tiny thing—and you set a timer on your own mother?")]
O=f'{ROOT}/out/ep2_v3';P=O+'/takes.json';R=json.load(open(P,encoding='utf8')) if os.path.exists(P) else {}
m=load('Qwen3-TTS-12Hz-1.7B-Base');print('model loaded',flush=True);V={}
for who in ('leo','mom'):
    d=f'{ROOT}/voices/{who}';V[who]=m.create_voice_clone_prompt(ref_audio=d+'/voice.wav',ref_text=json.load(open(d+'/voice.json',encoding='utf8'))['text'],x_vector_only_mode=False)
for who,i,text in L:
    p=V[who];home=p[0].ref_spk_embedding.float()
    for b in range(2):
        if f'{i}_t{b*4+4}' in R: continue
        torch.manual_seed(300+b);t=time.time()
        ws,sr=m.generate_voice_clone(text=[text]*4,language=['English' if who=='leo' else 'Chinese']*4,voice_clone_prompt=p*4,max_new_tokens=200)
        for k,w in enumerate(ws):
            n=f'{i}_t{b*4+k+1}';sf.write(f'{O}/{n}.wav',w,sr)
            e=m.create_voice_clone_prompt(ref_audio=(w,sr),x_vector_only_mode=True)[0].ref_spk_embedding.float()
            R[n]=dict(sec=round(len(w)/sr,2),like=round(F.cosine_similarity(home,e,dim=0).item(),3),text=text);print(n,R[n]['sec'],R[n]['like'],flush=True)
        json.dump(R,open(P,'w',encoding='utf8'),indent=1,ensure_ascii=False);print('  took %.0fs'%(time.time()-t),flush=True)
print('ALL DONE',flush=True)
