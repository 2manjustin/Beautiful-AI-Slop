"""mac_frames.py IN.blend DIR N : one packed file per frame for still_mac.sh, at most 4 waiting at a time (mac_clip.sh deletes them after use)"""
import sys, os, time, glob, runpy
b, d, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(d, exist_ok=True); out = os.path.join(os.path.dirname(d), "raw_mac")
for f in range(1, n + 1):
    if os.path.exists(f"{out}/{f:05d}.png"):
        if os.path.exists(f"{d}/f{f:05d}.blend"): os.remove(f"{d}/f{f:05d}.blend")      # left over from a stopped run
        continue
    while len(glob.glob(d + "/f*.blend")) >= 4: time.sleep(2)
    sys.argv = ["mac_frame.py", b, str(f), f"{d}/tmp.blend"]; runpy.run_path("mac_frame.py", run_name="__main__"); os.replace(f"{d}/tmp.blend", f"{d}/f{f:05d}.blend")
print("MACFRAMES-END")
