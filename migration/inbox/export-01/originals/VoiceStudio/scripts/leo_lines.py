# Leo's episode lines from his locked clip: whole takes, raw, plus closeness to the locked voice
import sys,json,time,torch,soundfile as sf,torch.nn.functional as F
from common import *
L={'ep1':{
'1_leo':(5.68,"Every kid has a dream school. Mine is Yale. Every kid has a study desk. Mine is Booth Four."),
'2_leo':(8.80,"Three thirty PM. The golden hour. Ninety quiet minutes before dinner rush to finish this AP Calc packet. No private tutor. Just me, a pencil, and pure discipline."),
'3a_leo':(2.90,"Locked in. Unstoppable. Until four oh five PM hits."),
'4_leo':(10.25,"Two General Tso's, extra crispy. Refill tea for Table Three. Meanwhile, my Calculus packet is just sitting over there watching my GPA fight for its fucking life."),
'5a_leo':(3.24,"Yes, fifteen minutes! No broccoli! Extra duck sauce!"),
'5b_leo':(3.45,"Bro, who orders six orders of crab rangoon at five PM?"),
'6_leo':(10.20,"By ten o'clock, my brain is fried. Then Grandma drops fresh bao without saying a word. And my eight-year-old sister flexes her spelling test like we're both getting into Yale."),
'7_leo':(8.10,"Chairs up. Grill off. Admissions officers don't have a checkbox for, survived Friday night. So I'll just have to outwork every rich kid on earth."),
'9_leo':(4.48,"Cool. So Yale is my safety school. Back to page thirteen.")},
'ep2':{
'1a_leo':(3.2,"I am literally three sentences away from finishing my Yale essay."),
'2a_leo':(4.5,"Mom, I'm applying to an Ivy League right now. Give me ten minutes, I swear."),
'3a_leo':(2.7,"Forty-five seconds later."),
'3c_leo':(1.8,"Mom, it hasn't even been a minute!"),
'5_leo':(5.5,"Bro, Grandpa won't even make eye contact. I am so fucking cooked."),
'6_leo':(7.5,"You cannot out-argue a Chinese mom. You just accept your fate, speedrun forty plates at Mach five, and pray Yale accepts dishwashing as a varsity sport."),
'7a_leo':(3.1,"Done. Spotless. Finally."),
'7b_leo':(2.6,"Three sentences left. We are so back."),
'9_leo':(3.8,"...I'm never getting into Yale.")},
'ep3':{
'1_leo':(5.8,"Three hours. Two words. Since birth. I have the worst writer's block in human history, and my brain is completely fried."),
'2_leo':(6.3,"So I snuck into the kitchen to, uh... clear my head. Just one tiny sip of Grandpa's tea. Strictly for academic purposes."),
'3_leo':(6.2,"I walked back into Booth Four... and suddenly, I could hear colors. Then I looked down at a leftover Crab Rangoon, and it hit me."),
'4_leo':(7.3,"Wait a minute... I am the Crab Rangoon. Crispy and guarded on the outside. Soft and cheesy on the inside. Waiting to be dipped in the sweet-and-sour sauce of Yale."),
'5_leo':(7.7,"Bro, I was literally Shakespeare. Plato. Socrates. Six hundred and fifty words in twelve minutes. No backspace. Pure, unfiltered fucking genius."),
'6_leo':(5.7,"Pack it up, New Haven. They're gonna build a statue of me. Time for bed."),
'7_leo':(6.0,"Next morning. Decaf. Ready to read the greatest college essay ever written."),
'8_leo':(6.5,"What the hell... why did I write three paragraphs about being deep-fried at three hundred seventy-five degrees?!")},
'ep4':{
'1a_leo':(2.8,"AP Physics. Projectile motion. Easy."),
'1b_leo':(3.0,"What the hell is that?"),
'2_leo':(6.8,"Booth Two brought a literal air-raid siren to dinner. And the parents? Just scrolling TikTok like nothing's happening."),
'3_leo':(4.5,"How the fuck is that my fucking problem?! I didn't birth it!"),
'5_leo':(6.0,"You know what? Fine. Let's test out projectile motion."),
'7_leo':(6.5,"For Yale!"),
'8_leo':(5.5,"Peace. Quiet. Five-star Yelp review secured."),
'9_leo':(4.5,"Also, I might've just ruined my background check.")}}
if __name__=='__main__':
    m=load('Qwen3-TTS-12Hz-1.7B-Base');V=f'{ROOT}/voices/leo';T=json.load(open(V+'/voice.json'))['text']
    p=m.create_voice_clone_prompt(ref_audio=V+'/voice.wav',ref_text=T,x_vector_only_mode=False);home=p[0].ref_spk_embedding.float()
    for ep in sys.argv[1:]:
        R=json.load(open(f'{ROOT}/out/{ep}/takes.json')) if os.path.exists(f'{ROOT}/out/{ep}/takes.json') else {}
        for i,(room,text) in L[ep].items():
            for b in range(4 if (ep,i)==('ep2','9_leo') else 2):
                if f'{i}_t{b*3+3}' in R: continue
                torch.manual_seed(100+b);t=time.time()
                ws,sr=m.generate_voice_clone(text=[text]*3,language=['English']*3,voice_clone_prompt=p*3 if len(p)==1 else p,max_new_tokens=300)
                for k,w in enumerate(ws):
                    n=f'{i}_t{b*3+k+1}';sf.write(f'{ROOT}/out/{ep}/{n}.wav',w,sr)
                    e=m.create_voice_clone_prompt(ref_audio=(w,sr),x_vector_only_mode=True)[0].ref_spk_embedding.float()
                    R[n]=dict(sec=round(len(w)/sr,2),room=room,fits=len(w)/sr<=room,like=round(F.cosine_similarity(home,e,dim=0).item(),3),text=text)
                    print(ep,n,R[n]['sec'],'room',room,'fits' if R[n]['fits'] else 'LONG','like',R[n]['like'],flush=True)
                json.dump(R,open(f'{ROOT}/out/{ep}/takes.json','w'),indent=1);print('  took %.0fs, peak %.1f GB'%(time.time()-t,torch.cuda.max_memory_allocated()/1e9),flush=True)
        print(ep,'EPISODE DONE',flush=True)
