"""take.py NN : filmed shots from the shared folder (epNN_ID*.zip or .zip.pNN pieces) -> /tmp/eNN/film/ID/graded/0001.png ..  Reports count and size against the settings file."""
import glob, io, json, os, re, sys, zipfile
from PIL import Image
n = sys.argv[1]; P = "/mnt/project-files/"; D = json.load(open(f"/home/user/work/config/ep{n}.json")); done = []; miss = []
for s in D["shots"]:
    i, N = s["id"], s["frames"]; whole = sorted(glob.glob(f"{P}ep{n}_{i}.zip") + glob.glob(f"{P}ep{n}_{i}_*.zip"), key=os.path.getmtime); parts = sorted(glob.glob(f"{P}ep{n}_{i}*.zip.p*"))
    v2 = sorted(glob.glob(f"{P}ep{n}_{i}_v[0-9]*.zip*"))      # a shot filmed again: only its newest version counts
    if v2:
        top = max(re.search(r"_(v\d+)[._]", q)[1] for q in v2); v2 = [q for q in v2 if re.search(rf"_{top}[._]", q)]; parts = [q for q in v2 if ".zip.p" in q]; whole = [q for q in v2 if q.endswith(".zip")]; cut = [q for q in whole if re.search(r"_p\d+\.zip$", q)]
        if cut:      # one shot in several zips, each with some of the pictures: into one
            b = io.BytesIO(); w = zipfile.ZipFile(b, "w"); [w.writestr(m, zipfile.ZipFile(q).read(m)) for q in cut for m in zipfile.ZipFile(q).namelist() if not m.endswith("/")]; w.close(); t = f"/tmp/joined_{n}_{i}.zip"; open(t, "wb").write(b.getvalue()); whole = [t]
    if not whole and not parts: miss.append(i); continue
    data = open(whole[-1], "rb").read() if whole else b"".join(open(p, "rb").read() for p in parts)
    try: z = zipfile.ZipFile(io.BytesIO(data)); F = sorted(q for q in z.namelist() if re.search(r"\.(jpe?g|png)$", q, re.I)); bad = z.testzip()
    except zipfile.BadZipFile: print(i, "NOT COMPLETE YET"); miss.append(i); continue
    size = Image.open(io.BytesIO(z.read(F[0]))).size; ok = len(F) == N and size == (1080, 1920) and not bad
    print(i, len(F), "of", N, size, F[0], "ok" if ok else "FAULT")
    if not ok: miss.append(i); continue
    o = f"/tmp/e{n}/film/{i}/graded"; os.makedirs(o, exist_ok=True); [os.remove(q) for q in glob.glob(o + "/*")]
    for k, q in enumerate(F): open(f"{o}/{k + 1:04d}.png", "wb").write(z.read(q))
    done.append(i)
print(len(done), "in;", "missing:", *miss)
