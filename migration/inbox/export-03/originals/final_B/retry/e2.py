from ed import sub
sub("skill/scripts/figure_ref.py",[
 ('SKINFIX = {"GRANDMA": "#EFBF9C"}','SKINFIX = {k: "#F3BC94" for k in ("GRANDMA", "GRANDPA", "TEEN", "MOM", "GIRL", "MR_WU", "CHEF")}'),
 ('        px[..., 3][mask] = 0.0\n        if self.name == "GRANDMA":','        px[..., 3][mask] = 0.0\n        px[row_(hy1 - 1):r1, c0:c1, 3] = 0.0   # design C: one clean peach skin tone on the whole head\n        if False:'),
 ('        if self.skin_tint:\n            hm_["tintc"] = self.skin_tint\n',''),
 ('                if n == "GRANDMA":\n                    self._mirror_brow(dm)','                if n in ("GRANDMA", "TEEN", "GIRL", "MOM"):\n                    self._mirror_brow(dm)'),
 ('        a, b = H - 104, H; h = W // 2\n        px[a:b, :h] = px[a:b, W - h:][:, ::-1]\n','''        def clear(x0, x1, y0, y1): px[H - y1:H - y0, x0:x1, 3] = 0.0
        def mirror(cx_, y1):   # right-hand brow -> left
            for x in range(0, int(cx_)):
                q = int(2 * cx_ - x)
                px[H - y1:H, x] = px[H - y1:H, q] if q < W else 0.0
        if self.name == "GRANDMA": mirror(W / 2, 104)
        elif self.name == "MOM": mirror(222, 50)
        elif self.name == "TEEN": clear(0, W, 0, 9); clear(90, 156, 0, 62)
        else: clear(150, 230, 0, 36); clear(207, 305, 0, 56)
'''),
 ('        if n == "GRANDMA":\n            self._glasses(cx, cz, w)','''        if n in ("GRANDMA", "GRANDPA"):   # soft forehead wrinkles
            wm_ = tmat(f"{n}_wr", hexc("#D79A72"), "print")
            for q, (ww, zz) in enumerate(((0.21, 0.0), (0.17, 0.055))):
                arc_ribbon(f"{n}_wr{q}", ww * 2.4, 67, 113, 0.012, wm_, self.face, (cx, -0.006, cz + h * (0.52 if n == "GRANDPA" else 0.50) + zz - ww * 2.4))
        if n == "GRANDMA":
            self._glasses(cx, cz, w)'''),
 ('hexc("#85827C"), "plastic"); y','hexc("#A5A29B"), "plastic"); y')])
sub("skill/scripts/hair_locks.py",[('"#BCBEC2", "#53555B", rough=0.45, coat=0.15','"#ECEDEF", "#7C7E84", rough=0.5, coat=0.05'),('"#85888F", "#33353A", rough=0.36, coat=0.35','"#A4A8AF", "#4A4D53", rough=0.42, coat=0.2'),
 ('r * 0.62, 0.075, groove=0.12','r * 0.85, 0.095, groove=0.16'),('"#1D1D20", "#08080A", rough=0.42, coat=0.12','"#161619", "#060607", rough=0.5, coat=0.05'),
 ('"#202023", "#08080A", rough=0.5, coat=0.06','"#18191C", "#060607", rough=0.55, coat=0.0'),
 ('rng.uniform(0.185, 0.21), (1.0, 1.1, 0.8)','rng.uniform(0.205, 0.235), (1.0, 1.15, 0.8)'),('HA.meta(f"{n}_hairTop", hp, m, B, resolution=0.012, smooth=2)','HA.meta(f"{n}_hairTop", hp, m, B, resolution=0.014, smooth=7)')])
sub("skill/scripts/room.py",[('b.inputs["Emission Strength"].default_value = 0.95','b.inputs["Emission Strength"].default_value = 0.62'),('hexc("#FFB060")','hexc("#FFA04A")'),
 ('CE, Y = 8.0, 12.0','CE, Y = 7.2, 12.0'),('"#D9A06A", 0.85, noise=1, nscale=(.5, .5, .5), dark="#CE935D"','"#D8A47C", 0.85, noise=1, nscale=(.5, .5, .5), dark="#CD9870"'),
 ('0.38, 0.25, noise=1, nscale=(1, 14, 14), dark="#BC8E60")','0.38, 0.25)'),
 ('(-2.75, .9, 5.75, .72)','(-2.75, .9, 5.35, .72)'),('(X+x, y, z, r, S, "kitchen", CE)','(X+x, y, z, r, S, "kitchen", CE)') if False else ('(1.0, 1.6, 5.75, .72)','(1.0, 1.6, 5.55, .72)'),
 ('q*(1-0.16*max(0, z/top-0.35)**0.8*(1-abs(math.sin(6.5*a+seed+2.2*z/top))**0.7))','q*(1-0.30*max(0, z/top-0.22)**0.8*(1-abs(math.sin(7*a+seed+1.6*z/top))**0.8))'),
 ('prof = [(p[0]*(1-0.30*(k/30)**5), p[1]) for k, p in enumerate(prof)]','prof = [(p[0]*(1-0.42*(k/30)**2.2), p[1]) for k, p in enumerate(prof)]'),
 ('pm("counterb", "#A3683C", 0.5, .1)','pm("counterb", "#5A3220", 0.5, .1)'),('w.inputs[0].default_value = (.95, .66, .46, 1); w.inputs[1].default_value = .34','w.inputs[0].default_value = (.95, .74, .58, 1); w.inputs[1].default_value = .42'),('1.9, (1, .90, .80), 28','2.2, (1, .92, .84), 28')])
