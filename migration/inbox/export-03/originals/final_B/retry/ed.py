def sub(p,prs):
    s=open(p,encoding="utf-8").read()
    for a,b in prs:
        assert s.count(a)>=1,(p,a); s=s.replace(a,b)
    open(p,"w",encoding="utf-8").write(s)
