"""LAMINA-3D.png: por personaje, referencia | modelo (cuerpo) y referencia | modelo (cara)"""
from PIL import Image,ImageDraw,ImageFont
Q=[('tung','Tung Tung Tung Sahur'),('bal','Ballerina Cappuccina'),('tral','Tralalero Tralala'),('chi','Chimpanzini Bananini'),('pat','Brr Brr Patapim'),('bom','Bombardiro Crocodilo')]
C={'tung':(110,20,560,400),'bal':(190,10,650,360),'tral':(190,40,700,560),'chi':(200,10,640,480),'pat':(230,10,600,520),'bom':(260,20,800,470)}
W,H=1500,900; o=Image.new('RGB',(W*2,H*3),(38,92,215)); D=ImageDraw.Draw(o); f=ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',34); g=ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',24)
def pon(k,x,y,w,h):
    k=k.convert('RGBA'); s=min(w/k.width,h/k.height); k=k.resize((int(k.width*s),int(k.height*s)),3); o.paste(k,(x+(w-k.width)//2,y+(h-k.height)//2),k)
for i,(q,n) in enumerate(Q):
    x,y=(i%2)*W,(i//2)*H; D.rectangle((x+6,y+6,x+W-6,y+H-6),outline=(20,50,140),width=4); D.text((x+30,y+16),n,font=f,fill='white')
    for t,a in(('Tu referencia',30),('Modelo 3D',420),('Tu referencia',840),('Modelo 3D',1170)): D.text((x+a,y+66),t,font=g,fill=(200,222,255) if t[0]=='T' else (255,222,90))
    r=Image.open(q+'.png'); pon(r.crop(r.getbbox()),x+15,y+100,390,780); k=Image.open(q+'-fin-cuerpo.png'); pon(k.crop(k.getbbox()),x+415,y+100,390,780)
    c=C[q]; pon(r.crop(c),x+820,y+100,325,780); k=Image.open(q+'-fin-cara.png'); b=k.getbbox(); a=(c[2]-c[0])/(c[3]-c[1]); h=min(b[3]-b[1],int((b[2]-b[0])/a)); w=int(h*a); m=(b[0]+b[2])//2; pon(k.crop((m-w//2,b[1],m+w//2,b[1]+h)),x+1160,y+100,325,780)
o.save('LAMINA-3D.png')
