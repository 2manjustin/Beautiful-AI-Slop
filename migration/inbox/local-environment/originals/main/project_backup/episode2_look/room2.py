"""room2.py - what Episode 2 adds to set_kit's restaurant.
clock(S)      wall clock right of the pennant column's front, beside Booth Four. S["clock"] = dict(obj, minute, second); turn the hands with clock_set(S, hour, minute, second)
sink(S)       the back kitchen with the dish sink, built far away at x = -40 (own walls, floor, lamp). S["sink"] = dict(...)
              rim z 2.16, water z 1.92, basin centre (-40, -.20), inner size 2.30 x .86; mark "sink" = who washes up, faces -Y; free deck left x -43.6..-41.6, right x -38.4..-36.4 for plate stacks (z 2.16)
doorway(S)    opens the kitchen door and puts a lit kitchen behind it. Opening: plane x = -14, y 8.2 .. 10.4, height 4.9, hinge at y 8.2, leaf swings into the kitchen. mark "door_peek" = body hidden behind the jamb at y 10.4, faces +X"""
from kit_env import *
import set_kit as SK
from brick_engine import empty, hexc, _link
from figure_sculpt import pmat, block
KX = -40.0
def _lamp(name, loc, e, sx, sy, col, rot=(0, 0, 0)):
    l = bpy.data.lights.new(name, "AREA"); l.energy = e; l.shape = "RECTANGLE"; l.size, l.size_y = sx, sy; l.color = col; o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; _link(o, None); o.visible_camera = o.visible_glossy = False; return o
def clock(S, loc=(2.42, 3.34, 4.10), r=.46):
    g = empty("clock", loc); W = SK.woods(SK.MOOD[S["mood"]]); cr = pmat("clock_face", "#D8CDB4", .6, .1); dk = pmat("clock_dk", "#1C1512", .5, .1); rd = pmat("clock_red", "#B3231B", .5, .1); F = (rad(90), 0, 0)
    E.cyl("clock_rim", r, .13, (0, 0, 0), W["dark"], g, rot=F, seg=64, bevel=.03); E.cyl("clock_dial", r * .84, .03, (0, -.06, 0), cr, g, rot=F, seg=64)
    for i in range(12):
        a = rad(30 * i); q = i % 3 == 0; block("clock_t", (.034 if q else .02, .012, .10 if q else .055), (math.sin(a) * r * .70, -.079, math.cos(a) * r * .70), dk, g, 0, rot=(0, a, 0))
    H_ = {}
    for nm, L, w, y, m in (("hour", .50, .045, -.086, dk), ("minute", .68, .032, -.095, dk), ("second", .72, .014, -.104, rd)): h = H_[nm] = empty(f"clock_{nm}", (0, y, 0), g); block(f"clock_{nm}_b", (w, .008, r * L), (0, 0, r * L / 2 - .03), m, h, 0)
    E.cyl("clock_pin", .028, .03, (0, -.105, 0), dk, g, rot=F, seg=24); S["clock"] = dict(obj=g, **H_); S["column"].append(g); clock_set(S, 7, 41, 12); return g
def clock_set(S, h, m, s):
    c = S["clock"]; c["second"].rotation_euler.y = rad(6 * s); c["minute"].rotation_euler.y = rad(6 * (m + s / 60)); c["hour"].rotation_euler.y = rad(30 * (h + m / 60))
def _steel(): return pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75)
def shelf_row(g, x0, x1, y, z):
    st = _steel(); block("k2_shelf", (x1 - x0, .46, .06), ((x0 + x1) / 2, y, z), st, g, .015); bw = pmat("k2_bowl", "#D6D0C4", .4, .3)
    n = int((x1 - x0) / .52)
    for i in range(n):
        x = x0 + .3 + i * (x1 - x0 - .5) / max(1, n - 1)
        for k in range(2 + (i * 7) % 3): E.cyl("k2_b", .19, .09, (x, y, z + .09 + k * .10), bw if i % 4 != 3 else pmat("k2_red", "#A8302A", .4, .3), g, seg=28, bevel=.03)
