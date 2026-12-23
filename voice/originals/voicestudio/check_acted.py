import glob,os,subprocess,whisper,torch
torch.set_num_threads(4)
w=whisper.load_model('base',device='cpu',download_root='D:/AI slop for claude/VoiceStudio/cache/whisper')
print('whisper cache',os.listdir(os.path.expanduser('~/.cache/whisper')) if os.path.isdir(os.path.expanduser('~/.cache/whisper')) else None)
S='D:/AI slop for claude/story_research/voices/Booth Four/'
for f in sorted(glob.glob('D:/AI slop for claude/VoiceStudio/takes/acted/*.wav')):
    c,n=os.path.basename(f)[:-4].split('_')
    v=subprocess.run(['ffmpeg','-i',f,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    print(c,n,[l.split(': ')[-1] for l in v.splitlines() if 'max_volume' in l or 'mean_volume' in l])
    if w:
        t=lambda p:w.transcribe(p,fp16=False,language='en')['text']
        print('  you: ',t(S+n+'_'+c+'.wav'),'\n  made:',t(f),flush=True)
