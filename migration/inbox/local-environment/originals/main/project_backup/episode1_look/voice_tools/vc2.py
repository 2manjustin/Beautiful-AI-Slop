# vc2.py src,ref,out,steps,slow ...   slow>1: feed the line slowed down (more detail per sound), then restore the exact timing. Keeps the AI marker.
import sys,time,torch,soundfile as sf,os,subprocess,functools
torch.set_num_threads(3)
from chatterbox.vc import ChatterboxVC
m=ChatterboxVC.from_local(os.path.expanduser('~/.cache/brick-sitcom/chatterbox/model'),'cpu');inf=m.s3gen.inference
for j in sys.argv[1:]:
    s,r,o,n,k=j.split(',');k=float(k);t=time.time();os.makedirs(os.path.dirname(o),exist_ok=True);torch.manual_seed(0);src=s
    if k!=1: src=o[:-4]+'_in.wav.tmp.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',s,'-af',f'rubberband=tempo={1/k}',src],check=True)
    m.s3gen.inference=functools.partial(inf,n_cfm_timesteps=int(n));w=m.generate(src,target_voice_path=r).squeeze().cpu().numpy()
    if k!=1:
        sf.write(o+'.t.wav',w,m.sr);subprocess.run(['ffmpeg','-v','error','-y','-i',o+'.t.wav','-af',f'rubberband=tempo={k}',o],check=True);os.remove(src);os.remove(o+'.t.wav')
    else: sf.write(o,w,m.sr)
    print(o,'%.2f in %.2f out took %.0f s'%(sf.info(s).duration,sf.info(o).duration,time.time()-t),flush=True)
print('DONE')
