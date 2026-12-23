"""Episode 1 "Booth Four", timed to the recorded voices: only data. python ep1.py [voices folder] ->  (use rebuild_ep1.sh, it also checks the bleep)
 ep1_full_mix.wav, ep1_music_sfx.wav, ep1_clips/c1..c9.wav, ep1_cues.json
Every cue is (clip, seconds inside the clip). Clip lengths are whole frames at 24 fps."""
import json, os, sys
import sound_kit as K
VOICES = "C:/Users/justi/OneDrive/Desktop/AI slop for claude/story_research/voices/Booth Four"
FRAMES = [142, 218, 156, 252, 178, 252, 199, 132, 120]                 # 5.9 9.1 6.5 10.5 7.4 10.5 8.3 5.5 5.0
START = [sum(FRAMES[:i]) / 24 for i in range(10)]; LENGTH = START[9]
T = lambda clip, s: round(START[clip - 1] + s, 4)
MUTE = {"4_leo": [(9.22, 9.64)]}                            # the f-word, seconds in the recording (same timing in any replacement voice)
VOICE = [("1_leo", 1, .2), ("2_leo", 2, .3), ("3a_leo", 3, .2), ("3b_mom", 3, 3.45), ("4_leo", 4, .3), ("5a_leo", 5, .3), ("5b_leo", 5, 3.85), ("6_leo", 6, .3), ("7_leo", 7, .3), ("9_leo", 9, .2)]

def cues():
    """at most music + one quiet bed + one foreground effect at a time"""
    c = lambda clip, s, snd, gain=0, opts=None, **k: dict(t=T(clip, s), sound=snd, gain=gain, opts=opts or {}, **k)
    m = lambda a, b, fade=0: dict(length=round(b - a + .1, 4)); a, b = MUTE["4_leo"][0]
    return [
        c(1, 0, "music:lofi", 0, m(0, T(3, .5)), cut=T(3, .5)), c(4, 0, "music:boss", 0, m(T(4, 0), T(6, 1.8)), end=T(6, 1.8), fade_out=1.8),
        c(6, 0, "music:piano", -1, dict(m(T(6, 0), T(8, 0)), peak=round(T(7, 6.) - T(6, 0), 4)), cut=T(8, 0), dip=[(T(6, 3.8), T(6, 4.8), -5)]),       # lower around "Grandma"
        c(1, 0, "sizzle", -8, dict(length=6.9), fade_out=1.5, pan=.35), c(1, 0, "hum", -6, dict(length=6.9), fade_out=1.5, pan=-.3),
        c(3, 0, "room", -2, dict(length=7.5, busy=.8, seed=2), fade_in=.2, fade_out=1.), c(9, 0, "room", -6, dict(length=5., busy=0, seed=4), fade_in=.6, fade_out=.3),
        c(2, 0, "pencil", -9, dict(length=8.9, speed=1.25)), c(2, 1.8, "tick", -12), c(2, 5.5, "tick", -12, dict(kind="confirm")),
        c(3, .5, "chime", 0), c(3, .5, "phone", -9, dict(length=1.05), pan=.25), c(3, 2., "phone", -3, dict(length=1.05, seed=2), pan=.25), c(3, 5.9, "alarm", -5),
        c(4, .3 + a, "bleep", -5, dict(length=round(b - a, 3)), censor=True),
        c(5, 0, "printer", -3, dict(length=6.9), pan=-.15), c(5, 3.45, "register", 0, pan=.2),
        c(6, 3., "plate", -5, pan=-.1), c(7, 6., "levelup", -3, dict(key=5, length=1.5), cut=T(8, 0)),
        c(8, 0, "scratch", 4), c(8, 2., "thwap", 5), c(8, 2., "boom", 8), c(8, 4., "slurp", 5),
        c(9, 4.2, "boom", 1, dict(length=.8, pitch=-4), bus="free")]       # after the last word, never ducked

def voices(folder=VOICES):
    V = []
    for i, clip, s in VOICE:
        f = f"{folder}/{i}.wav"
        V.append(dict(id=i, t=T(clip, s), src=f, end=T(clip, FRAMES[clip - 1] / 24), mute=MUTE.get(i)))
    return V

if __name__ == "__main__":
    folder = sys.argv[1] if len(sys.argv) > 1 else VOICES; r = K.mix(cues(), voices(folder), LENGTH, "ep1_full_mix.wav", stems=True); print({k: v for k, v in r.items() if k not in ("audio", "stems")}); b = K.mix(cues(), [], LENGTH, "ep1_music_sfx.wav"); print("without voices", b["lufs"], b["peak"])
    if r["missing"] or r["warnings"]: print("LOOK:", r["missing"], r["warnings"])
    v = r["stems"]["voice"]; K.save("ep1_voices.wav", v)
    os.makedirs("ep1_clips", exist_ok=True); x = r["audio"]
    for i, n in enumerate(FRAMES): s = sum(FRAMES[:i]) * 2000; K.save(f"ep1_clips/c{i + 1}.wav", x[s:s + n * 2000])
    json.dump(dict(folder=folder, fps=24, frames=FRAMES, starts=START, length=LENGTH, voices=[dict(id=i, clip=c, offset=s, t=T(c, s), mute=MUTE.get(i)) for i, c, s in VOICE], cues=[dict(c, clip=max(j for j in range(9) if START[j] <= c["t"] + 1e-6) + 1, offset=round(c["t"] - max(s for s in START if s <= c["t"] + 1e-6), 3)) for c in cues()]), open("ep1_cues.json", "w"), indent=1)
