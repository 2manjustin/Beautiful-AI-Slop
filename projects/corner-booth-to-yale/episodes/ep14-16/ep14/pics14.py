"""pictures for the screens: the classmates with their coach (coach_raw), the interviewer (alum_raw, alum_cam) and Leo as the webcam sees him (leo_cam)"""
from shots import *
def save(s, name, w, h, sm_=20): s.at(0); q = s.sc.render; q.resolution_x, q.resolution_y, q.resolution_percentage = w, h, 100; c = s.sc.cycles; c.samples = sm_; c.use_denoising = True; c.max_bounces = 3; q.image_settings.file_format = "PNG"; q.filepath = SCR % name; bpy.ops.render.render(write_still=True)
for n in sys.argv[1:]:
    if n == "alum": s = Shot(None); study(s); f = alum(s); s.face(f, -9, "smile"); s.camk(0, (0, -6.6, 3.75), (0, 0, 3.55), 42); save(s, "alum_raw", 1040, 610); s.camk(0, *UI); s.C = s.C[1:]; save(s, "alum_cam", 300, 390)
    if n == "leo": s = Shot("room"); e2(s); [setattr(o, "hide_render", True) for o in bpy.data.objects if o.name.startswith("ui")]; save(s, "leo_cam", 300, 390)
    if n == "coach":
        s = Shot(None); study(s); S14 = dict(outfit="suit", under="#F4F2EC")
        for i, (who, x, y, rot, mood, col, tie) in enumerate((("nina", -1.15, -1.0, 6, "huge_grin", "#22376E", "#C99A3C"), ("student", 1.15, -1.0, -6, "smile", "#3A3D48", "#8E2430"), ("professor", 0, .9, 0, "grin", None, None))):
            f = CK.make(who, dict(S14, color=col, tie=tie, hat=None) if col else None, "CO%d" % i); A.place(f, dict(pos=(x, y, .1 if i < 2 else 1.0), rot=rot, seated=False)); f.head.rotation_euler = RD(-3, 0, (6, -6, 0)[i]); A.upd()
            [hand(f, q, loc(f, k * .5, -1.0, 2.4), (-k * .7, -.3, .3)) for q, k in (("R", 1), ("L", -1))]; s.pose(f, 0); s.face(f, -9, mood)
        s.camk(0, (0, -9.6, 3.9), (0, 0, 3.75), 44); save(s, "coach_raw", 410, 850)
