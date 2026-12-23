# venv python: close.py dir ... -> closeness to voice_check, timing, melody against the user's own take
import sys,os,glob,numpy as np,librosa,soundfile as sf,torch
torch.set_num_threads(4)
from safetensors.torch import load_file
from chatterbox.models.voice_encoder import VoiceEncoder
v=VoiceEncoder();v.load_state_dict(load_file(os.path.expanduser('~/.cache/brick-sitcom/chatterbox/model/ve.safetensors')));v.eval()
L=lambda f:librosa.load(f,sr=16000)[0]
E=lambda y:v.embeds_from_wavs([y],sample_rate=16000,as_spk=True)
R={'leo':E(L('ref/TEEN.wav')),'mom':E(L('ref/MOM.wav'))};c=lambda a,b:float(np.dot(a,b)/np.linalg.norm(a)/np.linalg.norm(b))
F=lambda y:librosa.pyin(y,fmin=70,fmax=450,frame_length=1024,sr=16000,hop_length=320)[0]
print('TEEN vs MOM (different people) %.2f'%c(R['leo'],R['mom']))
for d in sys.argv[1:]:
    for f in sorted(glob.glob(d+'/[0-9]*.wav')):
        k=os.path.basename(f)[:-4];w=k.split('_')[1];y=L(f);s=L('ep1/'+k+'.wav');a,b=F(y),F(s);n=min(len(a),len(b));q=~np.isnan(a[:n])&~np.isnan(b[:n]);A,B=np.log2(a[:n][q]),np.log2(b[:n][q])
        print(f"{d} {k:7s} voice {c(E(y),R[w]):.2f} | length {len(y)/16000-len(s)/16000:+.2f}s | melody {np.corrcoef(A,B)[0,1]:.2f} | pitch {2**np.median(A):.0f} Hz, range {12*np.std(A):.1f} (yours {12*np.std(B):.1f}) | peak {abs(y).max():.2f}",flush=True)
