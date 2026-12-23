from kit import *
def src(f): return np.frombuffer(ff("-i", f, "-ac", 1, "-ar", SR, "-af", "highpass=f=70:poles=1", "-f", "f32le", "-"), np.float32).copy()
