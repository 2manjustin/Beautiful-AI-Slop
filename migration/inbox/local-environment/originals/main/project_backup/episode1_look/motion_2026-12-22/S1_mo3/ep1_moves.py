"""ep1_moves.py - the acting of Episode 1, one function per clip, built only from move_kit + act_kit.  Every function takes figures and props that already stand in the set
(any set, any marks); times are seconds from the start of the clip.  Each returns {sound name: [times]} so that effects can be placed on the exact frame.
Voice-over: nobody's mouth moves.  Spoken on screen: Mom in clip 3, Leo in clip 5."""
import move_kit as M, act_kit as A, props_kit as PK, props_desk as K
from mathutils import Vector, Matrix


ELBOW = Vector((-.75, .55, -.45))      # writing arm: elbow out, back and a little down
def ink(book): return dict(name=f"ink_{book.name}", set_=lambda v: K.ink_set(book, v), key=lambda fr: K.ink_key(book, fr))


def clip1(leo, pencil, notebook, textbook, table_z, v=(.34, .40, .46), side="R", yale=2.33):
    """Leo hunched over his work, mouth shut (voice-over): writes, glances up when "Yale" is spoken (second `yale`) with a first hint of a smile, checks the textbook, writes on with a small confident smile.
    v = how much of the homework is written at the start, at the pause, at the end"""
    g0 = yale - .22; g1 = yale + .78; M.idle(leo, 1.1, blinks=False); M.blink(leo, .85, g0 + .02, g1 + .10, 4.95); M.move(leo, "lean", -9, 10, .1); M.expr(leo, "hint"); path = M.on_surface(lambda x: K.ink_pos(notebook, x), notebook); w = g0 + .12; b = g1 + .80
    P = M.study(leo, lambda: A.pose(leo, "write", prop=pencil, table=table_z, side=side, page=notebook, keep=True, target=path(v[2]), hunch=10), [pencil]); P[side]["pole"] = ELBOW if side == "L" else P[side]["pole"]; M.pose_to(leo, P, -1); M.take(leo, pencil, -1, P)
    M.look(leo, path((v[0] + v[1]) / 2), amount=.50, eyes=(1.8, -4.2)); e = M.write_on(leo, pencil, path, -.30, w, v[0], v[1], side); M.animate(**ink(notebook), t=-.30, v=v[1], dur=w + .30, start=v[0], ease=e)
    M.look(leo, "camera", g0, .42, .40, head=15); M.expr(leo, "smirk", g0 + .10, .34); M.expr(leo, "smirk_down", g1 + .05, .30); M.expr(leo, "smirk", 5.0, .35); M.look(leo, textbook, g1, .45, .55, eyes=(2., -3.6)); M.look(leo, path((v[1] + v[2]) / 2), b - .10, .42, .50, eyes=(1.8, -4.2)); M.look(leo, path((v[1] + v[2]) / 2), 5.0, .42, .50)      # the last second is the approved still
    e = M.write_on(leo, pencil, path, b, 6.4, v[1], v[2], side, start=.55); M.animate(**ink(notebook), t=b, v=v[2], dur=6.4 - b, ease=e); return dict(pencil_write=[0., b], glance=[g0, g1])


def clip8(gp, sign, cup, wall, start, stand, turn=-97, face=-14, pin="L"):
    """Grandpa steps up to the wall, slaps the sign on at 2.00 s, turns, and sips at 4.00 s.  wall = 4x4 matrix of the sign on the wall; start / stand = points on the floor to the right of it"""
    M.idle(gp, .7, blinks=False); M.blink(gp, 1.02, 3.42); M.expr(gp, "deadpan"); g = Vector(wall.translation); g.z += .3
    drink = "R" if pin == "L" else "L"; sx = 1 if drink == "R" else -1; M.look(gp, g); e = M.walk(gp, stand, -.45, 1.0, face=turn, style="stroll", swing=False)
    def grip(): sign.matrix_world = wall; A.hold(gp, sign, pin, None)
    PS = M.study(gp, grip, [sign], t=2.); side, rel = PS["rel"][sign.name]; PC = M.study(gp, lambda: A.pose(gp, "drink", prop=cup, side=drink, tip=12), [cup], t=4.); PC = M.regrip(gp, PC, cup); low = M.level(PC, cup, (sx * .42, -1.18, .52), gp)
    hold = dict(PS[pin], TW=PS[pin]["TW"] + Vector((sx * .10, .50, -.75))); M.pose_to(gp, {pin: hold}, -1, sides=pin); M.pose_to(gp, low, -1, sides=drink); M.take(gp, sign, -1, {**PS, pin: hold}); M.take(gp, cup, -1, PC)
    M.stick(gp, sign, wall, 2.0, pin); M.freeze(gp, 2.0, 2.45); M.lunge(gp, 1.84, 4., .18, back=2.5); M.turn_to(gp, face, 2.45, 1.0); M.look(gp, "camera", 2.55, .70, 1.); M.sip(gp, 3.1, 4.0, 5.05, PC, drink, low[drink]); M.freeze(gp, 5.1, 9.); return dict(thwap=[2.0], slurp=[4.0])


