"""Starts ComfyUI, checks every node and setting in my graph exists, then stops it. No models needed."""
import sys,time; sys.argv=['x','none']; import importlib.util,os
s=importlib.util.spec_from_file_location('ls',os.path.join(os.path.dirname(os.path.abspath(__file__)),'local_studio.py')); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
t=time.time(); p=m.server(); print('started in',round(time.time()-t),'s'); bad=0
try:
    I=m.get('/object_info',t=60)
    for k,n in m.graph('a.png','hi',25,1,'x').items():
        c=n['class_type']
        if c not in I: print('NO NODE',c); bad=1; continue
        d=I[c]['input']; al={**d.get('required',{}),**d.get('optional',{})}
        for q in d.get('required',{}):
            if q not in n['inputs']: print(c,'needs',q,str(d['required'][q])[:200]); bad=1
        for q,v in n['inputs'].items():
            if q not in al: print(c,'does not know',q,list(al)); bad=1
            elif isinstance(al[q][0],list) and not isinstance(v,list) and v not in al[q][0]: print(c,q,'=',v,'not in',al[q][0][:12])
finally:
    if p: p.terminate()
print('PREFLIGHT','FAILED' if bad else 'OK')
