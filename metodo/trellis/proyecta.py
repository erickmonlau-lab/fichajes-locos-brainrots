"""pasa los rasgos y colores de la lamina a la textura: python proyecta.py <id>"""
import sys,os,json,time; import numpy as np,cv2; from scipy.spatial import cKDTree; from camara import carga,proy
A=os.path.dirname(os.path.abspath(__file__)); q=sys.argv[1]; t0=time.time(); E=2      # la lamina recortada va a 2x de la que uso la camara
fr=f'{A}/{q}-nitida.png'; fr=fr if os.path.exists(fr) else f'{A}/{q}.png'; ref=cv2.imread(fr,-1).astype('f4')/255; S=ref.shape[0]/cv2.imread(f'{A}/{q}.png',-1).shape[0]; esc=E*1.; p=np.array(json.load(open(f'{A}/{q}-cam.json')))
rb=cv2.imread(f'{A}/{q}.png',-1).astype('f4')/255; H,W=rb.shape[:2]; M=rb[...,3]>.6
# lamina a 3x, nitida
if ref.shape[0]==rb.shape[0]:
    ref=cv2.resize(rb,None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4).clip(0,1); ref[...,:3]=(ref[...,:3]+.7*(ref[...,:3]-cv2.GaussianBlur(ref[...,:3],(0,0),3.2))).clip(0,1)
OJ={'tung':[(305,220,44,42),(438,220,47,44)],'bal':[(338,180,60,48),(468,172,60,48)],'chi':[(402,221,24,21),(503,223,21,21)],'pat':[(354,214,21,18),(449,213,25,18)],'tral':[(513,316,19,19)],'bom':[]}[q]
yy,xx=np.mgrid[0:H,0:W].astype('f4'); ojo=np.zeros((H,W),'f4')
for a,b,c,d in OJ: ojo=np.maximum(ojo,np.clip((1.08-np.hypot((xx-a)/c,(yy-b)/d))/.12,0,1))
v,f,at=carga(q); rnd=np.random.RandomState(0); tri=v[f]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1); n=9_000_000; i=rnd.choice(len(f),n,p=ar/ar.sum()); u=rnd.rand(n,2); u=np.where((u.sum(1)>1)[:,None],1-u,u); w=np.stack([1-u.sum(1),u[:,0],u[:,1]],1); P=(tri[i]*w[...,None]).sum(1); C=(at[f[i],:3]*w[...,None]).sum(1)
x,y,d=proy(p,P); xi=np.clip((x*E+E/2-.5).round().astype(int),0,W-1); yi=np.clip((y*E+E/2-.5).round().astype(int),0,H-1); o=np.argsort(-d); G=np.zeros((H,W,3),'f4'); Z=np.full((H,W),9.,'f4'); PO=np.zeros((H,W,3),'f4'); m=np.zeros((H,W),bool); G[yi[o],xi[o]]=C[o]; Z[yi[o],xi[o]]=d[o]; PO[yi[o],xi[o]]=P[o]; m[yi[o],xi[o]]=1
print('raster',round(time.time()-t0),'hueco',round((~m&M).sum()/M.sum(),3))
Z=cv2.erode(Z,np.ones((3,3)))        # z minima local
# flujo optico: coloca cada rasgo de la lamina en su sitio exacto del modelo
def gris(a,mm):
    g=cv2.cvtColor((a.clip(0,1)*255).astype('u1'),cv2.COLOR_RGB2GRAY); g=np.where(mm,g,0).astype('u1'); return cv2.createCLAHE(3.,(12,12)).apply(g)
