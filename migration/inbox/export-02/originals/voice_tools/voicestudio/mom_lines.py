# Mom's episode lines in her approved accent; z = with a little real Mandarin
import sys,json,time,torch,soundfile as sf,torch.nn.functional as F
from common import *
L={('ep1','3b_mom',2.90):{'':"Leo! Front counter, now!",'_z1':"Leo! 快点！Front counter, now!",'_z2':"哎呀，Leo! Front counter, now!"},
('ep2','1b_mom',1.9):{'':"Leo. When are you doing the dishes?",'_z1':"Leo. 你什么时候洗碗？When are you doing the dishes?"},
('ep2','2b_mom',2.4):{'':"Okay, okay. I don't bother you.",'_z1':"好好好。Okay, okay. I don't bother you."},
('ep2','3b_mom',1.9):{'':"So... you're not doing the dishes?",'_z1':"哎呀... you're not doing the dishes?"},
('ep2','4_mom',8.2):{'':"Am I annoying? Tell me. Be honest. Am I an annoying mom? I work twelve hours, I ask one tiny thing, when are you doing the dishes? And suddenly I'm the villain.",'_z1':"哎呀！Am I annoying? Tell me. Be honest. Am I an annoying mom? I work twelve hours, I ask one tiny thing, 什么时候洗碗？And suddenly I'm the villain."},
('ep2','8_mom',4.0):{'':"Okay, good. Now when are you gonna take out the trash?",'_z1':"好，good. Now when are you gonna take out the trash?"},
('ep4','4_mom',3.30):{'':"Leo! Customers complaining! Fix it now!",'_z1':"Leo! Customers complaining! 快点！Fix it now!",'_z2':"哎呀，Leo! Customers complaining! Fix it now!"},
('ep3','9_mom',6.00):{'':"Why are you telling Yale you're a Crab Rangoon? And who drank Grandpa's tea? Go do the dishes.",'_z1':"哎呀！Why are you telling Yale you're a Crab Rangoon? And who drank Grandpa's tea? 快去洗碗！",'_z2':"Why are you telling Yale you're a Crab Rangoon? And who drank Grandpa's tea? 快去洗碗！Go do the dishes."}}
if __name__=='__main__':
    m=load('Qwen3-TTS-12Hz-1.7B-Base');V=f'{ROOT}/voices/mom'
    p=m.create_voice_clone_prompt(ref_audio=V+'/voice.wav',ref_text=json.load(open(V+'/voice.json'))['text'],x_vector_only_mode=False);home=p[0].ref_spk_embedding.float();R={}
    P=f'{ROOT}/out/mom_takes.json';R=json.load(open(P,encoding='utf8')) if os.path.exists(P) else {}
    # arguments: ep:line:version:batches, e.g. ep2:1b_mom:_z1:2 (version empty = as written)
    for job in sys.argv[1:]:
        ep,i,z,nb=job.split(':');room,S=next((k[2],v) for k,v in L.items() if k[:2]==(ep,i));text=S[z]
        for b in range(int(nb)):
            if os.path.exists(f'{ROOT}/out/{ep}/{i}{z}_t{b*4+4}.wav'): continue
            torch.manual_seed(200+b);t=time.time()
            ws,sr=m.generate_voice_clone(text=[text]*4,language=['Chinese']*4,voice_clone_prompt=p*4,max_new_tokens=300)
            for k,w in enumerate(ws):
                n=f'{i}{z}_t{b*4+k+1}';sf.write(f'{ROOT}/out/{ep}/{n}.wav',w,sr)
                e=m.create_voice_clone_prompt(ref_audio=(w,sr),x_vector_only_mode=True)[0].ref_spk_embedding.float()
                R[f'{ep}/{n}']=dict(sec=round(len(w)/sr,2),room=room,like=round(F.cosine_similarity(home,e,dim=0).item(),3),text=text);print(ep,n,R[f'{ep}/{n}']['sec'],'room',room,'like',R[f'{ep}/{n}']['like'],flush=True)
            json.dump(R,open(P,'w',encoding='utf8'),indent=1,ensure_ascii=False)
    print('MOM DONE',flush=True)
