import sys, os; os.environ["NOM"]="1"
src=open("c2.py",encoding="utf-8").read().replace("\nmain()\n","\n"); i=src.index("    lanes(B, G, ch, top)\n"); src=src[:i]+"    return S,B,G,ch,top\n"+src[src.index("def bvh(objs):")-1:]; __file__=os.path.abspath("c2.py"); exec(compile(src,"c2x","exec"))
S,B,G,ch,top=build(); A.upd(); T2=S["tables"]["e2"]; q=[o_.matrix_world@v.co for o_ in ms([T2["obj"]]) for v in o_.data.vertices]; print("MAP table",[round(v,2) for v in (min(p.x for p in q),max(p.x for p in q),min(p.y for p in q),max(p.y for p in q))],"cup",[round(v,2) for v in B["props"]["cup0"].dimensions])
ob=[o for g in G.values() for o in ms([g["f"].root])+ms([g["phone"]])]+ms([ch])+pick("lantern"); bt=EP.tree(ob); o=B["props"]["cup0"]; l0=o.location.copy(); s0=o.scale.copy()
for tp in (2.0,1.7):
    for m in (1.1,1.0):
        print("MAP top",tp,"fat",m)
        for x in [11.9+.1*i for i in range(16)]:
            L=""
            for y in [.0+.1*j for j in range(17)]:
                hit=[]
                for k in range(12):
                    o.location=(x,y,l0.z+.02+tp*k/11); o.scale=s0*m; o.rotation_euler=(rad(13)*(k>0)*(-1)**k,0,0); bpy.context.view_layer.update()
                    if EP.tree(ms([o])).overlap(bt): hit.append(k)
                L+=" ." if not hit else "%2d"%hit[0]
            print("MAP %.1f"%x,L)
