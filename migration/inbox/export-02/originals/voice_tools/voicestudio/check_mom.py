import glob,os,whisper,torch,numpy as np
torch.set_num_threads(4);w=whisper.load_model('base',device='cpu')
for f in sorted(glob.glob('D:/AI slop for claude/VoiceStudio/out/ep1/3b_mom*.wav')):
    y=whisper.load_audio(f);i=np.where(abs(y)>.02*abs(y).max())[0];z='_z' in f
    print(os.path.basename(f),'speech %.2f of 2.90'%((i[-1]-i[0])/16000),'peak %.2f'%abs(y).max(),'|',ascii(w.transcribe(y,fp16=False,language='en')['text']),flush=True)
