p='skill/scripts/move_kit.py'; s=open(p,encoding='utf8').read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R('worried sad angry shock squint deadpan focus tired proud manic shout\n','worried sad angry shock squint deadpan focus tired proud manic shout hint smirk_down\n                                                       (faces from cast_faces are not drawn here: see join_faces in S5/studio_build.py)\n')
R('  look(f, target, t, dur=.4)                           target =','  look(f, target, t, dur=.4, amount=.86, head=None, eyes=None)      head = own tilt in degrees (+ down), eyes = (right, up) of the pupils -3..3;  target =')
R('never slides;  turn(f, rot, t)','never slides;  turn_to(f, rot, t)')
R('so letters appear under the pencil\n','so letters appear under the pencil.  Returns an ease name:\n                                                       animate(ink .., ease=that name) keeps ink and tip together;  on_surface(path, root, gap=.004) keeps the tip on a curved page\n')
R('drop(prop, t, to=(x, y))   falls','drop(prop, t, to=(x, y), rest=, rest_z=, bounce=, g=)   falls')
open(p,'w',encoding='utf8',newline='\n').write(s); compile(s,p,'exec'); print('DOC OK')
