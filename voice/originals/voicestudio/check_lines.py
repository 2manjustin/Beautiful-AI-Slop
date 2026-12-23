# check_lines.py ep part parts -> word match, silence at the ends, level for a share of the takes
import sys,re,json,difflib,whisper,torch,numpy as np
torch.set_num_threads(3)
R='D:/AI slop for claude/VoiceStudio/out/'+sys.argv[1];J=json.load(open(R+'/takes.json'));w=whisper.load_model('base',device='cpu',download_root='D:/AI slop for claude/VoiceStudio/cache/whisper')
n=lambda s:re.findall(r"[a-z0-9']+",s.lower().replace('-',' '))
o={}
for t in sorted(J)[int(sys.argv[2])::int(sys.argv[3])]:
    y=whisper.load_audio(f'{R}/{t}.wav');h=w.transcribe(y,fp16=False,language='en')['text'].strip();a,g=n(J[t]['text']),n(h)
    ok=sum(x.size for x in difflib.SequenceMatcher(None,a,g,autojunk=False).get_matching_blocks())/max(len(a),len(g),1)
    i=np.where(abs(y)>.02*abs(y).max())[0];sp=(i[-1]-i[0])/16000
    o[t]=dict(words=round(ok*100),speech=round(float(sp),2),peak=round(float(abs(y).max()),2),heard=h)
json.dump(o,open(f'{R}/check_{sys.argv[2]}.json','w'))
