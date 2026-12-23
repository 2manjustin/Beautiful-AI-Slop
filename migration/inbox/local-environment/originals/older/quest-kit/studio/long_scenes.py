"""Writes the long-scene prompts to the kit (prompts/long/*.txt) and the queue file, and checks every line of script dialogue is used."""
import json, os, re, sys
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit', 'yale-quest-kit')
START = ("First reference image: the restaurant's exact look and Leo's exact look. Second reference image: the exact look of the cast, "
         "left to right Leo, Mom, Nai Nai, Mr. Whitfield. Third reference image: the funny side characters, left to right Gary, Chef Bao, Servo the robot, Mia. Keep the square box heads. Stylized 3D animated family short film, glossy plastic "
         "blocky toy figures, cozy family-run Chinese restaurant, red paper lanterns, red leather booths, dark wood, warm cinematic lighting, "
         "shallow depth of field, smooth camera, 24fps. Fast, funny back-and-forth conversation: somebody is almost always talking. One continuous story in three scenes with clean cuts. ")
END = (" Any pennant on the pillar is navy and reads YALE in large white letters. Leave some empty space in the upper part of the frame. "
       "No captions, no interface panels, no holograms. Sound: natural ambience, every quoted line is spoken out loud, exactly as written, one speaker at a time, no long pauses, no music.")
from scenes_full import S as SCENES
from directing import direct
DONE = {'ep04': {'shot01', 'shot02', 'shot02b'}}
plan = json.load(open(f'{KIT}/series_plan.json', encoding='utf-8')); bad = 0
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()
for ep in plan['episodes']:
    k = f"ep{ep['number']:02}"; cov = {s: a for i, _, sh, a in SCENES if i.startswith(k) for s in sh.split()}
    for s in ep['shots']:
        if s.get('generate') is False or s['id'] in DONE.get(k, ()): continue
        if s['id'] not in cov: print('NOT COVERED', k, s['id']); bad += 1; continue
        for q in re.findall(r'"([^"]+)"', s.get('dialogue', '')):
            if norm(q) not in norm(cov[s['id']]): print('LINE MISSING', k, s['id'], q); bad += 1
os.makedirs(f'{KIT}/prompts/long', exist_ok=True)
md = ['# Long scenes to make next (Higgsfield, Seedance 2.5 Draft, 480p, 16:9, sound on)', '',
      'References for every scene, in this order: `refs/leo_clean.png`, `refs/cast.png`, `refs/cast_funny.png`. Free drafts only.',
      'Quest panels are added afterwards on this computer. About one or two long scenes fit in each 5-hour allowance.', '',
      '| Order | Scene | Length | Script shots | Prompt file |', '|---|---|---|---|---|',
      '| done | ep04_sceneA | 27s | shot01 shot02 shot02b | (made) |']
read = ['# Full script, long talking version','']
for i,s,sh,a in sorted(SCENES): read += [f'## {i} ({s}s)','',a.replace('\n','\n\n'),'']
open(f'{KIT}/LONG_SCRIPT.md','w',encoding='utf-8').write('\n'.join(read))
for n, (i, sec, sh, a) in enumerate(sorted(SCENES), 1):
    p = START.replace('three scenes', 'two scenes' if len(sh.split()) == 2 else 'three scenes') + a.replace("\n"," ") + direct(i) + END
    open(f'{KIT}/prompts/long/{i}.txt', 'w', encoding='utf-8').write(p)
    md.append(f'| {n} | {i} | {sec}s | {sh} | `prompts/long/{i}.txt` |'); print(i, sec, len(p), 'chars')
open(f'{KIT}/AI_VIDEO_QUEUE.md', 'w', encoding='utf-8').write('\n'.join(md) + '\n')
json.dump([dict(id=i,sec=s,shots=h.split(),windows=[[int(a),int(b)] for a,b in re.findall(r'\((\d+)-(\d+)s\)',a)]) for i,s,h,a in sorted(SCENES)],open(f'{KIT}/prompts/long/scenes.json','w'),indent=1)
print('problems:', bad); sys.exit(bad > 0)
