def sub(p, a, b):
    s = open(p, encoding="utf-8").read(); assert s.count(a) == 1, (p, a, s.count(a)); open(p, "w", encoding="utf-8").write(s.replace(a, b))
sub("m7/shots3.py", 'M.move(leo, "pitch", .2, 4, .9); M.move(leo, "lean", .2, 3, .9)\n    if "mom" in X: mom', 'M.move(leo, "lean", -1, -6, .001); M.move(leo, "pitch", .2, 4, .9)\n    if "mom" in X: mom')
s = open("m7/ep3_motion.py", encoding="utf-8").read(); i = s.index("def clip9r("); j = s.index("\nACT = {", i); b = s[i:j]; a = 'M.move(leo, "lean", sd, 3, .9)'; assert b.count(a) == 1
open("m7/ep3_motion.py", "w", encoding="utf-8").write(s[:i] + b.replace(a, 'M.move(leo, "lean", -1, -5, .001)') + s[j:])