def clip2(leo, pencil, notebook, table_z, v=(.10, .34), T=7.5, side="R"):
    """fast, locked-in writing without looking up"""
    M.idle(leo, 1., blinks=False); M.blink(leo, 1.7, 4.6); M.move(leo, "lean", -9, 11, .1); M.expr(leo, "focus"); path = lambda x: K.ink_pos(notebook, x); P = M.study(leo, lambda: A.pose(leo, "write", prop=pencil, table=table_z, side=side, page=notebook, keep=True, target=path(v[0]), hunch=11), [pencil]); P[side]["pole"] = ELBOW if side == "L" else P[side]["pole"]; M.pose_to(leo, P, -1); M.take(leo, pencil, -1, P)
    [M.look(leo, path(v[0] + (v[1] - v[0]) * k / 6), T * k / 6 - .1, .5, .6) for k in range(6)]; M.write_on(leo, pencil, path, .02, T + .5, v[0], v[1], side); M.animate(**ink(notebook), t=.02, v=v[1], dur=T + .48, start=v[0]); return dict(pencil_write=[.02])


def clip3(mom, leo, customers, line, door=None, phone=None, handset=None, wav=None):
    """five customers walk in at once, the wall phone rattles, Mom pops up behind the counter and points at Leo.  line = their marks; Mom's line starts at 3.80 s"""
    if door is not None: M.swing(door, .25, 80, .7, "Z", "settle")
    for i, (c, m) in enumerate(zip(customers, line)):
        M.idle(c, 1.); M.look(c, "front"); M.expr(c, ("smile", "grin", "focus", "proud", "deadpan")[int(c.name[-1]) - 1]); e = M.walk(c, m, .30 + .13 * i, face=m.get("rot"), style="hurry"); M.look(c, "camera", e - .2, .6, .8); g = {"1": "wave", "4": "hips"}.get(c.name[-1])
        if g: M.gesture(c, g, e + .05, e + 2.2 if g == "wave" else 99.)
    rings = [.5, 1.9, 3.3]
    if phone is not None: [M.shake(phone, r, r + .9, 2.5, 13) for r in rings]
    if handset is not None: [M.shake(handset, r, r + .9, 7, 13) for r in rings]
    M.idle(mom, 1.); M.expr(mom, "angry"); M.look(mom, leo, 3.1, .3); M.pop_up(mom, 2.95, 2.7, .42); M.expr(mom, "shout", 3.6, .15); end = M.talk(mom, wav, 3.80, text="Leo! Front counter, now!", rate=1.05); M.gesture(mom, "point", 3.46, 6.4, "R", target=leo, dur=.32); M.lunge(mom, 3.72, 9, .22); M.expr(mom, "angry", end, .2); return dict(chime=[.5], phone_ring=rings, mom=[3.80, end])


def clip4_bag(leo, customer, bag, t=.70):
    """a heavy bag goes over the counter"""
    M.idle(leo, 1.); M.idle(customer, 1.); M.expr(leo, "worried"); M.expr(customer, "smile"); M.look(leo, customer); M.look(customer, bag); P = M.study(leo, lambda: A.hold(leo, bag, "R", "chest"), [bag]); M.pose_to(leo, P, -1); M.take(leo, bag, -1, P); M.lunge(leo, t - .1, 12, .35, back=t + 1.0); e = M.hand_over(leo, customer, bag, t, dur=.60); M.carry(customer, e + .08); M.look(leo, "front", e, .3); M.react(customer, "nod", e + .1); return dict(bag=[e])


def clip4_glance(leo, notebook, t=.45):
    """a stolen look at the untouched homework across the room, then a small sag"""
    M.idle(leo, 1., blinks=False); M.blink(leo, t - .02); M.expr(leo, "worried"); M.look(leo, "front"); M.look(leo, notebook, t, .35, 1.); M.react(leo, "sigh", t + .8); M.expr(leo, "sad", t + 1.0, .4); return {}


