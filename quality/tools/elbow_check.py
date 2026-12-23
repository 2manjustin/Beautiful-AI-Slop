"""elbow_check.py SCENE.blend [--twist 18] [--hand 0.10] : does an elbow flip over from one frame to the next? Every arm of every figure, every frame. Nothing is rendered or saved.
Needs the figures of blender-kit: empties named NAME_torso, NAME_armL/R, NAME_elbowL/R, NAME_handL/R. Run it with the Python that has Blender's bpy.
  FAULT  the upper arm turns more than --twist degrees in one frame while the hand moves less than --hand units: nobody does that on purpose
  look   the elbow makes one lonely jump, or swings more than 60 degrees round the line shoulder-hand (the older signs from ep3_motion.py jumps()). Fast slaps and typing do this too
Limits set on 50 real scenes of episode 2 and 3 on 2026-12-23: all four with the known flip were found; one accepted shot (episode 3 s7, frame 38) is also named. A flip spread over more frames can slip through.
Exit code 0 = OK, 1 = fault, 2 = no figure found."""
import sys, math, argparse
def main():
    P = argparse.ArgumentParser(); P.add_argument("blend"); P.add_argument("--twist", type=float, default=18); P.add_argument("--hand", type=float, default=.10); a = P.parse_args()
    import bpy
    bpy.ops.wm.open_mainfile(filepath=a.blend); sc = bpy.context.scene; O = bpy.data.objects; W = {}
    for o in O:
        if o.name.endswith("_torso"):
            n = o.name[:-6]
            for q in "LR":
                J = [O.get(f"{n}_{k}{q}") for k in ("elbow", "hand", "arm")]
                if all(J): W[n, q] = (o, J, [])
    if not W: print("ELBOWS: no figure with the expected names in this scene, NOT CHECKED"); return 2
    for f in range(sc.frame_start, sc.frame_end + 1):
        sc.frame_set(f)
        for t, J, L in W.values(): Ti = t.matrix_world.inverted(); L.append([Ti @ j.matrix_world.translation for j in J] + [(Ti @ J[2].matrix_world).to_3x3().normalized().to_quaternion()])
    def side(x, y):
        v = [(p[1] - p[2]).normalized() for p in (x, y)]; o = [(p[0] - p[2]) - w * (p[0] - p[2]).dot(w) for p, w in zip((x, y), v)]
        return 0. if min(k.length for k in o) < .06 else math.degrees((v[0].rotation_difference(v[1]) @ o[0]).angle(o[1]))
    ang = lambda a, b: (lambda x: math.degrees(min(x, 2 * math.pi - x)))(a.rotation_difference(b).angle); bad = 0; s0 = sc.frame_start + 1
    for (n, q), (_, _, L) in W.items():
        e = [(y[0] - x[0]).length for x, y in zip(L, L[1:])]; sw = [side(x, y) for x, y in zip(L, L[1:])]
        tw = [ang(x[3], y[3]) for x, y in zip(L, L[1:])]; hd = [(y[1] - x[1]).length for x, y in zip(L, L[1:])]
        flip = [(i + s0, round(tw[i])) for i in range(len(tw)) if tw[i] > a.twist and hd[i] < a.hand]; jump = [i + s0 for i in range(1, len(e) - 1) if e[i] > .12 and e[i] > 2.5 * max(e[i - 1], e[i + 1], .02)]; turn = [(i + s0, round(x)) for i, x in enumerate(sw) if x > 60]
        print(f"  {n} {q}: largest turn of the upper arm {max(tw, default=0):.0f} degrees, fastest elbow step {max(e, default=0):.2f}")
        if flip: bad += 1; print(f"  FAULT  {n} {q}: the arm flips at (frame, degrees) {flip}")
        if jump: print(f"  look   {n} {q}: elbow jumps at frames {jump}: a wanted fast move?")
        if turn: print(f"  look   {n} {q}: elbow swings over at (frame, degrees) {turn}")
    print(f"ELBOWS {'FAIL' if bad else 'OK'}: {len(W)} arms, frames {sc.frame_start}-{sc.frame_end}"); return 1 if bad else 0
if __name__ == "__main__": sys.exit(main())
