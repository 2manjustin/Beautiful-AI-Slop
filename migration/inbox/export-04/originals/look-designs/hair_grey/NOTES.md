# hair_grey: GRANDPA + GRANDMA hair (cap: 3 rounds, then 1 reviewer, then hand back)
Files: hair.py (`build(cid, head_dims, parent, mat=None) -> object`, cached in cache/), test.py (`bash ../gpu.sh $PY test.py CID out.png yaws W SPP`, BRICK_GPU=1),
ref/gp.png + ref/nn.png (zoomed originals, all angles), snapD/ + snapE/ = read-only-style snapshots of D and E used for tests.
Method: lofted lock sheets from guide curves + crisp lifted edges over a cut base shell -> one voxel union (~130-160k verts).

## What the originals show (head units: 1.14 wide, 1.086 tall, chin z=0)
- GRANDPA: part on HIS LEFT (x=+.35). From it a broad roll lifts off the forehead (edge peaks z~1.20, sloping underside visible), wraps
  his right corner and ends in ONE pointed tip above the temple. Crown top z~1.52 with ~11 parallel strands. Left of the part: smooth
  fan from one point. Side: stepped locks combed back, forward wing z~.77, square sideburn to z~.46, ear arch to z~.62, nape to z~.22.
- GRANDMA: part x=+.28, top z~1.61, widest +-.87 at z~.72, ends z~.16. Smooth crown with soft S grooves, then ~5 rows of overlapping
  locks whose ends are U-shaped cups: concave top, bright raised rim, dark wall under it (~.28 wide). Forehead open, side edge slants back.

## Adapters (replace only the hair; brows, moustache and glasses stay as they are)
D: in figure_b._hair_GRANDPA / _hair_GRANDMA replace `self._shell("GP_hair"|"NN_hair", ..., hp)` with `hair.build("GRANDPA"|"GRANDMA", (self.hw, self.hd, self.hh), hp)`
E: in figure_e._h_GRANDPA / _h_GRANDMA replace the V(...)/`self._shell(...)` hair part with `hair.build(self.cid, (self.hw, self.hd, self.hh), self.hp)`
## Rounds
- R1: first sculpt of both rendered (work/gp1.png, work/nn1.png).
- R2: Grandpa front and his left side now read like the original; open: ragged pocket behind the pointed tip, back too flat, side stripes too regular.
  Nai Nai crown + front waves good; curl ends too thin/leafy and shredded, hair ends too high. -> R3: curls become solid SDF cups, fuller back, longer sides.
- R3 (two passes; the second = the delivered mesh; sculpting stopped here because of the 3-round cap): Grandpa roll edge, fuller back profile,
  calmer sides. Nai Nai curls are solid cups in rows, longer sides, volume +-.86. Checked on D (strip.jpg = D's F1-F3 scenes, turn.jpg) and E (work/e.png).
## Reviewer (one fresh agent, scores as given): GRANDPA 6/10 (F1 5.5, F2 6.5). GRANDMA 4.5/10 (F2 4, F3 5). NOT a pass (8 needed).
## Known flaws of the delivered mesh, with the untested fix to try next (hair.py)
1. GRANDPA BACK broken: open wedge at the crown, hanging spike, loose sliver (turn.jpg 4th view). No shots from behind.
   Try: ellipsoid filler in the base field near (.10, .32, 1.05), radii (.42, .30, .24); extend the last guides so both sheets overlap.
2. GRANDPA side a flat slab, nape a wide square flap (taper + round it); roll reads as a lid with a long ledge (end the tip sooner, blend behind
   it); quiff needs a deeper S-wave and bolder creases; small side of the part a fuller lobe; colour cooler/darker in D (e.g. #CFD0D0).
3. GRANDMA curls read as dished petals with dark gaps, hard step to the smooth crown, side spikes, nape stubs. In cup(): merge k .014 -> .03,
   dip * .6 or less, more belly, drop the concentric rim groove; crown sheets need S-waves that flow into row 1; scalloped front edge, higher arch.
4. D turns Grandpa's head ~81 deg in F1; the original looks nearer 50-55 (by eye). That hides the front roll. D's owner decides.
Commands: `bash strip.sh` rebuilds strip.jpg; test_e.py = E check (render through ../gpu.sh).
## Adapter as actually tested (supersedes the wording above; put hair_grey on sys.path, `import hair as HG`)
D, first line of figure_b.Figure._shell:  if name in ("GP_hair", "NN_hair"): return HG.build(self.name, (self.hw, self.hd, self.hh), hp)
E, first line of figure_e.Figure._shell:  if self.cid in ("GRANDPA", "GRANDMA"): return HG.build(self.cid, (self.hw, self.hd, self.hh), self.hp)
