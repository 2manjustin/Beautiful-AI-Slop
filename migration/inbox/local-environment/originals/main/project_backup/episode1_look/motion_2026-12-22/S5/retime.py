import json
S=json.load(open('stories/booth_four_60s_before_voices.json',encoding='utf-8')); F=24
OLD={'1':0,'2':5.5,'3':13,'4':19.5,'5':27.5,'6':34.5,'7':42.5,'8':50,'9':55.5}; LEN={'1':142,'2':218,'3':156,'4':252,'5':178,'6':252,'7':199,'8':132,'9':120}
SUB={'3':{'c3a':(0,76),'c3b':(76,156)},'4':{'c4a':(0,84),'c4b':(84,132),'c4c':(132,252)}}
NEW={}; t=0
for k,n in LEN.items(): NEW[k]=t; t+=n
print({k:round(v/F,3) for k,v in NEW.items()},'total',t/F)
def sec(x): m,s=x.split(':'); return int(m)*60+float(s)
def out(x): return f"{int(x//60)}:{x%60:06.3f}"
VO={'1_leo':.2,'2_leo':.3,'3a_leo':.2,'3b_mom':3.45,'4_leo':.3,'5a_leo':.3,'5b_leo':3.85,'6_leo':.3,'7_leo':.3,'9_leo':.2}      # = S7/ep1_cues.json
for c in S['scenes']:
    for x in c['shots']:
        k=x['id'][1]; a,b=SUB.get(k,{}).get(x['id'],(0,LEN[k])); x['time']=[out((NEW[k]+a)/F),out((NEW[k]+b)/F)]
        for l in x.get('lines',[]): l.pop('until',None); l['time']=out(NEW[k]/F+VO[l['id']])
        for q in x.get('sfx',[]):
            o=sec(q['time'])-OLD[k]; q['time']=out(NEW[k]/F+o); p=q.get('opts') or {}
            if q['sfx'] in('wok sizzle','neon hum'): p['length']=6.9
            if q['sfx']=='pencil scratching': p['length']=9.0
            if 'printer' in q['sfx']: p['length']=6.7
            if q['sfx']=='room' and k=='9': p['length']=5.0
            if 'cut' in p: p['cut']=round((NEW[k]+LEN[k])/F,3)
            if 'bleep' in q['sfx']: q['time']=out(NEW[k]/F+VO['4_leo']+9.22); p['length']=.42
m=S['music']; f=lambda k,o: round(NEW[k]/F+o,3)
m[0]['t1']=f('3',.5); m[1].update(t0=f('4',0),t1=f('6',1.8)); m[2].update(t0=f('6',0),t1=f('8',0),peak=f('7',6.0))

for c in S['scenes']:
    for x in c['shots']:
        if x['id'] in ('c4a','c4b','c4c','c5','c6','c8'): x['clip']=x['id'][1:]
S['length']=round(t/F,3); S.pop('voice_pitch',None)
json.dump(S,open('stories/booth_four.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
s=open('studio_voices.py',encoding='utf-8').read(); s=s.replace('GUIDE = re.compile(r"guide|^tone", re.I)','GUIDE = re.compile(r"guide|^tone|all_lines|original", re.I)'); open('studio_voices.py','w',encoding='utf-8').write(s)