s=open("frames.py").read(); i,j=s.index("def F1()"),s.index("def chars()")
s=s[:i]+'''def F1():
    R.set_zone(S, "booth", "straight"); S["pennant"].location = (.42, 2.6, 4.15)
    pose("GRANDPA", -1.6, .1, 40, head=(0, 0, 20), expr="smile", L=(-1.75, -1.15, 2.2), Rr=(-.35, -.85, 2.2), dL=(.45, -1, -.25), dR=(.6, -1, -.25))
    pose("TEEN", 2.35, .1, -30, z=-.28, sit=False, head=(4, 0, -12), expr="smirk", L=(1.35, -.85, 3.22), Rr=(1.85, -.95, 3.22), dL=(.5, -.6, -.6), dR=(-.5, -.4, -.7))
    c = Vector((1.55, -1.25, 2.62)); k = .74
    props.append(R.table("t1", 4.6, 2.6, (.6, -1.9, 2.0), "#BD875A")); props.append(R.cup("c1", (.42, -1.45, 2.0), .27)); props.append(R.teapot("tp1", c, -22, k))
    e = c + Matrix.Rotation(rad(-22), 3, "Y") @ Vector((-1.2, 0, .3))*k
    props.append(R.tube("stream", [e, e+Vector((-.10, -.04, -.06)), Vector((.46, -1.45, 2.4))], [.04, .045, .04], R.pm("teaS", "#8A4518", .08, .6)))
    shoot("F1", (.05, -7.4, 2.75), (.05, 0, 3.3), 39, 7.2)


def F2():
    X = R.KX; R.set_zone(S, "kitchen")
    pose("GRANDMA", X-1.95, .1, 42, z=.22, sit=False, head=(0, 0, 14), expr="flat", L=(X-1.95, -1.0, 2.25), Rr=(X-1.05, -.45, 2.5), dL=(.7, -1, -.1), dR=(1, -.5, .1))
    pose("GRANDPA", X+.08, 1.5, 0, expr="smile", L=(X-.72, .75, 2.15), Rr=(X+.9, .75, 2.15), dL=(.2, -1, -.2), dR=(-.2, -1, -.2))
    pose("TEEN", X+2.55, -.1, -46, head=(0, 0, -14), expr="smirk", L=(X+1.55, -.35, 2.3), Rr=(X+1.95, -1.25, 2.2), dL=(-.8, -.5, -.2), dR=(-1, -.3, -.2))
    props.append(R.table("t2", 3.2, 2.5, (X+.0, -.45, 2.05), "#B97E50", box=True)); props.append(R.bao_plate("bp", 4, (X-.32, -.6, 2.05), .92, .33)); props.append(R.cup("c2", (X+1.05, -.6, 2.05), .26))
    shoot("F2", (X+.1, -8.0, 3.0), (X+.05, 0, 3.2), 40, 8.2)


def F3():
    R.set_zone(S, "booth", "U"); S["pennant"].location = (.55, 2.6, 4.75)
    pose("MOM", -2.7, -.35, 36, head=(0, 0, 14), expr="smile", L=(-2.55, -1.45, 2.2), Rr=(-1.65, -1.0, 2.25), dL=(.6, -1, -.2), dR=(.8, -1, -.2))
    pose("GIRL", -.2, 1.1, 4, z=.35, head=(0, -5, -4), expr="smile", L=(-.7, .45, 2.2), Rr=(.72, .62, 2.85), dL=(.2, -1, -.2), dR=(.1, -.2, 1))
    pose("GRANDMA", 3.0, -.3, -40, z=.12, head=(0, 0, -14), expr="smile", L=(2.05, -.75, 2.3), Rr=(2.65, -1.35, 2.3), dL=(-.8, -.8, -.2), dR=(-.7, -1, -.2))
    s = R.test_sheet("sheet3", None, (.92, .42, 3.3)); s.rotation_euler = (0, rad(9), rad(6)); props.append(s)
    props.append(R.table("t3", 4.6, 2.9, (.1, -1.45, 2.0), "#D0A47C", rot=-13))
    props.append(R.bao_plate("b1", 3, (-1.25, -1.35, 2.0), .72, .26)); props.append(R.bao_plate("b2", 3, (.0, -.4, 2.0), .68, .24)); props.append(R.bao_plate("b3", 2, (1.55, -1.6, 2.0), .72, .26))
    shoot("F3", (.1, -8.3, 3.6), (.1, 0, 3.05), 36, 8.0)


'''+s[j:]; s=s.replace('"BEAUTY", ".9"','"BEAUTY", "1.5"'); open("frames.py","w").write(s)
