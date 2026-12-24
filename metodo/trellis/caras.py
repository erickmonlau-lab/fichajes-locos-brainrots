"""cara de la lamina | cara del modelo, los seis -> CARAS.png ; cuerpos -> CUERPOS.png"""
from PIL import Image
Q=['tung','bal','tral','chi','pat','bom']; C={'tung':(110,20,560,400),'bal':(190,10,650,360),'tral':(190,40,700,560),'chi':(200,10,640,480),'pat':(230,10,600,520),'bom':(260,20,800,470)}
o=Image.new('RGB',(2400,1500),(52,110,235))
def pon(k,x,y,w,h):
    k=k.convert('RGBA'); s=min(w/k.width,h/k.height); k=k.resize((int(k.width*s),int(k.height*s)),3); o.paste(k,(x+(w-k.width)//2,y+(h-k.height)//2),k)
for i,q in enumerate(Q):
    x,y=(i%2)*1200,(i//2)*500; pon(Image.open(q+'.png').crop(C[q]),x,y,590,495); g=Image.open(q+'-fin-cara.png'); b=g.getbbox(); a=C[q]; r=(a[2]-a[0])/(a[3]-a[1]); h=min(b[3]-b[1],int((b[2]-b[0])/r)); pon(g.crop((b[0],b[1],b[2],min(b[3],b[1]+int((b[2]-b[0])/r*1.0)))),x+600,y,590,495)
o.save('CARAS.png'); o=Image.new('RGB',(2400,1700),(52,110,235))
for i,q in enumerate(Q):
    k=Image.open(q+'.png'); pon(k.crop(k.getbbox()),i*400,0,395,600); 
    for f,y,h in(('cuerpo',600,600),('lado',1200,500)): k=Image.open(f'{q}-fin-{f}.png'); pon(k.crop(k.getbbox()),i*400+(0 if f=='cuerpo' else 0),y,395 if f=='cuerpo' else 200,h)
    k=Image.open(f'{q}-fin-atras.png'); pon(k.crop(k.getbbox()),i*400+200,1200,195,500)
o.save('CUERPOS.png')
