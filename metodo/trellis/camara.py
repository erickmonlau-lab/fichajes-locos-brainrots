"""ajusta la camara de la lamina a cada modelo (silueta + color) -> <id>-cam.json y overlay"""
import sys,os,json,time; import numpy as np,cv2; from scipy.optimize import minimize
A=os.path.dirname(os.path.abspath(__file__))
def carga(q,s=42):
    d=np.load(f'{A}/{q}-{s}.npz'); v=d['v'].astype('f8'); v=v-[(v[:,0].min()+v[:,0].max())/2,(v[:,1].min()+v[:,1].max())/2,v[:,2].min()]; return v*2/v[:,2].max(),d['f'],np.clip(d['a'],0,1)
def proy(p,v):
    """p: guinada, cabeceo, 1/distancia, escala(px), cx, cy, alabeo"""
    a,b,k,s,cx,cy,r=p; w=v-[0,0,1.]; ca,sa,cb,sb=np.cos(a),np.sin(a),np.cos(b),np.sin(b); x=ca*w[:,0]-sa*w[:,1]; y=sa*w[:,0]+ca*w[:,1]; z=w[:,2]; y2=cb*y+sb*z*-1.; z2=sb*y+cb*z; f=s/(1+k*y2); X=x*f; Y=-z2*f
    return np.cos(r)*X-np.sin(r)*Y+cx,np.sin(r)*X+np.cos(r)*Y+cy,y2
def pinta(p,v,c,H,W,e=1.):
    x,y,d=proy(p,v); x=np.round(x*e).astype(int); y=np.round(y*e).astype(int); h,w=int(H*e),int(W*e); ok=(x>=0)&(x<w)&(y>=0)&(y<h); o=np.argsort(-d[ok]); im=np.zeros((h,w,3),'f4'); m=np.zeros((h,w),bool); im[y[ok][o],x[ok][o]]=c[ok][o]; m[y[ok],x[ok]]=1; return im,m
if __name__=='__main__':
    for q in sys.argv[1:]:
        q,sm=(q.split(':')+['42'])[:2]; sf='' if sm=='42' else '-'+sm; t=time.time(); v,f,at=carga(q,int(sm)); c=at[:,:3]; r=cv2.imread(f'{A}/{q}.png',-1).astype('f4')/255; r=cv2.resize(r,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); H,W=r.shape[:2]; M=r[...,3]>.5; R=r[...,2::-1]; ys,xs=np.where(M); alto=ys.max()-ys.min()
        i=np.random.RandomState(0).choice(len(v),60000,replace=False); vs,cs=v[i],c[i]; e=.25; m0=cv2.resize(M.astype('f4'),(int(W*e),int(H*e)),interpolation=cv2.INTER_AREA)>.5; r0=cv2.GaussianBlur(cv2.resize(R*M[...,None],(int(W*e),int(H*e)),interpolation=cv2.INTER_AREA),(0,0),1.2)
        def coste(p):
            im,m=pinta(p,vs,cs,H,W,e); m=cv2.morphologyEx(m.astype('u1'),cv2.MORPH_CLOSE,np.ones((3,3)))>0; u=(m|m0).sum(); im=cv2.GaussianBlur(im,(0,0),1.2); a=m&m0; g=im.mean(-1)[a]; h=r0.mean(-1)[a]; co=np.corrcoef(g,h)[0,1] if a.sum()>50 else 0; dif=np.abs(im-r0).mean(-1)[a].mean() if a.sum() else 1; return 1-a.sum()/u+.25*(1-co)+.3*dif+20*max(0,-p[2])**2+3*max(0,p[2]-.45)**2
        mejor=None; base=[0,0,.15,alto/2,xs.mean(),ys.mean(),0]
        for g in np.radians([-50,-35,-20,-8,0,8,20,35,50]):
            for b in np.radians([0,12]):
                p=np.array(base,float); p[0]=g; p[1]=b; x,y,_=proy(p,vs); p[3]*=alto/(y.max()-y.min()); x,y,_=proy(p,vs); p[4]+=(xs.min()+xs.max())/2-(x.min()+x.max())/2; p[5]+=(ys.min()+ys.max())/2-(y.min()+y.max())/2; k=coste(p)
                if mejor is None or k<mejor[0]+.05: 
                    S=np.vstack([p]+[p+d for d in np.diag([.12,.08,.08,p[3]*.04,8,8,.03])]); o=minimize(coste,p,method='Nelder-Mead',options=dict(initial_simplex=S,maxiter=160)); 
                    if mejor is None or o.fun<mejor[0]: mejor=(o.fun,o.x)
        p=mejor[1]; e=.5; m0=cv2.resize(M.astype('f4'),(int(W*e),int(H*e)))>.5; r0=cv2.GaussianBlur(cv2.resize(R*M[...,None],(int(W*e),int(H*e)),interpolation=cv2.INTER_AREA),(0,0),1.); i=np.random.RandomState(1).choice(len(v),200000,replace=False); vs,cs=v[i],c[i]
        S=np.vstack([p]+[p+d for d in np.diag([.03,.03,.04,p[3]*.01,2,2,.01])]); o=minimize(coste,p,method='Nelder-Mead',options=dict(initial_simplex=S,maxiter=250)); p=o.x
        im,m=pinta(p,v,c,H,W); iou=(m&M).sum()/(m|M).sum(); json.dump(list(p),open(f'{A}/{q}-cam{sf}.json','w')); print(q,sm,'IoU',round(iou,3),'guinada',round(np.degrees(p[0]),1),'cabeceo',round(np.degrees(p[1]),1),'1/d',round(p[2],3),'s',round(time.time()-t),flush=True)
        X=np.hstack([R*M[...,None],im,np.dstack([M*1.,m*1.,m*0.]),(R*M[...,None]+im)/2]); cv2.imwrite(f'{A}/{q}-cam{sf}.png',(X[...,::-1]*255).astype('u1'))
