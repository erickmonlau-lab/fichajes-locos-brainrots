"""recorta un personaje de la lamina objetivo -> trellis/<id>.png con fondo transparente"""
import sys,os; import numpy as np; from PIL import Image; from scipy import ndimage as nd
A=os.path.dirname(os.path.abspath(__file__)); a=Image.open(A+'/../../imagenes/OBJETIVO-lamina-erick.jpg').convert('RGB'); s=a.width/2000
C={'tung':(180,25,490,628),'bal':(830,30,1170,628),'tral':(1490,30,1840,628),'chi':(150,750,505,1340),'pat':(830,745,1170,1340),'bom':(1370,745,1960,1340)}
for q in sys.argv[1:]:
    k=np.asarray(a.crop([int(v*s) for v in C[q]])).astype(float); r,g,b=k[...,0],k[...,1],k[...,2]
    sat=(b-r)/(b+1); fondo=(sat>(.66 if q=='tral' else .52))&(b>70)            # azul puro del fondo; el tiburon es mucho mas gris
    e,n=nd.label(fondo); t=nd.sum(fondo,e,range(1,n+1)); fondo=np.isin(e,1+np.where(t>60)[0]); fig=nd.binary_opening(~fondo,iterations=1); e,n=nd.label(fig); t=nd.sum(fig,e,range(1,n+1)); fig=e==1+np.argmax(t)
    fig=nd.binary_erosion(fig,iterations=1); al=np.clip(nd.gaussian_filter(fig.astype(float),.8),0,1)
    lim=np.maximum(r,g)*1.08; borde=nd.binary_dilation(~fig,iterations=3)&(q not in('tral',)); b=np.where(borde,np.minimum(b,lim),b)
    o=Image.fromarray(np.dstack([r,g,b,al*255]).clip(0,255).astype(np.uint8)); o=o.resize((o.width*2,o.height*2),3); o.save(f'{A}/{q}.png'); print(q,o.size,round(fig.mean(),3))
