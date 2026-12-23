"""move_tests.py OUT.blend greet|handover : two invented scenes that use only move_kit's general functions"""
import sys, os, math
import clip_f1 as K
FPS = 24


def room(table, cam_loc, lens, horizon, yaw=0, lanterns=None):
    import bpy, shots as S
    cam, tgt = K.stage(); C = S.Cam(cam_loc, yaw, lens, horizon); R_ = S.R.build_room(S.E, lanterns=lanterns or [(-3.4, 1.0, 5.1, .55), (.4, 2.6, 5.3, .5), (4.1, 1.4, 5.0, .55), (-6.0, 4.5, 4.9, .45)], hero_table=table); return cam, tgt, C, S, R_


def stool(S, name, x, y, z=1.3):
    o = S.FS.block(name, (1.5, 1.3, .30), (x, y, z - .15), S.R.pmat("leather", "#7A1510", .42, .1), None, .1); S.FS.block(name + "_leg", (.9, .8, z - .31), (x, y, (z - .31) / 2 + .001), S.R.pmat("stool_dark", "#2A1710", .5, .1), None, .04); return o


def put(f, x, y, rot, k=1.):
    f.root.scale = (k,) * 3; f.root.location = (x, y, 0); f.root.rotation_euler = (0, 0, math.radians(rot))


def greet(out):
    """Mei walks in to Mom, who sits on a stool; news without any audio file; Mom gasps, stands up, laughs and claps; Mei cheers"""
    import move_kit as M
    N = 168; cam, tgt, C, S, R_ = room(dict(loc=(4.6, -.6), size=(2.6, 2.2), rot=0, col="brown", corner=.2, z=1.9), (-.5, -13.2, 3.35), 46, 480); m = S.FE.Figure("MOM"); y = S.FE.Figure("GIRL"); stool(S, "seat", 1.9, -1.0); put(m, 1.9, -1.75, -14); put(y, -5.6, -1.3, 40, .95)
    C.apply(cam, tgt, S.Vector((0, -1.8, 3)), 1.1); S.R.light_rig(C.loc, S.Vector((0, -1.6, 2.6)), fill=640); S.ambient(.42)
    M.idle(m); M.idle(y); M.expr(m, "smile"); M.expr(y, "grin"); M.sit(m, -2., seat_z=1.3, back=.75); M.look(m, "front"); M.look(m, y, .3, .6); M.look(y, m, .2)
    e = M.walk(y, (-1.55, -2.1), .0, 2.9, via=[(-3.6, -2.4)], face=38); b = M.talk(y, text="Guess what? I got the part!", t0=e + .05); M.gesture(y, "beat", e, b - .5); M.react(m, "gasp", b - .35, dur=1.0); M.stand(m, b, .8); M.gesture(y, "cheer", b - .25, b + 1.9); M.expr(m, "grin", b + .8); M.react(m, "laugh", b + .85, dur=1.4); M.gesture(m, "clap", b + .85, b + 2.3); M.react(y, "nod", b + 2.0, .8); print("walk ends %.2f, line ends %.2f" % (e, b)); return N


def handover(out):
    """Nai Nai takes a cup from the table and hands it to Mom, who sits down first, thanks her (recorded voice), nods and puts the cup down"""
    import move_kit as M, props_a as P
    N = 192; T = 1.9; cam, tgt, C, S, R_ = room(dict(loc=(.35, -.55), size=(2.7, 1.9), rot=0, col="tan", corner=.2, z=T), (.2, -12.2, 3.7), 46, 430); g = S.FE.Figure("GRANDMA"); m = S.FE.Figure("MOM"); stool(S, "seat", 2.60, -1.90); put(g, -1.75, -2.35, 24); put(m, 2.45, -2.6, -18); c = P.cup("cup", None, .72); c.location = (-.62, -1.20, T)
    C.apply(cam, tgt, S.Vector((.4, -2.0, 3.4)), .9); S.R.light_rig(C.loc, S.Vector((.4, -1.8, 3.0)), fill=640); S.ambient(.42)
    M.idle(g); M.idle(m); M.expr(g, "smile"); M.expr(m, "smile"); M.relax(g, -2.); M.relax(m, -2.); M.look(g, m); M.look(m, g); M.sit(m, .1, seat_z=1.3, back=.75); M.look(g, c, .7); e = M.reach(g, c, .8, "R"); e = M.carry(g, e); M.look(g, m, e - .3); M.look(m, c, e - .2); e = M.hand_over(g, m, c, e + .05); M.carry(m, e + .05, dur=.5); M.look(m, g, e + .5)
    b = M.talk(m, os.path.join(K.H, "mo", "tb_line.wav"), e + .45, text="Thank you, Mama. Mm, it smells wonderful!"); M.expr(m, "grin", b); M.react(g, "nod", b - .9); M.expr(g, "grin", b - .6); M.look(m, c, b + .1, .35); e = M.put_down(m, c, b + .25, (1.28, -1.22, T)); M.look(m, g, e + .3); print("line %.2f-%.2f, cup down %.2f" % (M.actor(m).talks[0].start, b, e)); return N


if __name__ == "__main__":
    out, nm = sys.argv[1:3]; n = globals()[nm](out); import move_kit as M; K.finish(out, n); assert M.save(out) == 0; M.check(n, FPS)
