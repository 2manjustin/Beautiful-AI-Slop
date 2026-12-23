import subprocess, wave, numpy as np, studio_voices as V
subprocess.run("ffmpeg -v error -y -f lavfi -i sine=frequency=200:duration=3:sample_rate=48000 -ac 1 t_sound/p.wav",shell=True,check=True)
def f0(f):
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768; X=np.abs(np.fft.rfft(x*np.hanning(len(x)))); return round(len(x)/48000,3), round(X.argmax()*48000/len(x),1), round(float(np.sqrt((x**2).mean())),3)
print(f0("t_sound/p.wav"),[(k,f0(V.pitch("t_sound/p.wav",k))) for k in (1.10,1.08,.80)])
