import sys,json,re,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from scenes_full import S
ST={'mom_window','leo_pillar','leo_laptop','leo_closeup','family_booth','whitfield_leo_tea','whitfield_leo_seated','nainai_whitfield_leo','gary_door','bao_window','servo_floor','mia_table','leo_gym','leo_dorm','last',None}
bad=0
for i in sys.argv[1:] or [s[0] for s in S]:
    e=[]; src=next(s[3] for s in S if s[0]==i); f=f'{H}/local_scenes/{i}.json'
    if not os.path.exists(f): print(i,'MISSING'); bad=1; continue
    sh=json.load(open(f,encoding='utf-8'))['shots']; nm=lambda x:re.sub(r'[^a-z0-9]+',' ',x.lower()).strip()
    q=[nm(x) for x in re.findall(r'"([^"]+)"',src)]; g=[nm(x) for s in sh for x in re.findall(r'"([^"]+)"',s['action'])]
    if q!=g: e.append('dialogue differs: missing %s extra %s (or order)'%([x for x in q if x not in g],[x for x in g if x not in q]))
    t=sum(s['sec'] for s in sh)
    if not 4<=len(sh)<=8: e.append(f'{len(sh)} shots')
    if not 26<=t<=34: e.append(f'total {t}s')
    P=[s['part'] for s in sh]
    if P!=sorted(P) or P[0]!=1 or set(P)!=set(range(1,len(re.findall(r'Scene \d \(',src))+1)): e.append(f'parts {P}')
    if sh[0]['start']=='last': e.append('first shot cannot start from last')
    for k,s in enumerate(sh,1):
        w=len(s['action'].split()); sp=sum(len(x.split()) for x in re.findall(r'"([^"]+)"',s['action']))
        if s['start'] not in ST: e.append(f'shot {k} start {s["start"]}')
        if not isinstance(s['sec'],int) or not 3<=s['sec']<=8: e.append(f'shot {k} sec')
        if not 40<=w<=125: e.append(f'shot {k} {w} words')
        if sp*.36>s['sec']: e.append(f'shot {k}: {sp} spoken words do not fit {s["sec"]}s')
        o=re.sub(r'"[^"]+"','',s['action'])
        if re.search(r'\b(Leo|Mom|Nai Nai|Whitfield|Gary|Bao|Servo|Mia)\b',o): e.append(f'shot {k} uses a name outside quotes')
    print(i,'OK' if not e else e,f'{len(sh)} shots {t}s'); bad|=bool(e)
sys.exit(bad)
