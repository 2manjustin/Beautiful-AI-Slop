# system python: words.py dir1 dir2 ... -> share of script words understood per line (two decodings averaged)
import sys,re,torch,whisper,difflib,os,json
torch.set_num_threads(3);m=whisper.load_model('base',device='cpu')
T={'1_leo':"every kid has a dream school mine is yale every kid has a study desk mine is booth four",'2_leo':"330 pm the golden hour 90 quiet minutes before dinner rush to finish his ap calc packet no private tutor just me a pencil and pure discipline",'3a_leo':"locked in unstoppable until 405 hits",'3b_mom':"leo front counter now",'4_leo':"two general tso's extra crispy refill tea for table three meanwhile my calculus packet is sitting over there watching my gpa fight for its fucking life",'5a_leo':"yes 15 minutes no broccoli extra duck sauce",'5b_leo':"bro who orders six orders of crab rangoon at 5 pm",'6_leo':"by 10 o'clock my brain is fried then grandma drops fresh bao without saying a word and my 8 year old sister is flexing her spelling test like we're both getting into yale",'7_leo':"chairs up grill off admissions officers don't have a checkbox for survived friday night so i just have to outwork every rich kid on earth",'9_leo':"cool so yale is my safety school back to page 13"}
N=lambda s:re.sub(r"[^a-z0-9' ]"," ",s.lower().replace('.','').replace(':','')).replace('five','5').replace('four','4').split()
for d in sys.argv[1:]:
    tot=[]
    for k,t in T.items():
        f=f'{d}/{k}.wav'
        if not os.path.exists(f): continue
        a=whisper.load_audio(f);a=torch.cat([torch.zeros(4800),torch.from_numpy(a),torch.zeros(8000)]);r=N(t);s=[]
        h=N(m.transcribe(a,fp16=False,language='en',temperature=0)['text']);s=sum(b.size for b in difflib.SequenceMatcher(None,r,h,False).get_matching_blocks())/len(r)
        tot.append(s);print(f"{d:10s} {k:7s} {100*s:3.0f}%  {' '.join(h)}",flush=True)
    if tot: print(d,'mean %.0f%%'%(100*sum(tot)/len(tot)))
