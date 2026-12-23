import re,ast
R={}
for l in open('work/cam6.txt',encoding='utf-8',errors='replace'):
    m=re.match(r'INFO (\d+) cam .*shift \S+ (\[\(.*)',l)
    if m: R[int(m[1])]=ast.literal_eval(m[2])
o=[f for f,v in R.items() if v[3][0]<0]; print(len(R),'frames | Grandma hair max x',max((v[0][1],f) for f,v in R.items()),'| Mei head hair min x',min((v[1][0],f) for f,v in R.items()),'| left tail out',o[:1],o[-1:],'worst',min((v[3][0],f) for f,v in R.items()))
