import json,re
T=r'C:\Users\justi\.claude\projects\C--Users-justi-OneDrive-Desktop-AI-slop-for-claude\30842ca1-9271-49fc-8e3e-07c603366ac7\subagents\agent-a7917caeecc72bf0c.jsonl'
best=None
def walk(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
for l in open(T,encoding='utf8'):
    if 'def clip8(gp' not in l: continue
    for t in walk(json.loads(l)):
        m=re.search(r'def clip8\(gp, sign, cup, wall.*?(?=\n\n\ndef clip2\()',t.replace('\r',''),re.S)
        if m: best=m.group(0)
assert best and max(map(len,best.split('\n')))<899, 'cut'
s=open('ep1_moves.py',encoding='utf8').read(); i=s.index('def clip8('); j=s.index('def clip2('); s=s[:i]+best.rstrip()+'\n\n\n'+s[j:]
a='M.look(leo, (-9, 9), g0, .42, 1.)'; assert s.count(a)==1; s=s.replace(a,'M.look(leo, (-10, 11), g0, .42, .32)      # mostly with the eyes: a lifted face burns in the key light\n    ')
s=s.replace('light\n    ; ','light\n    '); open('ep1_moves.py','w',encoding='utf8',newline='\n').write(s); compile(s,'x','exec'); print(best[:120], len(best))
