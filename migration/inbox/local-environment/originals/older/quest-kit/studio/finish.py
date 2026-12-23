"""Voices + sfx + music for every rendered shot, then installs clips and the expanded plan into the kit."""
import json, glob, os, re, subprocess, wave, array, math, random, shutil, sys
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('audio', exist_ok=True)
KIT = '../kit/yale-quest-kit'; SR = 24000; random.seed(4)
def J(p, d):
    try: return json.load(open(p, encoding='utf-8-sig'))
    except FileNotFoundError: return d
def save(name, f, dur, vol=.5):
    s = array.array('h', (int(32000 * vol * max(-1, min(1, f(i / SR)))) for i in range(int(dur * SR))))
    with wave.open(f'audio/{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(s.tobytes())
S, TAU = math.sin, math.tau
bell = lambda t, f, d=6: 0 if t < 0 else S(TAU * f * t) * math.exp(-t * d) + .3 * S(TAU * 2.01 * f * t) * math.exp(-t * d * 1.6)
arp = lambda ns, gap, d: lambda t: .45 * sum(bell(t - i * gap, n, d) for i, n in enumerate(ns))
nz = lambda: random.uniform(-1, 1)
def sfx():
    save('pop', lambda t: S(TAU * (500 + 2500 * t) * t) * math.exp(-t * 26), .2)
    save('chime', arp([880, 1318], .09, 5), 1.0)
    save('sparkle', arp([1568, 1976, 2349, 3136], .06, 8), .9, .35)
    save('levelup', arp([523, 659, 784, 1047], .1, 4), 1.5)
    save('victory', arp([523, 523, 523, 698, 880, 1047, 1397], .13, 3), 2.4)
    save('boom', lambda t: (S(TAU * (70 - 25 * t) * t) + .25 * nz() * math.exp(-t * 14)) * math.exp(-t * 3), 1.4, .9)
    save('tick', lambda t: (nz() * .5 + S(TAU * 2200 * t)) * math.exp(-t * 130), .08, .45)
    save('heartbeat', lambda t: sum(S(TAU * 55 * (t - o)) * math.exp(-(t - o) * 14) if t > o else 0 for o in (0, .22)), .7, .9)
    save('whoosh', lambda t: nz() * S(math.pi * t / .5) ** 2 * .6, .5, .3)
    save('cheer', lambda t: (nz() * .35 + .12 * sum(S(TAU * f * t + 3 * S(TAU * 5 * t + f)) for f in (420, 530, 660, 790))) * min(1, t * 5) * math.exp(-max(0, t - 1.6) * 1.6) * (.8 + .2 * S(40 * t)), 3.6, .5)
    save('glitch', lambda t: (1 if S(TAU * (90 + 700 * ((int(t * 24) * 37) % 11) / 11) * t) > 0 else -1) * .5, .5, .3)
    save('shatter', lambda t: (nz() * math.exp(-t * 9) + .4 * sum(S(TAU * f * t) for f in (2100, 2900, 3700, 4600)) * math.exp(-t * 6)) * .6, 1.1, .5)
    save('typing', lambda t: nz() * math.exp(-((t * 9 + .3 * S(t * 7)) % 1) * 22) * .7, 2.5, .22)
    # gentle music beds: warm pads + plucks. up = bright, soft = slow
    for name, bpm, ch, oct in (('bed_up', 104, [(262, 330, 392), (220, 262, 330), (175, 220, 262), (196, 247, 294)], 2), ('bed_soft', 66, [(220, 262, 330), (175, 220, 262), (262, 330, 392), (196, 247, 294)], 1), ('bed_tense', 84, [(147, 175, 220), (147, 175, 233), (131, 175, 208), (147, 185, 220)], 1)):
        b = 60 / bpm
        def f(t, b=b, ch=ch, oct=oct):
            bar = int(t / (4 * b)); c = ch[bar % 4]; lt = t - bar * 4 * b; e = min(1, lt * 4) * min(1, (4 * b - lt) * 4)
            pad = sum(S(TAU * n * t) + .4 * S(TAU * n * 1.004 * t) for n in c) * .07 * e + S(TAU * c[0] / 2 * t) * .16 * e
            k = int(t / (b / 2)); return pad + .17 * bell(t - k * b / 2, c[(k * 2 + k // 3) % 3] * oct, 5)
        save(name, f, 10, .5)
VOICE = {'MOM': ('Zira', '+6%', '+4st'), 'NAINAI': ('Zira', '-14%', '-3st'), 'LEO': ('David', '+10%', '+5st'), 'WHITFIELD': ('David', '-12%', '-3st'), 'COOK': ('David', '+0%', '-1st')}
def tts(jobs):
    # SAPI offline voices; pitch character-shaped afterwards with ffmpeg
    json.dump([{'v': 'Microsoft ' + v + ' Desktop', 'r': r, 't': t, 'o': os.path.abspath(o)} for v, r, t, o in jobs], open('audio/jobs.json', 'w', encoding='utf-8'))
    ps = "Add-Type -AssemblyName System.Speech;$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;foreach($j in (Get-Content -Raw -Encoding UTF8 audio/jobs.json|ConvertFrom-Json)){$s.SelectVoice($j.v);$s.Rate=$j.r;$s.SetOutputToWaveFile($j.o);$s.Speak($j.t)};$s.Dispose()"
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True)
P = {'MIA': ('Zira', 2, 1.28), 'MOM': ('Zira', 2, 1.10), 'NAINAI': ('Zira', -1, .90), 'LEO': ('David', 2, 1.24), 'WHITFIELD': ('David', -1, .90), 'COOK': ('David', 1, 1.0)}
BED = {('01', 'shot04'): 'bed_soft', ('02', 'shot03'): 'bed_tense', ('03', 'shot01'): 'bed_tense', ('03', 'shot03'): 'bed_soft', ('03', 'shot03b'): 'bed_soft', ('05', 'shot00'): 'bed_tense', ('05', 'shot01'): 'bed_tense', ('05', 'shot02'): None, ('05', 'shot03b'): 'bed_soft', ('05', 'shot04'): 'bed_soft'}
def main():
    only = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not os.path.exists('audio/bed_up.wav'): sfx()
    if '--sfx' in sys.argv: return
    work, jobs = [], []
    for v in sorted(glob.glob('out/ep*_*.mp4')):
        src, shot = re.match(r'out[\\/]ep(\w+?)_(\w+)\.mp4', v).groups(); ep = src[:2]
        if ep in ('99',) or (only and ep not in only): continue
        ls = []
        for i, l in enumerate(J(f'ep{src}.lines.json', {}).get(shot, [])):
            vc, r, p = P.get(l['who'], P['COOK']); o = f'audio/v_{src}_{shot}_{i}.wav'; jobs.append((vc, r, re.sub(r'\.\.\.', ', ', l['text']), o)); ls.append((o, l['t'], p, l['who']))
        work.append((ep, shot, v, ls, J(f'ep{src}.sfx.json', {}).get(shot, [])))
    tts(jobs)
    def mix(a):
        ep, shot, v, ls, fx = a; dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v]))
        cmd, fl, n = ['ffmpeg', '-v', 'error', '-y', '-i', v, '-f', 'lavfi', '-i', f'anoisesrc=c=brown:a=0.035:r=48000:d={dur}'], ['[1]lowpass=f=700,volume=0.8[a0]'], 2
        def add(f, t, flt):
            nonlocal n; cmd.extend(['-i', f]); fl.append(f'[{n}]{flt},aresample=48000,adelay={int(t * 1000)}:all=1[a{n - 1}]'); n += 1
        b = BED.get((ep, shot), 'bed_up')
        if b: add(f'audio/{b}.wav', 0, f'volume=0.32,afade=t=out:st={dur - .6}:d=0.6')
        for o, t, p, who in ls: add(o, t, f'asetrate=22050*{p},aresample=48000,atempo={1 / p ** .55:.3f},volume=2.1')
        for s in fx:
            if os.path.exists(f"audio/{s['s']}.wav"): add(f"audio/{s['s']}.wav", s['t'], 'volume=0.8')
            else: print('unknown sfx', s)
        fl.append(''.join(f'[a{i}]' for i in range(n - 1)) + f'amix=inputs={n - 1}:normalize=0:duration=longest,alimiter=limit=0.9,apad,atrim=0:{dur},aformat=channel_layouts=stereo[a]')
        o = f'{KIT}/clips/ep{ep}/{shot}.mp4'; os.makedirs(os.path.dirname(o), exist_ok=True)
        assert not (ep == '01' and shot == 'shot01')
        r = subprocess.run(cmd + ['-filter_complex', ';'.join(fl), '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(dur), o], capture_output=True, text=True)
        print('mixed' if not r.returncode else 'FAILED ' + r.stderr[-400:], ep, shot, round(dur, 1))
    with ThreadPoolExecutor(8) as x: list(x.map(mix, work))
    plan = json.load(open(f'{KIT}/series_plan.json', encoding='utf-8'))
    for e in plan['episodes']:
        for src in (f"{e['number']:02}", f"{e['number']:02}b"):
            x = J(f'ep{src}.extra.json', None)
            if not x or any(s['id'] == x['shot']['id'] for s in e['shots']) or not os.path.exists(f"{KIT}/clips/ep{e['number']:02}/{x['shot']['id']}.mp4"): continue
            i = 0 if not x.get('after') else next(i for i, s in enumerate(e['shots']) if s['id'] == x['after']) + 1
            x['shot']['characters'] = [c for c in x['shot'].get('characters', []) if c in plan['characters']]
            e['shots'].insert(i, x['shot'])
        print(e['number'], [s['id'] for s in e['shots']])
    json.dump(plan, open(f'{KIT}/series_plan.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
main()
