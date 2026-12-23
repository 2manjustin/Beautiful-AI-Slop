import json
def sub(f, L):
    s = open(f, encoding='utf-8').read()
    for a, b in L: assert a in s, (f, a[:60]); s = s.replace(a, b)
    open(f, 'w', encoding='utf-8').write(s)
sub('ep1_clips.py', [
 ('wall, stand = W[0], (2.30, 1.75);', 'wall, stand, home = W[0], (2.30 + float(os.environ.get("STEP", ".42")), 1.75), (2.30, 1.75);'),
 ('M.turn_to(gp, -38, 2.45, 1.0);', '''L_ = M.actor(gp).hands["L"]; t_, p_, d_, e_ = L_[-1]; L_[-1] = (t_, dict(p_, arc=Vector((-.45, -.10, 0))), 1.05, "smooth")      # the arm comes down calmly, outside of the cup
    M.walk(gp, home, 2.45, 3.45, face=-38, style="stroll", swing=False);'''),
 ('    for q in "LR": w = dict(keep[q])', '    for q in "LR": on[q]["pole"] = Vector((M.SX[q] * .25, .9, -.55))      # elbows stay beside and behind his ribs\n    for q in "LR": w = dict(keep[q])'),
 ('M.glide(b, 1.28, tuple(d * .34 + V(0, 0, .10)), .62)', 'M.glide(b, 1.28, tuple(d * .24 + V(0, 0, .08)), .62); M.move(cu, "lean", 1.28, -5, .62)'),
])
for f in ('stories/booth_four_60s_before_voices.json','stories/booth_four.json'):
    S=json.load(open(f,encoding='utf-8'))
    def walk(o):
        if isinstance(o,dict):
            t=o.get('title')
            if t=='ORDERS: 14' and o.get('size')==.72: o.update(size=.65,xy=[.198,.285])
            if t=='QUEST: AP CALC': o.update(size=.66,xy=[.75,.158]); print(o)
            if t and t.startswith('FAMILY EXP'): o.update(size=.8); print(o)
            [walk(v) for v in o.values()]
        elif isinstance(o,list): [walk(v) for v in o]
    walk(S); json.dump(S,open(f,'w',encoding='utf-8'),indent=1,ensure_ascii=False)