R=rb[...,2::-1]; g0,g1=gris(cv2.GaussianBlur(G,(0,0),1.),m),gris(R,M); D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); D.setFinestScale(1); D.setVariationalRefinementAlpha(40.); D.setVariationalRefinementIterations(10); fl=D.calc(g0,g1,None); am=(m&M).astype('f4'); am=cv2.erode(am,np.ones((7,7))); dt=cv2.GaussianBlur(np.abs(cv2.Laplacian(cv2.GaussianBlur(g1.astype('f4'),(0,0),2),cv2.CV_32F)),(0,0),6); am=am*(.02+dt/(dt.max()+1e-6))
SG=16; md=[cv2.medianBlur(fl[...,i].astype('f4'),5) for i in(0,1)]; fl=np.stack(md,-1); fl=cv2.GaussianBlur(fl*am[...,None],(0,0),SG)/(cv2.GaussianBlur(am,(0,0),SG)[...,None]+1e-6); mag=np.linalg.norm(fl,axis=-1); fl*=np.minimum(1,28/(mag+1e-6))[...,None]; print('flujo px, percentiles',np.percentile(mag[m&M],[50,90,99]).round(1))
yy,xx=np.mgrid[0:H,0:W].astype('f4'); alin=cv2.remap(rb,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC)
cv2.imwrite(f'{A}/{q}-alin.png',(np.hstack([R*M[...,None],G,alin[...,2::-1]*alin[...,3:]]).clip(0,1)[...,::-1]*255).astype('u1'))
# tabla de color: del color generado al de la lamina, aprendida donde se ven los dos
dentro=cv2.erode((m&(alin[...,3]>.95)).astype('u1'),np.ones((9,9)))>0; gx=cv2.GaussianBlur(G,(0,0),4)[dentro]; rx=cv2.GaussianBlur(alin[...,2::-1],(0,0),4)[dentro]; j=rnd.choice(len(gx),min(60000,len(gx)),replace=False); rasgo=lambda c,p:np.concatenate([c,np.stack([np.abs(p[:,0])*.30,p[:,2]*.42],1)],1); arbol=cKDTree(rasgo(gx[j],PO[dentro][j])); rx=rx[j]; gj=gx[j]
def corrige(c,p):
    dd,k=arbol.query(rasgo(c,p),k=48,workers=-1); w=np.exp(-(dd/(dd[:,:1]+.03))**2)+1e-6; w/=w.sum(1,keepdims=True); base=(rx[k]*w[...,None]).sum(1); b0=(gj[k]*w[...,None]).sum(1); return np.clip(base*np.clip((c+.03)/(b0+.03),.78,1.22),0,1)
simet=q in('tral','bom','chi','pat','bal')
def rmp(im,X,Y,I,**k):      # cv2.remap no admite mas de 32767 columnas
    n=len(X); L=2000; h=-(-n//L); a=np.full(h*L,-99,'f4'); b=a.copy(); a[:n]=X; b[:n]=Y; r=cv2.remap(im,a.reshape(h,L),b.reshape(h,L),I,**k); return r.reshape(h*L,*r.shape[2:])[:n]
def muestrea(P,N):
    """color de la lamina visto desde la camara y cuanto fiarse"""
    x,y,d=proy(p,P); X=(x*E+E/2-.5).astype('f4'); Y=(y*E+E/2-.5).astype('f4'); s=lambda im,I=cv2.INTER_LINEAR:rmp(im,X,Y,I,borderMode=cv2.BORDER_CONSTANT)
    a,b,kk,sc,cx,cy,r=p; ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b); ny=sa*N[:,0]+ca*N[:,1]; ny=cb*ny-sb*N[:,2]
    F=np.stack([s(fl[...,0]),s(fl[...,1])],1); k=np.array(ref.shape[0]/H); c=rmp(ref,((X+F[:,0]+.5)*k-.5).astype('f4'),((Y+F[:,1]+.5)*k-.5).astype('f4'),cv2.INTER_CUBIC); z=s(np.where(Z>8,-9,Z).astype('f4'),cv2.INTER_NEAREST); bor=s(cv2.GaussianBlur(cv2.erode((M).astype('f4'),np.ones((15,15))),(0,0),3))
    q_=np.clip((-ny-.34)/.26,0,1); vis=(d<z+.022); return c[:,2::-1].clip(0,1),q_*vis*np.clip(bor*1.2-.1,0,1)*(c[:,3]>.9)
