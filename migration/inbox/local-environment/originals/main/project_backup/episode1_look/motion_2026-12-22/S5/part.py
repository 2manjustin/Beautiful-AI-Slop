"""python part.py c4c 1,13,30: finishes a few final frames of a clip that is still rendering and sets them beside its still -> work/<clip>_part.jpg"""
import sys, json, os, shutil
import studio_post as PO
if __name__ == '__main__':
    c = sys.argv[1]; C = open(f'work/ix_{c}.txt').read().strip(); P = json.load(open('stories/booth_four_studio/plan.json', encoding='utf-8')); s = next(q for q in P['shots'] if q['id'] == c); O = json.load(open('stories/booth_four_studio/overlay.json', encoding='utf-8'))[c]; d = f'work/part_{c}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d + '/raw')
    from PIL import Image; import finish_kit as K, inspect
    F = [int(x) for x in sys.argv[2].split(',')]; I = []; shutil.copy(f'work/{C}/track.json', d)
    top = max(F); have = sorted(int(f[:4]) for f in os.listdir(f'work/{C}/final')); [shutil.copy(f'work/{C}/final/{f:04d}.png', f'{d}/raw/{f:04d}.png') for f in have if f <= top]
    PO.finish(d + '/raw', d + '/done', O['panels'], s['mood'], O['subs'], 24)
    I = [Image.open(f'{d}/done/{f:05d}.png').convert('RGB').resize((540, 960)) for f in F] + [Image.open(f'../S1/final/{c[1:]}.png').convert('RGB').resize((540, 960))]
    S = Image.new('RGB', (540 * len(I), 960)); [S.paste(i, (540 * k, 0)) for k, i in enumerate(I)]; S.save(f'work/{c}_part.jpg', quality=90); print('PART', c, F)
