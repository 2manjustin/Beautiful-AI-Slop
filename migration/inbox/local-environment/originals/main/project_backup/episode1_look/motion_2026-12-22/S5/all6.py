import sys; sys.path[:0]=['.','work']
from lift6 import stat
S=stat('../approved_stills/6.png'); C=[stat(f'episode/c6/done/{f:05d}.png') for f in range(1,253,5)]
print({n:(round(float(min(c[n] for c in C)-S[n])/255,3),round(float(max(c[n] for c in C)-S[n])/255,3)) for n in S})
