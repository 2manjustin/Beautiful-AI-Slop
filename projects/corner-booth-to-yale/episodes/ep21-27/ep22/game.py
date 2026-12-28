"""The worlds inside Leo's TV, drawn with the same figures: python3 game.py (in this folder) -> raw/*.png. ui22.js puts the game's texts on them."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "../../../../../studio/scenes/library"))
from stage import *
def shoot(s, name, times):
    r = s.sc.render; c = s.sc.cycles; c.device = "CPU"; c.max_bounces = 3; c.samples = 8; c.adaptive_threshold = .1; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.use_denoising = True; r.resolution_x, r.resolution_y, r.resolution_percentage = 960, 540, 100; r.image_settings.file_format = "PNG"; os.makedirs(HERE + "/raw", exist_ok=True)
    for i, t in enumerate(times): s.at(t); r.filepath = f"{HERE}/raw/{name}{i}.png"; bpy.ops.render.render(write_still=True)
def wash(name, mood, scrub):
    s = Shot("kitchen"); s.b = {}; kitchen_free(s); sink((0, -.2, 0), 4.2); fm = foam("foam", 34, 3.6, 1.0, .55); fm.location = (0, -.25, 2.05); dishes("dL", (-2.9, .2, 2.1), 14, 1, 1.15); dishes("dR", (2.9, .2, 2.1), 9, 2, 1.15); [SK.block("bench", (1.7, 1.4, 2.1), (x, .1, 1.05), FS.pmat("sink_steel", "#A3A5A6", .30, .1, metallic=.75), None, .05) for x in (-3.0, 3.0)]
    f = stand("leo", 0, 1.35); p = K.get("plate", id="gp", food="bao", count=0) if scrub else None; sp = sponge() if scrub else None
    act(s, f, beat(4, .2, lambda i, q: dict(roll=5 * q, nod=4, R=("t", .30, -1.05, .75 + .10 * q, (-.7, -.6, .1)), L=("t", -.42, -1.0, .70, (.7, -.6, .1)))) if scrub else [(0, dict(lean=8, nod=16, H=("l", 1.05, -.3, 1.9, (0, -.6, -.6))))])
    if scrub: p.rotation_euler = (0, 0, 0); p.scale = (.8,) * 3; hold(s, f, p, "L", (.38, -.22, -.10), (78, 0, 0)); hold(s, f, sp, "R", (-.05, -.30, .0), (80, 0, 20)); bubbles(s, (0, -.4, 2.5), 22, rise=3.2, spread=2.2)
    feel(s, f, (-9, mood)); cam(s, [(0, (0, -7.5, 4.5), (0, .6, 3.35), 34)], eye=(.5, -7, 5)); shoot(s, name, [0, .2] if scrub else [0])
def heist():
    s = Shot("street"); C, d = red_car(s, 9.7, RY); s.hooks.append(lambda t: (P7.place(C, 9.7 - 9 * t, RY, 0), P7.roll(C, -9 * t, 0))); cam(s, [(0, (6, -39, 3.4), (5.2, RY, 2.1), 26)], eye=(6, -38, 6)); shoot(s, "car", [0, .33, .66])
def leave():
    s = Shot("room"); gone("table_table4", "laid_table4", "chair_4"); F = [stand(w, x, y, r, name=f"C{i}") for i, (w, x, y, r) in enumerate((("customer1", -2.6, -5.0, 62), ("customer2", -.3, -5.7, 75), ("customer3", 2.0, -5.1, 66), ("customer4", 4.2, -5.6, 72)))]
    for i, f in enumerate(F): act(s, f, beat(4, .22, lambda k, q: dict(dx=k * .5, dy=0, lean=9, nod=7, step=20 * q, H=("l", 1.05, -.45 * q, 1.95, (0, -.5, -.7))))); feel(s, f, (-9, "furious" if i % 2 else "shouting"))
    cam(s, [(0, (1.0, -15.5, 4.4), (1.2, -5, 3.1), 30)], eye=(1, -15, 6)); shoot(s, "leave", [0, .22, .44])
if __name__ == "__main__":
    for w in sys.argv[1:] or ("wash", "fired", "car", "leave"): dict(wash=lambda: wash("wash", "huge_grin", True), fired=lambda: wash("fired", "uhoh", False), car=heist, leave=leave)[w]()
