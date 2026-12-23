"""the approved still measured with S3's own face measure (same box, or a box shifted onto it) beside my frame"""
import sys, os, json; sys.path.insert(0, os.path.abspath('.')); import finish_kit as FK
for c, f in (('1',142),('9',1),('7',199)):
    b = json.load(open(f'mo/c{c}_ride.track.json'))['faces']; n, d = next(iter(b.items())); box = d[str(f)]
    r = lambda p: [round(q, 3) for q in FK._face(FK.stats(p)[1], box)]
    p = f'mo/low_c{c}/fin/full/{f:05d}.png'; print(c, 'box', [round(q,3) for q in box], 'STILL median/L>245/R>245', r(f'../approved_stills/{c}.png'), 'MINE', r(p))
