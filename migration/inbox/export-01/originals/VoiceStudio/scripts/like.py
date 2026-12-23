# like.py home.wav take.wav ... -> closeness to the home voice (processor only)
import sys,os,torch,librosa,numpy as np
from safetensors.torch import load_file
from chatterbox.models.voice_encoder import VoiceEncoder
torch.set_num_threads(2)
v=VoiceEncoder();v.load_state_dict(load_file(os.path.expanduser('~/.cache/brick-sitcom/chatterbox/model/ve.safetensors')));v.eval()
def e(f):
    y=librosa.load(f,sr=16000)[0];x=v.embeds_from_wavs([y],sample_rate=16000).mean(0);return x/np.linalg.norm(x),20*np.log10(abs(y).max()),20*np.log10((y**2).mean()**.5)
h=e(sys.argv[1]);print('home level rms %.1f'%h[2])
for f in sys.argv[2:]:
    a=e(f);print('like',f,'%.2f'%float(h[0]@a[0]),'peak %.1f rms %.1f'%a[1:])