def sink(S):
    g = empty("sink_room", (KX, 0, 0)); st = _steel(); W = SK.woods(SK.MOOD[S["mood"]]); tile = R.grid_mat("k2_tile", "#A39A8A", "#8E8474", (.62, .31), .016, "#837C70", "brick", .4, .15, (0, 2)); dk = pmat("k2_dk", "#2E2A28", .5, .1)
    block("k2_floor", (12, 12, .1), (0, 0, -.05), R.grid_mat("k2_ftile", "#6B3A28", "#59301F", (.9, .9), .02, "#3A221A", True, .5, .1, (0, 1)), g, 0)
    block("k2_wall", (10, .2, 7.2), (0, 3.2, 3.6), tile, g, 0); wt = R.grid_mat("k2_tile_s", "#A39A8A", "#8E8474", (.62, .31), .016, "#837C70", "brick", .4, .15, (1, 2))
    for q in (-1, 1): block("k2_side", (.2, 12, 7.2), (q * 4.6, 0, 3.6), wt, g, 0)
    block("k2_band", (10, .24, .34), (0, 3.12, 5.55), pmat("k2_redband", "#7E1410", .5, .1), g, .02); block("k2_ceil", (10, 12, .2), (0, 0, 7.1), pmat("k2_ceil", "#5B3A26", .8, 0), g, 0); block("k2_crown", (10, .4, .5), (0, 3.0, 6.75), W["dark"], g, .03)
    for x in (-2.2, 2.2): block("k2_beam", (.4, 12, .4), (x, 0, 6.85), W["dark"], g, .03)
    # wash station: a deck with a real basin in it, open towards the camera side only by its apron
    x0, x1, y0, y1 = -3.75, 3.75, -.88, .48; bx, by0, by1 = 1.15, -.63, .23; T = .09
    for a, b, c, d in ((x0, -bx, y0, y1), (bx, x1, y0, y1), (-bx, bx, y0, by0), (-bx, bx, by1, y1)): block("k2_deck", (b - a, d - c, T), ((a + b) / 2, (c + d) / 2, 2.16 - T / 2), st, g, .012)
    for sz, p in (((.03, by1 - by0, .9), (-bx, (by0 + by1) / 2, 1.70)), ((.03, by1 - by0, .9), (bx, (by0 + by1) / 2, 1.70)), ((2 * bx, .03, .9), (0, by0, 1.70)), ((2 * bx, .03, .9), (0, by1, 1.70)), ((2 * bx, by1 - by0, .03), (0, (by0 + by1) / 2, 1.26))): block("k2_basin", sz, p, st, g, 0)
    block("k2_apron", (x1 - x0, .06, .62), (0, y0 + .02, 1.80), st, g, .02); block("k2_under", (x1 - x0, .9, 1.4), (0, -.2, .70), W["mid"] if "mid" in W else W["dark"], g, .02); [block("k2_door", (1.16, .05, 1.22), (-3.1 + i * 1.24, y0 + .22, .72), W["dark"], g, .03) for i in range(6)]
    wm = pmat("k2_water", "#8FB4B4", .08, .4); block("k2_water", (2 * bx - .03, by1 - by0 - .03, .02), (0, (by0 + by1) / 2, 1.92), wm, g, 0)
    tp = [(-1.38, -.2, 2.16), (-1.38, -.2, 2.95), (-1.33, -.2, 3.13), (-1.18, -.2, 3.24), (-1.0, -.2, 3.22), (-.88, -.2, 3.10), (-.86, -.2, 2.92)]; PA.tube("k2_tap", tp, [.055, .055], st, g, 14, 60); E.cyl("k2_tapfoot", .12, .06, (-1.38, -.2, 2.19), st, g, seg=28, bevel=.02)
    for q, c in ((-.18, "#B3231B"), (.18, "#2F5F9A")): E.cyl("k2_knob", .065, .10, (-1.38, -.2 + q * 1.2, 2.21), pmat("k2_knob" + c, c, .4, .2), g, seg=20, bevel=.02)
    # behind: range with hood on the left, prep bench and shelves on the right, hanging pans
    block("k2_range", (3.2, 1.0, 2.1), (-2.7, 2.55, 1.05), st, g, .04); block("k2_hood", (3.0, 1.2, .7), (-2.7, 2.5, 4.7), st, g, .08); block("k2_flue", (1.1, .8, 1.6), (-2.7, 2.6, 5.8), st, g, .04)
    for x in (-3.4, -2.0): E.cyl("k2_ring", .42, .05, (x, 2.5, 2.13), dk, g, seg=32); E.cone("k2_wok", .28, .62, .30, (x, 2.5, 2.33), dk, g, seg=40)
    block("k2_prep", (4.2, .95, .10), (2.2, 2.6, 2.12), st, g, .02); block("k2_prepb", (4.0, .85, 2.0), (2.2, 2.62, 1.02), dk, g, .02); shelf_row(g, .3, 4.3, 2.86, 3.35); shelf_row(g, .3, 4.3, 2.86, 4.30)
    [setattr(o, "visible_shadow", False) for o in g.children if o.name.startswith(("k2_wall", "k2_side", "k2_ceil", "k2_crown", "k2_beam", "k2_band"))]      # face lights may stand outside the room
    _lamp("k2_light", (KX, 1.0, 6.6), 210, 4.5, 2.5, (1, .86, .68)); S["sink"] = dict(obj=g, rim=2.16, water=1.92, basin=(KX, -.20), tap=(KX - .86, -.20, 2.90)); S["marks"]["sink"] = dict(pos=(KX, 1.12, 0), rot=0, seated=False); return S["sink"]
def doorway(S, open=72):
    S["doors"]["kitchen"].rotation_euler.z = rad(open); g = empty("behind_door", (0, 0, 0)); st = _steel(); tile = R.grid_mat("k2_tile_d", "#A39A8A", "#8E8474", (.62, .31), .016, "#837C70", "brick", .4, .15, (1, 2))
    block("bd_wall", (.2, 9, 7), (-18.2, 9.3, 3.5), tile, g, 0); block("bd_side", (4, .2, 7), (-16.2, 5.4, 3.5), R.grid_mat("k2_tile", "#A39A8A", "#8E8474", (.62, .31), .016, "#837C70", "brick", .4, .15, (0, 2)), g, 0); block("bd_bench", (1.0, 7, .1), (-17.6, 9.3, 2.12), st, g, .02); block("bd_benchb", (.9, 6.8, 2.0), (-17.65, 9.3, 1.02), pmat("k2_dk", "#2E2A28", .5, .1), g, .02)
    h = empty("bd_shelves", (-17.9, 9.3, 0), g); h.rotation_euler = (0, 0, rad(90)); shelf_row(h, -3.2, 3.2, 0, 3.35); shelf_row(h, -3.2, 3.2, 0, 4.25); _lamp("bd_light", (-16.2, 9.3, 6.2), 90, 2.5, 3.5, (1, .88, .72)); S["marks"]["door_peek"] = dict(pos=(-14.95, 10.80, 0), rot=90, seated=False)
