# word accuracy, pace, pitch movement, clipping for every take
import sys,glob,os,re,difflib,numpy as np,librosa
from common import *
from faster_whisper import WhisperModel
w=WhisperModel('small.en',device='cpu',compute_type='int8',cpu_threads=2)
n=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace('-',' ').replace('40','forty').replace(' 5',' five').replace('12','twelve'))
for f in sorted(glob.glob(f'{ROOT}/takes/{sys.argv[1]}.wav')):
    b=os.path.basename(f);c=b.split('_')[0];y,sr=librosa.load(f,sr=16000)
    h=' '.join(s.text.strip() for s in w.transcribe(y,language='en')[0]);a,g=n(LINES[c]),n(h)
    ok=sum(x.size for x in difflib.SequenceMatcher(None,a,g,autojunk=False).get_matching_blocks())/max(len(a),len(g),1)
    p,v,_=librosa.pyin(y,fmin=60,fmax=500,sr=sr);p=p[v]
    st=np.std(12*np.log2(p/np.median(p))) if len(p) else 0
    print(b,'words %.0f%%'%(ok*100),'%.1fs'%(len(y)/sr),'wpm %.0f'%(len(a)*60*sr/len(y)),'pitch %.0fHz move %.1fst'%(np.median(p) if len(p) else 0,st),'peak %.2f'%abs(y).max(),'|',h,flush=True)
