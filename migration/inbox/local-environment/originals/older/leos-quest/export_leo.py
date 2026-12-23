"""Save Leo on his own, in a neutral pose, as leo_character.blend (+ a preview render).
Run after scene3d.py in the same Blender session:

  blender -b --factory-startup --python scene3d.py --python export_leo.py
"""
import bpy, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
O = bpy.data.objects

leo = O["Leo"]
tgtR, tgtL = O["armR_target"], O["armL_target"]
keep = {leo, tgtR, tgtL, *leo.children_recursive}

# 1. strip the Part 1 animation; neutral pose
for o in keep:
    o.animation_data_clear()
    if getattr(o, "data", None) is not None and hasattr(o.data, "animation_data_clear"):
        o.data.animation_data_clear()
scene.timeline_markers.clear()
leo.location = (0, 0, 0); leo.rotation_euler = (0, 0, 0)
O["head"].location = (0, 0, 2.08); O["head"].rotation_euler = (0, 0, 0)
for tgt, x in ((tgtR, 0.8), (tgtL, -0.8)):            # arm targets ride with Leo
    tgt.parent = leo; tgt.location = (x, 0.0, 0.55); tgt.empty_display_size = 0.15
for i in (-1, 1):
    O[f"eye{i}"].scale = (0.055, 0.03, 0.085)
    b = O[f"brow{i}"]; b.rotation_euler = (0, math.radians(5 * i), 0); b.location.z = 0.6

# 2. default expression: smile, normal eyes; alternates hidden but kept
def show(o, on):
    o.hide_render = not on; o.hide_viewport = not on
    for ch in o.children: show(ch, on)
for name, on in [("m_smile", True), ("m_det", False), ("m_neu", False), ("m_shock", False),
                 ("eye-1", True), ("eye1", True), ("eyeS-1", False), ("eyeS1", False),
                 ("sweat", False), ("tape_roll", False)]:
    show(O[name], on)

# 3. remove everything else, put Leo in his own collection
for o in list(O):
    if o not in keep: O.remove(o, do_unlink=True)
coll = bpy.data.collections.new("Leo_Character"); scene.collection.children.link(coll)
for o in keep:
    for c in list(o.users_collection): c.objects.unlink(o)
    coll.objects.link(o)
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)

# 4. notes inside the file
txt = bpy.data.texts.new("LEO_README")
txt.write("""LEO - blocky toy character (Leo's Quest)
Root empty: 'Leo' (move/rotate the whole character). Height ~2.9 units, feet at z=0, faces -Y.
Head: rotate empty 'head' (Z = turn, X = nod).
Arms: each arm aims at its target empty ('armR_target', 'armL_target') via a Damped Track
  constraint. Move the targets to pose the arms (they are parented to Leo).
Expressions (toggle visibility, both viewport + render, children follow):
  mouths  m_smile (default) | m_det (smirk) | m_neu (neutral) | m_shock (open + tongue)
  eyes    eye-1/eye1 (normal, default) | eyeS-1/eyeS1 (shocked, with pupils)
  brows   brow-1/brow1: rotate Y to change mood (inner end down = determined)
  extras  sweat (drop), tape_roll (in left hand)
Blink: scale eye-1/eye1 Z from 0.085 down to 0.01.
Materials are plain Principled BSDF (toy plastic); no external textures needed.
""")

# 5. preview camera + light (separate collection so they are easy to delete)
prev = bpy.data.collections.new("Preview"); scene.collection.children.link(prev)
cd = bpy.data.cameras.new("preview_cam"); cd.lens = 50
cam = bpy.data.objects.new("preview_cam", cd); prev.objects.link(cam)
cam.location = (2.6, -6.2, 2.4)
aim = bpy.data.objects.new("preview_aim", None); prev.objects.link(aim); aim.location = (0, 0, 1.55)
c = cam.constraints.new("TRACK_TO"); c.target = aim; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
for name, loc, e, col in [("preview_key", (-3, -4, 4), 900, (1, .92, .82)), ("preview_rim", (2, 3, 4), 500, (1, .7, .45))]:
    L = bpy.data.lights.new(name, "AREA"); L.energy = e; L.size = 3; L.color = col
    lo = bpy.data.objects.new(name, L); prev.objects.link(lo); lo.location = loc
    lc = lo.constraints.new("TRACK_TO"); lc.target = aim; lc.track_axis = "TRACK_NEGATIVE_Z"; lc.up_axis = "UP_Y"
scene.camera = cam
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.05, 0.035, 0.03, 1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
scene.frame_set(1)
r = scene.render
r.resolution_x = r.resolution_y = 1080; r.use_motion_blur = False
scene.eevee.taa_render_samples = 48

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "leo_character.blend"), compress=True)
r.filepath = os.path.join(HERE, "leo_preview.png")
bpy.ops.render.render(write_still=True)
print("EXPORT OK", len(coll.objects), "objects", flush=True)
