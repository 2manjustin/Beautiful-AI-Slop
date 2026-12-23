"""verify.py TEST|final : the finished file against the plan, version 2, the mix and the captions"""
import os, sys, subprocess, json, re, numpy as np
import build as B
T = sys.argv[1] == "TEST"; O = B.A if T else os.environ.get("EP1_OUT", "D:/AI slop for claude/samples/ep1_clips_v3"); F = O + ("/TEST_episode1_v3_standin.mp4" if T else "/episode1_full_v3.mp4"); SRT = O + ("/TEST_episode1_v3.srt" if T else "/episode1_full_v3.srt"); W, H = 270, 480
run = lambda *a: subprocess.run([str(x) for x in a], capture_output=True, text=True, encoding="utf-8")
print(run("ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate,nb_frames,duration,sample_rate,pix_fmt,color_space:format=duration,size", "-of", "compact", F).stdout.strip())
r = run("ffmpeg", "-v", "error", "-i", F, "-f", "null", "-"); print("decodes:", "ok" if not r.stderr else r.stderr[:300])
b = open(F, "rb").read(200000); print("faststart:", b.find(b"moov") != -1 and (b.find(b"mdat") == -1 or b.find(b"moov") < b.find(b"mdat")))
def dec(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W, 3)
X = dec(F); print("frames", len(X), "plan", B.TOTAL, "OK" if len(X) == B.TOTAL else "WRONG"); m = X.reshape(len(X), -1).mean(1); print("darkest frame", int(m.argmin()) + 1, "mean %.1f" % m.min(), "| black frames", int((m < 8).sum()))
d = np.array([np.abs(X[f].astype(np.int16) - X[f - 1]).mean() for f in range(1, len(X))]); same = [f for f, v in enumerate(d, 2) if v < .02]; print("frames equal to the one before:", len(same), [(next(i for i in reversed(B.IDS) if B.START[i] < f), f) for f in same][:40])
for i in B.IDS:
    v = dec(f"episode_v2/{i}.mkv"); a = X[B.START[i]:B.START[i] + B.N[i]]; n = min(len(v), len(a)); e = np.abs(a[:n].astype(np.int16) - v[:n]).max(3); e[:, 260:400] = 0; q = e.reshape(n, -1); print(f"{i:4} {len(a)} frames | against version 2 outside the caption band: mean {q.mean():.2f} worst frame {q.mean(1).max():.2f} (f{q.mean(1).argmax() + 1}) largest {q.max()}")
r = run("ffmpeg", "-hide_banner", "-i", F, "-af", "ebur128=peak=true", "-f", "null", "-").stderr; print("sound:", re.findall(r"I:\s+\S+ LUFS", r)[-1], re.findall(r"Peak:\s+\S+ dBFS", r)[-1])
def pcm(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(float)
a, w = pcm(F), pcm(B.MIX + "/ep1_full_mix.wav"); n = min(len(a), len(w)); print("sound length", len(a) / 8000, "mix", len(w) / 8000, "picture", len(X) / 24, "| same sound as the mix, correlation %.5f" % np.corrcoef(a[:n], w[:n])[0, 1])
norm = lambda s: re.sub(r"\s+", " ", s).strip(); mine = [norm(x) for x in re.findall(r"-->.*\n(.+)", open(SRT, encoding="utf-8").read())]; his = [norm(x) for x in re.findall(r"-->.*\n(.+)", open(B.MIX + "/episode1.srt", encoding="utf-8").read())]; print("srt entries", len(mine), "sound helper's", len(his), "| same words:", " ".join(mine) == " ".join(his)); print("  " + " / ".join(mine))
for i in B.IDS:
    try: g = json.load(open(f"{B.A}/w/{i}" + ("_TEST" if B.frames(i, True)[2] else "") + "/gate.json")); print(i, "gate", g["fails"] or "ok", "| remarks", g["remarks"])
    except FileNotFoundError as e: print(i, e)
