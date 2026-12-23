import bpy,sys,collections,json
for c,code in zip(sys.argv[1::2],sys.argv[2::2]):
    bpy.ops.wm.open_mainfile(filepath=f"scenes/{c}/{code}.blend"); sc=bpy.context.scene
    print("=====",c,sc.render.engine,sc.view_settings.view_transform,sc.frame_start,sc.frame_end)
    cy=sc.cycles; print({k:getattr(cy,k) for k in "max_bounces diffuse_bounces glossy_bounces transmission_bounces transparent_max_bounces volume_bounces use_adaptive_sampling adaptive_threshold samples sample_clamp_indirect sample_clamp_direct use_light_tree caustics_reflective denoiser".split()})
    sc.frame_set(sc.frame_end//2); cam=sc.camera; print("CAM",cam.name,[round(x,2) for x in cam.matrix_world.translation],cam.data.lens,cam.data.sensor_width,cam.data.dof.aperture_fstop,cam.data.dof.focus_distance,cam.data.dof.focus_object, "dir",[round(-x,2) for x in cam.matrix_world.to_3x3().col[2]])
    for o in sc.objects:
        if o.type=="LIGHT": print("LIGHT",o.name,o.data.type,round(o.data.energy,1),[round(x,2) for x in o.data.color],[round(x,2) for x in o.matrix_world.translation],"hide" if o.hide_render else "",getattr(o.data,"size",""),"parent",o.parent and o.parent.name)
    bg=sc.world.node_tree.nodes["Background"]; print("WORLD",list(bg.inputs[0].default_value),bg.inputs[1].default_value)
    mats=collections.defaultdict(list)
    for o in sc.objects:
        if o.type=="MESH" and not o.hide_render:
            for s in o.material_slots:
                if s.material: mats[s.material.name].append(o.name)
    for m,os_ in sorted(mats.items()):
        n=next((n for n in bpy.data.materials[m].node_tree.nodes if n.type=="BSDF_PRINCIPLED"),None)
        g=(lambda k: round(n.inputs[k].default_value,2)) if n else None
        print("MAT",m,len(os_),os_[:3], (("r",g("Roughness")),("coat",g("Coat Weight")),("sss",g("Subsurface Weight")),("em",g("Emission Strength")),("col","tex" if n.inputs["Base Color"].links else [round(x,2) for x in n.inputs["Base Color"].default_value[:3]])) if n else "")
    roots=[o.name for o in sc.objects if not o.parent]; print("ROOTS",len(sc.objects),roots)
