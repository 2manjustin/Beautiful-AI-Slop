P=/c/Users/justi/.cache/brick-sitcom/venv/Scripts/python.exe
for f in 1 40 72 103 118 132; do bash ../gpu.sh $P clip_f1.py render mo/c1.blend mo/z 1080 32 $f $f 1 2>&1 | grep "rror:"; done; $P clip_f1.py grade mo/z mo/zg
$P - <<'E2'
from PIL import Image
S=Image.new('RGB',(2100,1106))
for i,f in enumerate((1,40,72,103,118,132)): S.paste(Image.open(f'mo/zg/{f:04d}.png').crop((0,850,1080,1700)).resize((700,551)),(700*(i%3),553*(i//3)))
S.save('mo/look.jpg',quality=92); print("LOOK")
E2