for pz in('cabeza','cuerpo'):
    K=np.load(f'{A}/{q}-{pz}-mapas.npz'); ok=K['ok']; P=K['pos'][ok].astype('f8'); N=K['nor'][ok]; N=N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-9); g=np.clip(K['col'][ok],0,1); g=np.where(g<=.0031308,g*12.92,1.055*g**(1/2.4)-.055); base=corrige(g,P); c,w=muestrea(P,N)
    if simet:       # lo que no ve la camara se toma de su espejo
        T_=np.array([-1,1,1]); d,_=cKDTree(v[rnd.choice(len(v),150000,replace=False)]).query(P*T_,workers=-1); c2,w2=muestrea(P*T_,N*T_); w2*=np.clip(1.6-d/.012,0,1)*.98; u=np.clip(1-w,0,1)*w2; c=(c*w[:,None]+c2*u[:,None])/(w+u+1e-6)[:,None]; w=w+u
    seg=np.where(w>.75)[0]
    if len(seg):        # donde la camara no llega, el color sigue del punto visto mas cercano
        seg=rnd.choice(seg,min(250000,len(seg)),replace=False); fe=lambda i:np.concatenate([P[i],g[i]*.12],1); d,k=cKDTree(fe(seg)).query(fe(slice(None)),k=6,workers=-1); ww=1/(d+1e-3)**2; cer=(c[seg][k]*ww[...,None]).sum(1)/ww.sum(1)[:,None]; t=np.clip(1.3-d[:,0]/.050,0,1)[:,None]; base=base*(1-t)+cer*t
        if q=='bal':      # medias y taza: el generador deja sombras negras; mandan los vecinos vistos
            med=np.median(g[seg],0); lu=base.mean(1); z=((P[:,2]>.17)&(P[:,2]<1.0)&(np.hypot(P[:,0],P[:,1])<.17)); s2=seg[(P[seg][:,2]>.17)&(P[seg][:,2]<1.0)&(np.hypot(P[seg][:,0],P[seg][:,1])<.17)&(c[seg].mean(1)>.55)] if z.any() else []
            if len(s2)>50: d3,k3=cKDTree(P[s2]).query(P[z],k=12,workers=-1); base[z]=c[s2][k3].mean(1)
    x_,y_,_=proy(p,P); eo=rmp(ojo,(x_*E+E/2-.5).astype('f4'),(y_*E+E/2-.5).astype('f4'),cv2.INTER_LINEAR)*(w>.2)
    if simet: x_,y_,_=proy(p,P*[-1,1,1]); eo=np.maximum(eo,rmp(ojo,(x_*E+E/2-.5).astype('f4'),(y_*E+E/2-.5).astype('f4'),cv2.INTER_LINEAR)*(w>.2))
    nm=cv2.imread(f'{A}/{q}-{pz}-normal.png'); E_=np.zeros(ok.shape,'f4'); E_[ok]=eo; E_=cv2.GaussianBlur(E_,(0,0),1.)[...,None]; cv2.imwrite(f'{A}/{q}-{pz}-normal2.png',(nm*(1-E_)+np.array([255,128,128])*E_).round().astype('u1'))
    fin=base*(1-w[:,None])+c*w[:,None]; im=np.zeros((*ok.shape,3),'f4'); im[ok]=fin; pes=np.zeros(ok.shape,'f4'); pes[ok]=w; mr=np.zeros((*ok.shape,3),'f4'); mr[ok]=np.stack([np.zeros(len(P)),np.clip(K['mr'][ok][:,1],.45,1)*(1-eo)+.38*eo,np.where(K['mr'][ok][:,0]>.5,.55,0)],1)
    def rell(a):
        a=a.copy(); h=~ok; r=ok.astype('f4')
        for s in(1.5,4,12): b=cv2.GaussianBlur(a*r[...,None],(0,0),s); bb=cv2.GaussianBlur(r,(0,0),s); z=h&(bb>1e-3)&(r==0); a[z]=(b/(bb[...,None]+1e-9))[z]; r=np.maximum(r,z)
        return a
    cv2.imwrite(f'{A}/{q}-{pz}-color.png',(rell(im)[...,::-1].clip(0,1)*255).round().astype('u1')); cv2.imwrite(f'{A}/{q}-{pz}-mr.png',(rell(mr)[...,::-1].clip(0,1)*255).round().astype('u1')); print(pz,'proyectado',round(float((w>.5).mean()),2),round(time.time()-t0),flush=True)
