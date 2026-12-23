p="c8m.py"; s=open(p,encoding="utf-8").read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('en("C1X", -.95)','en("C1X", -1.12)'); r('en("C1R", 27)','en("C1R", 29)'); r('en("KX", 3.10)','en("KX", 3.22)')
i=s.index("for n, r_ in R.items():\n    for k, o in ST.items():"); j=s.index("for a in bpy.data.actions:")
s=s[:i]+'''# one face per figure that is always there, its picture changes per frame (from n3/c3m.py: a face switched on in a moving frame has no past for the motion blur and turns pale)
import shutil; SQ = f"{H0}/work/{os.path.basename(sys.argv[1])[:-6]}_faces"; shutil.rmtree(SQ, ignore_errors=True)
def pn(o): return next(nd for nd in o.data.materials[0].node_tree.nodes if nd.type == "TEX_IMAGE")
for n, r_ in R.items():
    d_ = f"{SQ}/{n}"; os.makedirs(d_)
    for i in range(1, N + 1): shutil.copyfile(bpy.path.abspath(pn(ST[r_[i]]).image.filepath), f"{d_}/face_{i:04d}.png")
    one = ST[r_[1]]; [bpy.data.objects.remove(o, do_unlink=True) for k, o in ST.items() if k[0] == n and o is not one]; one.hide_render = one.hide_viewport = False; im = bpy.data.images.load(f"{d_}/face_0001.png", check_existing=False); im.name = f"faceseq_{n}"; im.source = "SEQUENCE"; nd = pn(one); nd.image = im; u_ = nd.image_user; u_.frame_duration = N; u_.frame_start = 1; u_.frame_offset = 0; u_.use_auto_refresh = True; u_.use_cyclic = False
'''+s[j:]
compile(s,p,"exec"); open(p,"w",encoding="utf-8").write(s)
