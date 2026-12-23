# usage: vc.py  -> character voices from the user's acting, same timing; no shaping of pitch before
import sys,time,torch,torchaudio as ta,soundfile as sf,os,glob
torch.set_num_threads(4)
from chatterbox.vc import ChatterboxVC
M=os.path.expanduser('~/.cache/brick-sitcom/chatterbox/model');m=ChatterboxVC.from_local(M,'cpu')
def go(src,ref,out,seed=0):
    torch.manual_seed(seed);t=time.time();w=m.generate(src,target_voice_path=ref);sf.write(out,w.squeeze().cpu().numpy(),m.sr)
    print(out,'%.2f s in, %.2f s out, took %.0f s'%(sf.info(src).duration,w.shape[-1]/m.sr,time.time()-t),flush=True)
for j in sys.argv[1:]: go(*j.split(','))
