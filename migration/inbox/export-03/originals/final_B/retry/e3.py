from ed import sub
sub("skill/scripts/figure_ref.py",[
 ('else: clear(150, 230, 0, 36); clear(207, 305, 0, 56)','else: clear(0, W, 0, 74)'),
 ('elif self.name == "TEEN": clear(0, W, 0, 9); clear(90, 156, 0, 62)','elif self.name == "TEEN": clear(0, W, 0, 64)'),
 ('        if n == "GRANDMA":\n            self._glasses(cx, cz, w)','''        if n in ("GIRL", "TEEN"):   # clean modelled brows (the printed ones carry scraps of painted hair)
            ink = tmat("brow_ink", hexc("#1A1512"), "print"); k_ = w / {"GIRL": 496.0, "TEEN": 480.0}[n]; W_ = w / k_
            self.browobj = []
            for sx, bx, by in ((-1, 45, 21), (1, 204, 21)) if n == "TEEN" else ((-1, 158, 50), (1, 354, 50)):
                if n == "TEEN": o_ = rbox(f"{n}_brow{sx}", (84 * k_, 0.012, 17 * k_), (cx + (bx - W_ / 2) * k_, -0.006, cz + h / 2 - by * k_), ink, self.face, 0.005, rot=(0, math.radians(-4 * sx), 0))
                else: o_ = arc_ribbon(f"{n}_brow{sx}", 0.17, 58, 122, 0.03, ink, self.face, (cx + (bx - W_ / 2) * k_, -0.006, cz + h / 2 - by * k_ - 0.17))
        if n == "GRANDMA":
            self._glasses(cx, cz, w)''')])
sub("skill/scripts/hair_locks.py",[('"#ECEDEF", "#7C7E84"','"#D3D5D9", "#6A6C72"'),
 ('def _obj(name, V, F, mat, parent):','def _obj(name, V, F, mat, parent, fuse=0):'),
 ('E._link(o, parent); return o\n\n\ndef grandpa','''E._link(o, parent)
    if fuse:   # melt overlapping locks into one sculpted mass with soft creases
        r = o.modifiers.new("fuse", "REMESH"); r.mode = "VOXEL"; r.voxel_size = 0.016; r.use_smooth_shade = True
        s = o.modifiers.new("soft", "SMOOTH"); s.factor = 0.6; s.iterations = fuse
    return o


def grandpa'''),
 ('_obj(f"{n}_hairLocks", V, F, m, hp)','_obj(f"{n}_hairLocks", V, F, m, hp, {"GRANDMA": 5, "GRANDPA": 3}.get(n, 2))'),
 ('(s * 0.55, -0.34, 0.8), (s * 0.535, -0.31, 0.6)], 0.075, 0.045','(s * 0.535, -0.32, 0.8), (s * 0.52, -0.28, 0.62)], 0.07, 0.035'),
 ('0.58, (1.06, 0.92, 0.62)), (0, 0.32','0.58, (1.06, 0.92, 0.62)), (0, -0.16, 1.24, 0.36, (1.35, 0.85, 0.52)), (0, 0.32'),
 ('0.55, (1.02, 0.95, 0.46)), (0, 0.31','0.55, (1.02, 0.95, 0.46)), (0, -0.14, 1.17, 0.36, (1.35, 0.85, 0.42)), (0, 0.31'),
 ('0.54, (1.0, 0.94, 0.46)), (0, 0.30','0.54, (1.0, 0.94, 0.46)), (-0.04, -0.14, 1.17, 0.36, (1.3, 0.85, 0.46)), (0, 0.30')])
sub("skill/scripts/room.py",[('cyl(name+"_leg", 0.16, loc[2], (0, 0, loc[2]/2)','cyl(name+"_leg", 0.16, loc[2]-.1, (0, 0, loc[2]/2-.05)'),
 ('"#8A1C14", .6, noise=1, nscale=(1, 1, 1), dark="#74150F"','"#6E1610", .65, noise=1, nscale=(1, 1, 1), dark="#5C110C"'),('(.36 if k % 3 else .2','(.385 if k % 3 else .24'),
 ('pm("paper", "#D8301A", 0.6)','pm("paper", "#8E1A0C", 0.7)'),('for k in range(64):\n        a = 2*math.pi*k/64','for k in range(44):\n        a = 2*math.pi*k/44'),
 ('.default_value = .42','.default_value = .32'),('[(0.17*r, 1.40*r), (0.21*r, 1.47*r), (0.16*r, 1.53*r), (0.02*r, 1.47*r)]','[(0.21*r, 1.33*r), (0.26*r, 1.40*r), (0.20*r, 1.45*r), (0.02*r, 1.38*r)]')])
sub("frames.py",[('"BEAUTY", "1.5"','"BEAUTY", "1.2"'),('expr="smirk"','expr="smile"'),('L=(-1.75, -1.15, 2.2), Rr=(-.35, -.85, 2.2)','L=(-1.75, -1.1, 2.12), Rr=(-.35, -.95, 2.1)')])
