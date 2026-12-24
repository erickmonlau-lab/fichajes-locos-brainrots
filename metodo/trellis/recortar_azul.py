"""tiburon: ajusta el degradado del fondo y se queda con lo que se aparta de el"""
import os,numpy as np; from PIL import Image; from scipy import ndimage as nd
A=os.path.dirname(os.path.abspath(__file__)); a=Image.open(A+'/../../imagenes/OBJETIVO-lamina-erick.jpg').convert('RGB'); s=a.width/2000
k=np.asarray(a.crop([int(v*s) for v in(1450,20,1880,632)])).astype(float); H,W=k.shape[:2]; y,x=np.mgrid[0:H,0:W]; x=x/W*2-1; y=y/H*2-1
B=np.stack([x**i*y**j for i in range(7) for j in range(7-i)],-1); r,g,b=k[...,0],k[...,1],k[...,2]; seg=((b-r)/(b+1)>.74)&(b>120)&~nd.binary_dilation((b-r)/(b+1)<.6,iterations=6)
m=seg.copy()
for _ in range(4):
    c=np.linalg.lstsq(B[m],k[m],rcond=None)[0]; d=np.sqrt(((k-B@c)**2).sum(-1)); m=seg&(d<14)
sombra=(g<88)&(b>95)&((b-r)/(b+1)>.72)&(y>.80)&((x>-.09)&(x<.16)|(y>.90)&(x<-.09)|(x>.44)); fig=(d>30)&~sombra; fig=nd.binary_closing(nd.binary_opening(fig,iterations=2),iterations=3); e,n=nd.label(fig); t=nd.sum(fig,e,range(1,n+1)); fig=nd.binary_erosion(e==1+np.argmax(t),iterations=2)
h,n=nd.label(~fig); t=nd.sum(~fig,h,range(1,n+1)); fig|=np.isin(h,1+np.where(t<120)[0])
al=np.clip(nd.gaussian_filter(fig.astype(float),.8),0,1); o=Image.fromarray(np.dstack([k,al*255]).clip(0,255).astype(np.uint8)); o=o.resize((W*2,H*2),3); o.save(A+'/tral.png'); f=Image.new('RGB',o.size,(230,60,200)); f.paste(o,(0,0),o); f.resize((W,H)).save(A+'/../out/RECORTE-tral.png')
