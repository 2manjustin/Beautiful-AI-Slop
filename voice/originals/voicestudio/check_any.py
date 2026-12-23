# check_any.py part parts file... -> speech length, level and words heard
import sys,os,whisper,torch,numpy as np
torch.set_num_threads(2);w=whisper.load_model('base',device='cpu',download_root='D:/AI slop for claude/VoiceStudio/cache/whisper')
for f in sorted(sys.argv[3:])[int(sys.argv[1])::int(sys.argv[2])]:
    y=whisper.load_audio(f);i=np.where(abs(y)>.02*abs(y).max())[0]
    print(os.path.basename(f)[:-4],'%.2f s'%((i[-1]-i[0])/16000),'|',ascii(w.transcribe(y,fp16=False,language='en')['text'].strip()),flush=True)
