# bash todo3d.sh ids...  : ligero + proyeccion + montaje + hoja comparativa
P="${PY:-python}"; B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.3/blender.exe}"
una(){ q=$1; { [ -n "$SOLOTEX" ] || "$B" -b --python ligero.py -- $q; "$P" proyecta.py $q; "$B" -b --python monta.py -- $q; } > l-$q.log 2>&1; grep "PIEZA\|Error\|flujo\|proyectado\|, line" l-$q.log | grep -v HIP | sed "s/^/$q: /"
python - $q <<'Y'
import sys; from PIL import Image
q=sys.argv[1]; o=Image.new('RGB',(2900,900),(52,110,235)); C={'tung':.33,'bal':.29,'tral':.36,'chi':.36,'pat':.38,'bom':.36}[q]
def pon(k,x,w,h=900):
    k=k.convert('RGBA'); k=k.crop(k.getbbox()); s=min((w-10)/k.width,(h-10)/k.height); k=k.resize((max(1,int(k.width*s)),int(k.height*s)),3); o.paste(k,(x+(w-k.width)//2,5),k)
r=Image.open(q+'.png'); b=r.getbbox(); r=r.crop(b); pon(r,0,460); pon(Image.open(q+'-fin-cuerpo.png'),460,460); pon(Image.open(q+'-fin-lado.png'),920,400,500); pon(Image.open(q+'-fin-atras.png'),1320,380,500)
c=r.crop((0,0,r.width,int(r.height*C))); c=c.crop(c.getbbox()); pon(c,1700,600); g=Image.open(q+'-fin-cara.png'); pon(g,2300,600); o.save(q+'-final.png')
Y
}
n=0; for q in "$@"; do una $q & n=$((n+1)); [ $((n%2)) = 0 ] && wait; done; wait
