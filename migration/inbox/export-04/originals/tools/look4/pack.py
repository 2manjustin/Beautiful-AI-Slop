import os, sys, time, zipfile, concurrent.futures as cf
R="C:/Users/justi/AppData/Local/Temp/claude/s/005653541762/scratchpad"; O="C:/Users/justi/OneDrive/Desktop/AI slop for claude/project_backup"; os.makedirs(O,exist_ok=True)
SKIP={"__pycache__",".git","snapD","snapE"}; SEQ=("shots","frames")          # rendered frame sequences are not kept
G={"look_designs_1_people_B_D_E.zip":["swarm/look4/B","swarm/look4/D","swarm/look4/E"],
   "look_designs_2_hair_motion_target.zip":["swarm/look4/hair_grey","swarm/look4/hair_black","swarm/look4/M","swarm/look4/target","swarm/look4/hq","swarm/look4/check2"],
   "episode_engine.zip":["swarm/engine_v3","swarm/EP1","swarm/EP2","swarm/EP3","swarm/EP4","swarm/EP5","swarm/EP4hq","swarm/EP5hq","swarm/splice","swarm/lk2","tools"],
   "design_C_dumplings.zip":["swarm/final_B/retry"], "original_video.zip":["ref2"]}
def pack(n):
    t=time.time(); c=sz=0; tmp=f"{O}/{n}.tmp"
    with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        def add(p):
            nonlocal c,sz
            if n=="episode_engine.zip" and os.path.getsize(p)>30e6: print("skip big",p); return
            ext=p.lower().rsplit(".",1)[-1]; z.write(p,os.path.relpath(p,R),zipfile.ZIP_STORED if ext in("png","jpg","mp4","npz","zip") else None); c+=1; sz+=os.path.getsize(p)
        for g in G[n]:
            for d,ds,fs in os.walk(f"{R}/{g}"):
                ds[:]=[x for x in ds if x not in SKIP and not(n=="episode_engine.zip" and x in SEQ)]
                [add(os.path.join(d,f)) for f in fs if not f.endswith((".blend",".blend1"))]
    if n.startswith("look_designs_2"):
        with zipfile.ZipFile(tmp,"a") as z: [z.write(f"{R}/swarm/look4/{f}",f"swarm/look4/{f}") for f in os.listdir(f"{R}/swarm/look4") if os.path.isfile(f"{R}/swarm/look4/{f}") and f!="gpu.lock"]
    bad=zipfile.ZipFile(tmp).testzip(); os.replace(tmp,f"{O}/{n}"); return f"{n}: {c} files, {os.path.getsize(O+'/'+n)/1e6:.0f} MB, test {'BAD '+bad if bad else 'ok'}, {time.time()-t:.0f}s"
if __name__=="__main__":
    with cf.ProcessPoolExecutor(5) as ex:
        for r in ex.map(pack,sys.argv[1:] or list(G)): print(r,flush=True)
