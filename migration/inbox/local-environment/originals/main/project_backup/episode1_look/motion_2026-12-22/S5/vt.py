import bpy,numpy as np,layers as L,os
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__))
for nm in ("F1","F2"):
    bpy.ops.wm.open_mainfile(filepath=f"{H}/blend/{nm}.blend"); sc=bpy.context.scene; sc.render.dither_intensity=0
    s=sc.render.image_settings; s.file_format="PNG"; s.color_mode="RGB"; s.color_depth="8"
    im=bpy.data.images.load(f"{H}/prof/{nm}_full.exr"); im.save_render(f"{H}/prof/vt.png",scene=sc)
    b=np.asarray(Image.open(f"{H}/prof/vt.png").convert("RGB")).astype(np.float32); lin=L.load(f"{H}/prof/{nm}_full.exr")[...,:3]; a=L.view(lin); d=np.abs(a-b)
    print(nm,"same picture, mine vs Blender: mean %.3f p99 %.2f max %.1f"%(d.mean(),np.percentile(d,99),d.max()),"exposure",sc.view_settings.exposure,"gamma",sc.view_settings.gamma,"vt",sc.view_settings.view_transform)
    y,x=np.unravel_index(d.max(-1).argmax(),d.shape[:2]); print("  worst px linear",lin[y,x],"mine",a[y,x],"blender",b[y,x])
    ref=np.asarray(Image.open(f"{H}/prof/q_{nm}_ref_7.png").convert("RGB")).astype(np.float32); s1=np.asarray(Image.open(f"{H}/prof/q_{nm}_s12_1.png").convert("RGB")).astype(np.float32)
    print("  err vs reference: this render %.2f, earlier 12-sample render %.2f"%(np.abs(a-ref).mean(),np.abs(s1-ref).mean()))
