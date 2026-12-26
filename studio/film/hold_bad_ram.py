"""finds memory pages that flip bits, keeps them locked in this process so nobody else gets them, frees the rest; ends when the file 'stop_hold' appears"""
import ctypes as C,numpy as np,time,os,sys
k=C.WinDLL('kernel32',use_last_error=True);k.VirtualAlloc.restype=C.c_void_p;k.VirtualAlloc.argtypes=[C.c_void_p,C.c_size_t,C.c_ulong,C.c_ulong]
k.VirtualFree.argtypes=[C.c_void_p,C.c_size_t,C.c_ulong];k.VirtualLock.argtypes=[C.c_void_p,C.c_size_t]
class M(C.Structure): _fields_=[('l',C.c_ulong),('load',C.c_ulong)]+[(x,C.c_ulonglong) for x in('tp','ap','tpf','apf','tv','av','ax')]
def free():
    m=M();m.l=C.sizeof(M);k.GlobalMemoryStatusEx(C.byref(m));return min(m.ap,m.apf)/2**30
B=128*2**20;held=[];stop=os.path.join(os.path.dirname(os.path.abspath(__file__)),'stop_hold');P=lambda *a:print(time.strftime('%T'),*a,flush=True)
def search(sec,keep):
    A=[];t=time.time();bad=set()
    while free()>keep:
        p=k.VirtualAlloc(None,B,0x3000,4)
        if not p: break
        a=np.ctypeslib.as_array((C.c_uint64*(B//8)).from_address(p));a[:]=0;A.append((p,a))
    P('testing GB',len(A)*B/2**30);r=0;pat=[0x5555555555555555,0xAAAAAAAAAAAAAAAA,0,0xFFFFFFFFFFFFFFFF]
    while time.time()-t<sec:
        v=np.uint64(pat[r%4])
        for p,a in A: a[:]=v
        for p,a in A:
            for i in np.flatnonzero(a!=v): bad.add((p,int(i)*8//4096));P('bad bit',hex(int(a[i]^v)),'round',r)
        r+=1
    for p,a in A:
        G=sorted(g for q,g in bad if q==p)
        if not G: k.VirtualFree(p,0,0x8000);continue
        for g in G:
            if k.VirtualLock(p+g*4096,4096): held.append(p+g*4096)
            else: P('lock failed',C.get_last_error())
        for g in range(B//4096):
            if g not in G: k.VirtualFree(p+g*4096,4096,0x4000)
    P('rounds',r,'pages held',len(held));return len(bad)
for n in range(6):
    if search(40,4.5): break
    P('not found, it is in use somewhere else; again in 20 s');time.sleep(20)
P('HOLDING' if held else 'NOT FOUND')
while held and not os.path.exists(stop): time.sleep(2)
