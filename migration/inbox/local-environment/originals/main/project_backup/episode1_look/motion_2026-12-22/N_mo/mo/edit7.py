p='skill/scripts/move_kit.py'; s=open(p,encoding='utf8').read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
R('"hint": (0., .32, .45, .55, 0., 0., 0.),','"hint": (0., .32, .45, .55, .34, -.6, 0.), "smirk_down": (0., .45, .75, 1., .34, -.6, 0.),'); R('"hint": "smirk"','"hint": "smirk", "smirk_down": "smirk"'); open(p,'w',encoding='utf8',newline='\n').write(s)
q='ep1_moves.py'; s=open(q,encoding='utf8').read(); i=s.index('def clip1('); j=s.index('def clip8('); c=s[i:j]
c=c.replace('eyes=(1.3, -2.9)','eyes=(1.8, -4.2)').replace('eyes=(1.6, -2.4)','eyes=(2., -3.6)')
for a,b in (('g0, .42, .55, head=12)','g0, .42, .40, head=15)'),('M.expr(leo, "smirk", g0 + .28, .40);','M.expr(leo, "smirk", g0 + .10, .34); M.expr(leo, "smirk_down", g1 + .05, .30); M.expr(leo, "smirk", 5.0, .35);')): assert c.count(a)==1,a; c=c.replace(a,b)
s=s[:i]+c+s[j:]; open(q,'w',encoding='utf8',newline='\n').write(s); print('OK')