def clip5(leo, handset, printer, paper_at, wav=None):
    """on the phone, manic, while the printer never stops: first line spoken 0.30 s, then mouth shut for the voice-over from 4.00 s"""
    P = M.study(leo, lambda: A.pose(leo, "phone_call", prop=handset, side="R"), [handset]); M.pose_to(leo, P, -1); M.take(leo, handset, -1, P); M.idle(leo, 1.3, blinks=False); M.blink(leo, 3.7); M.expr(leo, "manic"); M.look(leo, "camera"); M.look(leo, paper_at, .9, .3, .8); M.look(leo, "camera", 2.2, .35, .8); end = M.talk(leo, wav, .30, text="Yes, fifteen minutes! No broccoli! Extra duck sauce!", rate=1.32)
    M.gesture(leo, "beat", .35, 1.7, "L"); M.gesture(leo, "beat", 1.8, end + .2, "L"); M.look(leo, paper_at, end + .1, .45, .9); M.expr(leo, "worried", min(end, 3.75), .2); M.expr(leo, "deadpan", 4.5, .4); M.look(leo, "camera", 4.7, .6, .9); M.freeze(leo, 5.3, 9.); bursts = [.0, 1.45, 2.9, 4.35, 5.8]
    for i, b in enumerate(bursts): M.animate("receipt", lambda v: K.receipt_set(printer, v), lambda fr: K.receipt_key(printer, fr), b, 5.5 + 2.6 * i, 1.15, start=3.)
    return dict(printer=bursts, leo=[.30, end])


def clip6(leo, grandma, mei, plate, test, slide_by, table_z):
    """Grandma slides the bao over without a word; Mei shows her test; Leo melts a little.  slide_by = way of the plate (x, y, 0)"""
    M.pose_to(leo, M.study(leo, lambda: A.pose(leo, "arms_on_table")), -1); M.idle(leo, .8); M.move(leo, "lean", -9, 7, .1); M.idle(grandma, 1.); M.idle(mei, 1.3); M.expr(leo, "tired"); M.expr(grandma, "smile"); M.expr(mei, "smile"); M.look(grandma, plate); M.look(mei, leo); M.look(leo, "front"); M.move(grandma, "lean", .15, 17, .55); M.move(grandma, "lean", 1.95, 2, .7); e = M.slide(grandma, plate, slide_by, .75, "R", 1.0); M.look(leo, plate, 1.15, .5); M.look(grandma, leo, e + .1, .5); M.look(leo, grandma, e + .4, .5); M.expr(leo, "smile", e + .5, .5); M.react(grandma, "nod", e + .9, .8)
    P0 = M.study(mei, lambda: A.pose(mei, "show", prop=test, side="R"), [test]); P1 = M.study(mei, lambda: A.pose(mei, "show", prop=test, side="R", high=True), [test]); rel = P0["rel"]; low = M.level(P0, test, (.30, -1.0, .05), mei); M.pose_to(mei, low, -1, .5, "R"); M.take(mei, test, -1, dict(low, rel=rel)); M.pose_to(mei, {"R": dict(M.level(P0, test, (.50, -.72, .80), mei)["R"])}, 4.0, .55, "R", "settle"); M.expr(mei, "grin", 3.95, .25); M.wind_up(mei, 3.75, .8); M.look(mei, "camera", 5.6, .4); M.look(leo, mei, 4.3, .45); M.expr(leo, "smirk", 4.9, .4); return dict(plate=[.75])


def clip7(leo, pencil, notebook, table_z, pennant, v=(.93, 1.), rest=None):
    """the last lines, the pencil drops, a smile, a proud look up at the pennant.  The level-up chime comes at 6.00 s"""
    side = "L"; M.idle(leo, 1., blinks=False); M.blink(leo, 1.4, 3.55, 5.9); M.move(leo, "lean", -9, 10, .1); M.expr(leo, "focus"); path = lambda x: K.ink_pos(notebook, x); P = M.study(leo, lambda: A.pose(leo, "write", prop=pencil, table=table_z, side=side, page=notebook, keep=True, target=path(v[0]), hunch=10), [pencil]); P[side]["pole"] = ELBOW if side == "L" else P[side]["pole"]; M.pose_to(leo, P, -1); M.take(leo, pencil, -1, P)
    M.look(leo, path(v[1]), amount=.5); M.write_on(leo, pencil, path, .05, 2.7, v[0], v[1], side); M.animate(**ink(notebook), t=.05, v=v[1], dur=2.65, start=v[0]); q = M._at(pencil, 3.0).translation; land = M.drop(pencil, 3.05, to=(q.x + .10, q.y - .16), floor=M.wm(notebook).translation.z + .075, rest=(90, 0, 55), bounce=.22)
    M.recoil(leo, 3.05, side, .5, at=(.05, .62, -.42)); M.move(leo, "lean", 3.3, -2, 1.1); M.expr(leo, "smile", 3.6, .5); M.look(leo, "front", 3.3, .6); M.move(leo, "twist", 4.5, 34, .9); M.look(leo, pennant, 4.55, .9, .95); M.expr(leo, "proud", 5.4, .5); return dict(pencil_drop=[land], pencil_write=[.05])


def clip9(leo, blink=2.35):
    """dead eyes straight into the camera; one slow blink is the only movement"""
    M.idle(leo, .45, blinks=False); M.blink(leo, blink); M.expr(leo, "deadpan"); M.look(leo, "camera", amount=1.); M.freeze(leo, .1, 99., .35); return {}
