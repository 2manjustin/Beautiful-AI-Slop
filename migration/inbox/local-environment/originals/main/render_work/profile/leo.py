import bpy
s=bpy.context.scene; s.frame_set(146)
def leo(o):
    while o:
        if o.name.startswith("TEEN"): return True
        o=o.parent
    return False
for o in s.objects:
    if o.type!='LIGHT' and not leo(o): o.visible_camera=False
r=s.render; r.film_transparent=True; r.use_compositing=False; r.use_sequencer=False
r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,300
r.use_border=r.use_crop_to_border=True
r.border_min_x,r.border_max_x=.14,.86; r.border_min_y,r.border_max_y=.31,.31+.72*1080/1920
r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'
s.cycles.samples=128; s.cycles.use_denoising=True; r.use_persistent_data=False
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
for d in p.devices: d.use=d.type=='OPTIX'
s.cycles.device='GPU'; r.filepath="D:/AI slop for claude/render_work/profile/leo_cut.png"; bpy.ops.render.render(write_still=True)
