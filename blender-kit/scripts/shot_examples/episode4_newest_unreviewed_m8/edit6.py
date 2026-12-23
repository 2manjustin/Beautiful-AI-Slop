p="c8m.py"; s=open(p,encoding="utf-8").read()
i=s.index('        A.zero(f); m = A.M(f); print("chest"'); j=s.index('        for q, u in (("a", .78)')
s=s[:i]+'''        x = .60
        while x < 1.3:      # frozen in shock, both hands upright before the chest, as close as they fit side by side; from there they fly up without crossing Leo
            A.zero(f); m = A.M(f); [A.arm(f, s, (x, -(m.fr + en("SY", .40) * m.L), m.sz - en("SZ", .34) * m.L), (0, -.12, 1), (0, -1, .1), (1.2, .3, -.7), "flat") for s in "RL"]; C4.hands_out(f); A.upd(); n_ = len(tree(ms([f.elbows["L"]])).overlap(tree(ms([f.elbows["R"]]))))
            if not n_: break
            x += .05
        look(n, f); z["still"] = A.snap(f); print("chest", round(x, 2), "arms into each other", n_, "with Customer 1", len(tree(ms([f.root])).overlap(tree(ms([G["angry1"].root])))))
'''+s[j:]
s=s.replace('angry3=.06)','angry3=.03)'); compile(s,p,"exec"); open(p,"w",encoding="utf-8").write(s)
