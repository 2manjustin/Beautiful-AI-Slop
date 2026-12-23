import sys,os,importlib.util
s=importlib.util.spec_from_file_location('ls',os.path.join(os.path.dirname(os.path.abspath(__file__)),'local_studio.py')); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
import time; p=m.server(); n=lambda c,**i:{'class_type':c,'inputs':i}
try:
    i=m.get('/prompt',{'prompt':{'av':n('LTXVAudioVAELoader',ckpt_name=m.AV),'e':n('LTXVEmptyLatentAudio',frames_number=25,frame_rate=24,batch_size=1,audio_vae=['av',0]),'d':n('LTXVAudioVAEDecode',samples=['e',0],audio_vae=['av',0]),'s':n('PreviewAudio',audio=['d',0])}})['prompt_id']
    for _ in range(40):
        time.sleep(1); h=m.get('/history/'+i).get(i)
        if h: print('SOUND',h['status']['status_str'],[x[1].get('exception_message') for x in h['status']['messages'] if x[0]=='execution_error']); break
finally:
    if p: p.terminate()
