"""imagen recortada -> malla densa con color, metal y rugosidad por vertice (npz). Sin nvdiffrast, nvdiffrec ni RMBG.
uso (python del venv de trellis2, dentro de trellis2/code): python generar.py <id> [semilla] [tipo]"""
import os,sys,time,types
R=os.environ['TRELLIS_DIR']; A=os.path.dirname(os.path.abspath(__file__))
os.environ.update(HF_HOME=R+r'\code\models',HF_HUB_OFFLINE='1',PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True',OPENCV_IO_ENABLE_OPENEXR='1'); os.chdir(R+r'\code'); sys.path.insert(0,R+r'\code')
for n in('nvdiffrast','nvdiffrast.torch','nvdiffrec_render','nvdiffrec_render.light'): sys.modules[n]=types.ModuleType(n)      # no instaladas a proposito: licencia no comercial
sys.modules['nvdiffrast'].torch=sys.modules['nvdiffrast.torch']
import torch,numpy as np
from PIL import Image
from trellis2.pipelines import rembg
for k in('BiRefNet','RMBG'):
    if hasattr(rembg,k): setattr(rembg,k,lambda *a,**b:None)
from trellis2.pipelines import Trellis2ImageTo3DPipeline
def rehace(m,res=640):
    """una sola piel cerrada (quita la capa interior)"""
    import cumesh
    v,f=m.vertices.cuda(),m.faces.cuda(); b=cumesh.cuBVH(v,f); rv,rf=cumesh.remeshing.remesh_narrow_band_dc(v,f,center=torch.zeros(3,device='cuda'),scale=(res+3)/res,resolution=res,band=1,project_back=.9,verbose=False,bvh=b); del b,v,f; torch.cuda.empty_cache()
    k=cumesh.CuMesh(); k.init(rv,rf); k.simplify(900000); k.remove_duplicate_faces(); k.repair_non_manifold_edges(); k.remove_small_connected_components(1e-5); k.unify_face_orientations(); m.vertices,m.faces=k.read()
def muestrea(m):
    """color por vertice: media ponderada de los voxeles ocupados mas cercanos (nunca queda hueco)"""
    from scipy.spatial import cKDTree
    c=m.coords.cpu().numpy().astype('f4')+.5; at=m.attrs.float().cpu().numpy(); g=((m.vertices.cpu()-m.origin.cpu())/m.voxel_size).numpy(); np.savez(f'{A}/_vox.npz',c=c,at=at,g=g)
    d,j=cKDTree(c).query(g,k=6,workers=-1); w=np.exp(-(d/.6)**2)+1e-9; w/=w.sum(1,keepdims=True); return torch.tensor((at[j]*w[...,None]).sum(1)), d[:,0]
t=time.time(); p=Trellis2ImageTo3DPipeline.from_pretrained('microsoft/TRELLIS.2-4B'); p.rembg_model=None; p.to(torch.device('cuda')); print('cargado',round(time.time()-t),flush=True)
tipo=sys.argv[3] if len(sys.argv)>3 else '1024_cascade'; SEM=[int(x) for x in(sys.argv[2] if len(sys.argv)>2 else '42').split(',')]
for q,sem in[(q,s) for q in sys.argv[1].split(',') for s in SEM]:
    t=time.time(); torch.cuda.reset_peak_memory_stats(); m=p.run(Image.open(f'{A}/{q}.png'),seed=sem,pipeline_type=tipo)[0]; n0=len(m.faces); rehace(m)
    at,d0=muestrea(m); at=at.numpy(); print('distancia al voxel, percentiles',np.percentile(d0,[5,50,95,99.9]).round(2),'alfa',np.percentile(at[:,5],[1,50]).round(2)); np.savez(f'{A}/{q}-{sem}.npz',v=m.vertices.cpu().numpy(),f=m.faces.cpu().numpy(),a=at)
    print('HECHO',q,sem,'caras',n0,'->',len(m.faces),'s',round(time.time()-t),'pico GB',round(torch.cuda.max_memory_allocated()/1e9,1),flush=True); del m; torch.cuda.empty_cache()
