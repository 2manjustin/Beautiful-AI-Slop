"""the landlord's face for the caller picture: python3 portrait.py -> scr/face_red.png, scr/face_pale.png (600x600)"""
import os; from shots import *
for who, mood, vis, n in (("landlord", "shouting", "AH", "red"), ("landlord_pale", "uhoh", None, "pale")):
    s = Shot("office"); f = landlord(who); A.place(f, dict(pos=(0, 1.0, 0), rot=6, seated=False)); s.pose(f, 0); s.face(f, -9, mood, vis); eye = (.2, -6, 4.1); s.light(eye, (0, 1, 3.6)); h = f.head.matrix_world.translation; s.camk(0, (.3, -4, h.z + .55), (0, 1, h.z + .48), 75); s.at(0)
    r = s.sc.render; s.sc.cycles.samples = 24; s.sc.cycles.use_denoising = True; r.resolution_x = r.resolution_y = 600; r.resolution_percentage = 100; r.filepath = f"{HERE}/scr/face_{n}.png"; r.image_settings.file_format = "PNG"; bpy.ops.render.render(write_still=True)
