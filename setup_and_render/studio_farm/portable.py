"""make_portable(blend, out_dir, name): one self-contained shot. Single images are packed; image sequences (talking faces) go beside the file with relative paths."""
import bpy,os,re,shutil,sys
def make_portable(src,out,name):
    bpy.ops.wm.open_mainfile(filepath=src); os.makedirs(out,exist_ok=True); n=0
    for im in bpy.data.images:
        if im.source!="SEQUENCE": continue
        f=bpy.path.abspath(im.filepath); d=os.path.dirname(f); m=re.match(r"(.*?)(\d+)(\.\w+)$",os.path.basename(f)); sub=f"{name}_seq/"+re.sub(r"\W+","_",im.name); os.makedirs(f"{out}/{sub}",exist_ok=True); k=[x for x in os.listdir(d) if re.fullmatch(re.escape(m[1])+r"\d+"+re.escape(m[3]),x)]
        assert k,("no frames",f)
        for x in k: shutil.copyfile(f"{d}/{x}",f"{out}/{sub}/{x}"); n+=1
        im["seq"]=f"{sub}/{os.path.basename(f)}"
    bpy.ops.file.pack_all(); p=f"{out}/{name}.blend"; bpy.ops.wm.save_as_mainfile(filepath=p,compress=True)
    for im in bpy.data.images:
        if im.source=="SEQUENCE": im.filepath="//"+im["seq"]
    bad=[i.name for i in bpy.data.images if i.source in("FILE","MOVIE","TILED") and not i.packed_file]+[l.filepath for l in bpy.data.libraries]
    assert not bad,("not portable",bad); bpy.ops.wm.save_mainfile(compress=True); print("KIT portable",name,"sequence images:",n)
def missing():
    """names of pictures this computer cannot open (would render magenta)"""
    r=[]
    for i in bpy.data.images:
        if i.source=="SEQUENCE":
            if not os.path.isfile(bpy.path.abspath(i.filepath)): r.append(i.name)
        elif i.source=="FILE" and not i.packed_file and not os.path.isfile(bpy.path.abspath(i.filepath)): r.append(i.name)
    return r
if __name__=="__main__": make_portable(*sys.argv[1:4])
