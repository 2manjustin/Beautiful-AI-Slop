"""One mp3 with several takes after each other at equal loudness, plus a text list with the times. For choosing by ear.

  python listening_file.py choose_1.mp3 ../out/ep05/1_leo_t1.wav ../out/ep05/1_leo_t4.wav"""
import os, subprocess, sys, numpy as np, speech
if len(sys.argv) < 3: raise SystemExit(__doc__)
out = sys.argv[1]; X, L, t = [np.zeros(int(.15 * speech.SR), np.float32)], [], .15
if os.path.exists(out): raise SystemExit("already exists, choose another name: " + out)
for k, f in enumerate(sys.argv[2:]):
    x = speech.rd(f); x = speech.soft(x * 10 ** ((-16 - speech.level(x)) / 20)); L.append(f"{t:6.1f} s  {chr(65 + k)} = {os.path.basename(f)}"); X += [x, np.zeros(int(.7 * speech.SR), np.float32)]; t += len(x) / speech.SR + .7
subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(speech.SR), "-ac", "1", "-i", "-", "-b:a", "192k", out], input=np.concatenate(X).tobytes(), check=True)
open(os.path.splitext(out)[0] + ".txt", "w", encoding="utf8").write("\n".join(L) + "\n"); print("\n".join(L))
