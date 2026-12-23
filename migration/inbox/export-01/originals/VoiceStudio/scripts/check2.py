import sys,re,difflib,whisper,torch,numpy as np,importlib.util
torch.set_num_threads(3)
src=open('D:/AI slop for claude/VoiceStudio/scripts/common.py').read();ns={'__file__':'D:/AI slop for claude/VoiceStudio/scripts/common.py'};exec(src,ns)
w=whisper.load_model('base',device='cpu',download_root='D:/AI slop for claude/VoiceStudio/cache/whisper')
n=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace('-',' ').replace('40','forty').replace(' 5',' five').replace(' 4.',' four.').replace('12','twelve'))
for t in sys.argv[1:]:
    f=f'D:/AI slop for claude/VoiceStudio/takes/{t}.wav';y,sr=whisper.load_audio(f),16000;h=w.transcribe(f,fp16=False,language='en')['text'];a,g=n(ns['LINES'][t.split('/')[-1].split('_')[0]]),n(h)
    ok=sum(x.size for x in difflib.SequenceMatcher(None,a,g,autojunk=False).get_matching_blocks())/max(len(a),len(g),1)
    print(t,'words %.0f%%'%(ok*100),'%.1fs'%(len(y)/sr),'peak %.2f'%abs(y).max(),'|',h,flush=True)
