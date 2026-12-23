import subprocess,zlib,os
from concurrent.futures import ThreadPoolExecutor
Z='C:/Program Files/NVIDIA Corporation/NVIDIA App/7z.exe'; R='C:/Users/justi/ComfyUI-Local'
o=subprocess.run([Z,'l','-slt','-sccUTF-8',R+'/dl/comfy.7z'],capture_output=True).stdout.decode('utf-8','replace').replace('\r','').split('----------\n',1)[1]
L=[]
for b in o.split('\n\n'):
    d=dict(x.split(' = ',1) for x in b.split('\n') if ' = ' in x)
    if d.get('CRC'): L.append((d['Path'],int(d['CRC'],16)))
def c(x):
    p,w=x; k=0
    try:
        with open('\\\\?\\'+os.path.normpath(R+'/'+p),'rb') as f:
            while b:=f.read(1<<22): k=zlib.crc32(b,k)
    except OSError: return p+' (missing)'
    return None if k==w else p
with ThreadPoolExecutor(6) as t: bad=[r for r in t.map(c,L) if r]
print(len(L),'files checked, different:',len(bad),bad[:12])
