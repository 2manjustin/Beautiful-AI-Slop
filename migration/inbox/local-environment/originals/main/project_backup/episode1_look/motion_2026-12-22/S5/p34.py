s=open('ep1_clips.py',encoding='utf-8').read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
r('s.fig("GRANDMA", "booth4_side", 14, (-.30, 0))','s.fig("GRANDMA", "booth4_side", 14, (-.12, 0))')
r('M.look(gm, leo, 4.3, .5, .38);','M.look(gm, leo, 4.3, .5, .38); M.move(gm, "lean", 4.2, float(os.environ.get("LEAN", "7")), .7); M.move(gm, "lean", 8.9, 0, .7);')
r('w=.46, h=.62, a=.13, glow=2.6)','w=.46, h=.62, a=.06, glow=3.)')
r('M.pose_to(me, {"R": P["R"]}, 5.85, .55, "R", "settle");','M.pose_to(me, {"R": P["R"]}, 5.62, .75, "R", "settle", Vector((.34, -.16, 0)));')
r('((1, True), (144, False))','((1, True), (139, False))'); r('M.wind_up(me, 5.6, .8)','M.wind_up(me, 5.37, .8)'); r('M.expr(me, "grin", 5.8, .25)','M.expr(me, "grin", 5.6, .25)')
r('"STEP", ".32"','"STEP", ".42"')
r('PS = M.study(gp, grip, [sign], t=2.);','''PS = M.study(gp, grip, [sign], t=2.); q_, rel_ = PS["rel"][sign.name]; Hm = Matrix.Translation(V(-.12, 0, 0)) @ wall @ rel_.inverted(); PS["rel"][sign.name] = (q_, Hm.inverted() @ wall)      # he holds the sheet a little further in, so wood shows between cuff and face
   ''')
a=s.index('L_ = M.actor(gp).hands["L"]; t_, p_, d_, e_'); b=s.index('\n',a)
s=s[:a]+'''ac = M.actor(gp); L_ = ac.hands["L"]; del L_[-2:]; p0 = L_[-1][1]; W0, Q0 = p0["W"].copy(), p0["Q"]
    def down(t):      # the arm comes down calmly, outside of the cup, and the hand follows the forearm: the cuff stays closed
        u = M.smooth(min(1., max(0., (t - 2.30) / 1.15))); W1, _, _ = ac.where("L", M.HANG, t); W = W0.lerp(W1, u) + Vector((-.45, -.18, 0)) * math.sin(math.pi * u) ** 1.5; E = M.solve(gp, "L", W, Vector(M.HANG["pole"]))[3]
        return W, (Q0 @ Vector((0, 0, -1))).rotation_difference(W - E) @ Q0
    ac.hold["L"][-1] = (2.30, None); ac.to("L", 2.30, dict(fn=down, pole=Vector(M.HANG["pole"]), kind=M.HANG.get("kind") or p0["kind"]), .45, "smooth", (0, 0, 0))'''+s[b:]
open('ep1_clips.py','w',encoding='utf-8').write(s)
