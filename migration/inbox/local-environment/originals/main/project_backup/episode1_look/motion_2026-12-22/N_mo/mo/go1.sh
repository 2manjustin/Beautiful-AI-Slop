P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe; export BRICK_GPU=1
bash ../cpu.sh $P clip1_final.py mo/c1.blend 2>&1 | grep "rror\|drivers\|px/frame" | cut -c1-190; bash ../cpu.sh $P mo/pierce.py mo/c1.blend 1 132 3 2>&1 | grep "^f \|rror:"; bash ../cpu.sh $P ride_ep1.py mo/c1.blend mo/c1_ride.blend 1 2>&1 | grep "MOVE\|SAVED\|rror:" | cut -c1-400
rm -rf mo/z mo/zg; bash ../gpu.sh $P clip_f1.py render mo/c1_ride.blend mo/z 1080 32 118 118 1 2>&1 | grep "REND\|rror:"
$P - <<'E2'
import finish_kit as FK
from PIL import Image
import numpy as np
FK.finish('mo/z/0118.png','mo/z/g.png',look='day'); a=Image.open('mo/z/g.png').convert('RGB'); b=Image.open('../S1/final/1.png').convert('RGB'); S=Image.new('RGB',(1640,1457)); S.paste(a.resize((820,1457)),(0,0)); S.paste(b.resize((820,1457)),(820,0)); S.save('mo/look.jpg',quality=93)
for n,q in (('mine',a),('S1',b)): x=np.asarray(q).astype(float).max(-1); print(n, 'mean %.1f  >245 %.2f %%'%(np.asarray(q).mean(), (x>245).mean()*100))
E2
echo GO1-END
