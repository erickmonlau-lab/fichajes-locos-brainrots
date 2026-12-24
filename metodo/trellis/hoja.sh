# bash hoja.sh <id> [semilla]
S=${2:-42}; "${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}" -b --python ver3d.py -- $1 $S 2>&1 | grep -i "error\|Traceback" | grep -v HIP
python - $1 <<'P'
import sys; from PIL import Image
q=sys.argv[1]; o=Image.new('RGB',(2600,800),(52,110,235))
def pon(f,x,w):
    k=Image.open(f).convert('RGBA'); k=k.crop(k.getbbox()); s=min((w-10)/k.width,790/k.height); k=k.resize((int(k.width*s),int(k.height*s)),3); o.paste(k,(x+(w-k.width)//2,5),k)
for f,x,w in((q+'.png',0,500),(q+'-v0.png',500,500),(q+'-v1.png',1000,500),(q+'-v2.png',1500,500),(q+'-v3.png',2000,600)): pon(f,x,w)
o.save(q+'-hoja.png')
P
