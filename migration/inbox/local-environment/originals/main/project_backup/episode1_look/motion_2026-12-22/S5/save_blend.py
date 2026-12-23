"""build a shot and save it as blend/<shot>.blend (no render)"""
import shots as S, sys, os, bpy, time
for nm in sys.argv[1].split(","):
    t=time.time(); cam,tgt=S.E.reset_scene((1920,1080),engine="CYCLES",samples=12); S.FS.reset(); sc=bpy.context.scene
    sc.view_settings.view_transform="Khronos PBR Neutral"; sc.view_settings.exposure=0; cy=sc.cycles
    cy.max_bounces=5; cy.diffuse_bounces=3; cy.glossy_bounces=2; cy.transparent_max_bounces=6; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.denoiser="OPENIMAGEDENOISE"; cy.sample_clamp_indirect=4
    getattr(S,nm)(cam,tgt); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(S.H,"blend",nm+".blend"),compress=False)
    dg=bpy.context.evaluated_depsgraph_get(); c={}
    for o in sc.objects:
        if o.type=="MESH":
            e=o.evaluated_get(dg); n=len(e.data.polygons); c[o.name]=n
    print(nm,"build %.0fs"%(time.time()-t),"objs",len(sc.objects),"polys",sum(c.values()),"lights",sum(o.type=="LIGHT" for o in sc.objects),"heaviest",sorted(c.items(),key=lambda x:-x[1])[:12],flush=True)
