"""three classmates with fresh fades for the phone (scr/fade1..3.png, transparent)"""
from shots import *
def go():
    for i, (o) in enumerate((dict(hair="buzz", hair_color="black", skin="brown", outfit="hoodie", color="#2F6B4B", age="teen"), dict(hair="hightop", hair_color="black", skin="dark", outfit="tshirt", color="#F0EDE6", accent="#D9483B", pattern="stripes", age="teen"), dict(hair="buzz", hair_color="brown", skin="tan", outfit="jacket", color="#5E4B9A", under="#F2E6C8", accent="#F2C94C", age="teen"))):
        s = Shot(None); PS.world((.9, .85, .8), .9); f = CK.custom(o, f"FADE{i}"); A.place(f, dict(pos=(0, 0, 0), rot=(14, -12, 8)[i], seated=False)); f.head.rotation_euler = RD(-4, (5, -5, 4)[i], 0); f.show(("smirk", "grin", "smile")[i]); A.upd(); SK.light(dict(mood="day"), (0, -7, 4.2), (0, 0, 3.8)); s.cam.location = (0, -6.4, 4.05); s.tgt.location = (0, 0, 3.72); s.cam.data.lens = 62
        q = s.sc.render; q.resolution_x, q.resolution_y, q.resolution_percentage = 700, 620, 100; q.film_transparent = True; c = s.sc.cycles; c.samples = 16; c.use_denoising = True; c.max_bounces = 3; q.image_settings.file_format = "PNG"; q.image_settings.color_mode = "RGBA"; q.filepath = HERE + f"/scr/fade{i + 1}.png"; bpy.ops.render.render(write_still=True)
go()
