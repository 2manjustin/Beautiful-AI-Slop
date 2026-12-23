# hair_black: TEEN (Leo), MOM, GIRL (Mei).  Limit set by the coordinator: 3 rounds + 1 reviewer pass.
Files: hair.py (numpy SDF -> cached meshes in cache/, `build(cid, head_dims, parent, mat=None, name=None)`), shot.py (test renders on a
snapshot of D in snapD/), strip.py (original above ours), w/ (renders).
Resume: `python hair.py` rebuilds the cache; `BRICK_GPU=1 bash ../gpu.sh python shot.py D leo1,leo2,mom,mei 16`; `python strip.py w/s.jpg leo1 leo2 mom mei`.

## Use it (parent = empty at the chin, both designs already have it as self.hp; put hair_black/ on sys.path)
D figure_b.py: `def _hair_TEEN(self, hp): hair.build("TEEN", (self.hw, self.hh, self.hd), hp)`, same for MOM and GIRL
E figure_e.py: `def _h_TEEN(self): hair.build("TEEN", (self.hw, self.hh, self.hd), self.hp)`, same for MOM and GIRL
(Both calls include Mei's ties and tails, so drop the old ones.)

## Shapes read from the originals (chin z=0, scalp 1.086, head half width .566)
- Leo: fringe roll bottom z .87, dip to .81 in the middle, 5 lobes; side panel ends z .55 with a sharp corner, back block z .22; centre top lobe 1.48.
- Mom: parting at x +.2, forehead peak z 1.06, sheet sweeps to picture left, pointed sideburn z .47, crown 1.5, bun low at the back z .36.
- Mei: peak x +.2 z 1.03, one pointed lock at x -.12 z .78, side points z .38, arch behind them, tails = 4 curved flicks.

## Rounds
- R1: first sculpt, meshes built. Render check in progress.
- R1 result: hairlines match; Leo lobes beady + comb grooves, Mom's creases hairline-thin and bun hidden, material too glossy/brown. R2 edits: fused lobes, broad steps, separate BUN mesh, matte cooler grey.
- R2 result: silhouettes and hairlines close; hair too flat/blue, lobes over-fused, right fringe edge of Mom serrated, bun small. R3 edits: more relief, neutral base .027, bigger bun, serrated lock removed.
- R3 result: relief and bun good; colour drifted brown in shade, Leo's back corner too round. Final batch: cooler base, squarer block (parameters only), then reviewer. shotE.py tests E via snapE/.
- Final: strip.jpg (originals above, D below), strip_E.jpg (same on E), turn.jpg (0/45/90/180). Both designs build and render with hair.py; reviewer started.
- bun_x (default -.10) slides Mom's bun sideways: the original shows it on the left in F3 and on the right in the window shot (t14), try +.20 there.
- Known: Leo's lobes still more regular than the original; back of Mei and Mom plain (never seen in the originals); Mei's tail is thick and stubby seen end-on from the side.
