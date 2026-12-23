import json,subprocess,librosa
from common import *
from faster_whisper import WhisperModel
w=WhisperModel('small.en',device='cpu',compute_type='int8');o={}
for c,f in REF.items():
    p=f'{ROOT}/takes/ref_{c}.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{REFS}/{f}.mp3','-ac','1','-ar','24000',p],check=True)
    o[c]=' '.join(s.text.strip() for s in w.transcribe(librosa.load(p,sr=16000)[0],language='en')[0]);print(c,o[c])
json.dump(o,open(f'{ROOT}/takes/ref_text.json','w'))
