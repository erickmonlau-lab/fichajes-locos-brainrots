"""Escultura por volumenes (SDF) -> malla densa en Blender. Z arriba, el personaje mira a -Y."""
import bpy, numpy as np, openvdb, math
F=np.float32
def v(*a): return np.array(a,F)
def nz(a): a=np.asarray(a,F); return a/(np.linalg.norm(a)+1e-9)
def lerp(a,b,t): return a+(b-a)*t
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def su(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -su(-a,-b,k)
def sub(a,b,k=.01): return smax(a,-b,k)
def U(k,*d):
    r=d[0]
    for x in d[1:]: r=su(r,x,k)
    return r
def L(*a): return np.sqrt(sum(x*x for x in a))
def cone(P,a,b,r1,r2):
    ba=b-a; q=[P[i]-a[i] for i in range(3)]
    h=np.clip((q[0]*ba[0]+q[1]*ba[1]+q[2]*ba[2])/float(ba@ba),0,1)
    return L(*[q[i]-h*ba[i] for i in range(3)])-(r1+(r2-r1)*h)
def loc(P,o,M):
    q=[P[i]-o[i] for i in range(3)]
    return tuple(q[0]*M[0][j]+q[1]*M[1][j]+q[2]*M[2][j] for j in range(3))
def cols(x,y,z): return np.stack([nz(x),nz(y),nz(z)],1)
def ell(P,c,r,M=None):
    q=loc(P,c,M) if M is not None else [P[i]-c[i] for i in range(3)]
    a=L(*[q[i]/r[i] for i in range(3)]); b=L(*[q[i]/r[i]**2 for i in range(3)])+1e-6
    return a*(a-1)/b
def box(P,c,h,rr=.01,M=None):
    q=loc(P,c,M) if M is not None else [P[i]-c[i] for i in range(3)]
    d=[np.abs(q[i])-h[i]+rr for i in range(3)]
    return L(*[np.maximum(x,0) for x in d])+np.minimum(np.maximum(np.maximum(d[0],d[1]),d[2]),0)-rr
def tube(P,pts,rs,k=0):
    r=None
    for i in range(len(pts)-1):
        d=cone(P,pts[i],pts[i+1],rs[i],rs[i+1]); r=d if r is None else (su(r,d,k) if k else np.minimum(r,d))
    return r
def curva(pts,n=16):
    """Catmull-Rom"""
    p=[2*np.array(pts[0])-np.array(pts[1])]+[np.array(q) for q in pts]+[2*np.array(pts[-1])-np.array(pts[-2])]
    o=[]
    for i in range(1,len(p)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            o.append(.5*(2*p[i]+(p[i+1]-p[i-1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(3*p[i]-p[i-1]-3*p[i+1]+p[i+2])*t**3))
    o.append(p[-2]); return [np.asarray(q,F) for q in o]
_R=np.random.RandomState(7).rand(32,32,32).astype(F)
def ruido(x,y,z):
    xi,yi,zi=[np.floor(a).astype(np.int32) for a in (x,y,z)]
    f=[a-b for a,b in((x,xi),(y,yi),(z,zi))]; f=[t*t*(3-2*t) for t in f]
    r=0
    for i in(0,1):
        for j in(0,1):
            for k in(0,1):
                r=r+_R[(xi+i)&31,(yi+j)&31,(zi+k)&31]*(f[0] if i else 1-f[0])*(f[1] if j else 1-f[1])*(f[2] if k else 1-f[2])
    return r*2-1
def fbm(x,y,z,o=3):
    r=0;a=.6
    for i in range(o): r=r+a*ruido(x*2**i+i*5.3,y*2**i+i*3.1,z*2**i+i*7.7); a*=.5
    return r
def hexa(h):
    c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype(F)
def mezcla(a,b,t): t=np.asarray(t); t=t[:,None] if t.ndim else t; return a*(1-t)+b*t
def con_grano(c,g): return np.concatenate([c,np.asarray(g)[:,None]],1)   # alfa = fuerza de la veta
ESC=1.0   # factor de voxel (1 = calidad final)
def pieza(nombre,fn,bb,vox,mat,color,loc_fn=None,suave=2):
    vox*=ESC; a,b=np.array(bb[0],F),np.array(bb[1],F)
    n=np.ceil((b-a)/vox).astype(int)+1
    ax=[a[i]+vox*np.arange(n[i],dtype=F) for i in range(3)]
    P=np.meshgrid(*ax,indexing='ij',copy=True)
    d=np.asarray(fn(P),dtype=F)
    # cierra el volumen en el borde de la caja
    for s in(0,-1): d[s]=np.maximum(d[s],vox);d[:,s]=np.maximum(d[:,s],vox);d[:,:,s]=np.maximum(d[:,:,s],vox)
    g=openvdb.FloatGrid(1.0); g.copyFromArray((d/vox).astype(np.float32))
    pt,tri,q=g.convertToPolygons(0.0,0.0)
    pt=pt*vox+a
    me=bpy.data.meshes.new(nombre); me.from_pydata(pt.tolist(),[],[f[::-1] for f in np.concatenate([q]).tolist()]+[f[::-1] for f in tri.tolist()]); me.update()
    ob=bpy.data.objects.new(nombre,me); bpy.context.collection.objects.link(ob)
    # orientacion
    import bmesh
    bm=bmesh.new();bm.from_mesh(me)
    if bm.calc_volume(signed=True)<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    for _ in range(suave): bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.to_mesh(me);bm.free()
    pinta(ob,color,loc_fn); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=True
    print('PIEZA',nombre,len(me.vertices),flush=True); return ob
def su_local(d,P,lo,hi,fn,k):
    """une fn a d evaluando solo la subcaja lo..hi (P es la rejilla ijk)"""
    ax=[P[0][:,0,0],P[1][0,:,0],P[2][0,0,:]]; s=tuple(slice(int(np.searchsorted(ax[i],lo[i])),int(np.searchsorted(ax[i],hi[i]))) for i in range(3))
    d[s]=su(d[s],fn(tuple(p[s] for p in P)),k); return d
def pinta(ob,color,loc_fn=None):
    me=ob.data; n=len(me.vertices); co=np.empty(n*3,F); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    P=(co[:,0],co[:,1],co[:,2])
    c=color(P) if callable(color) else np.tile(color,(n,1))
    at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',(np.clip(c,0,1) if c.shape[1]==4 else np.concatenate([np.clip(c,0,1),np.ones((n,1))],1)).astype(F).ravel())
    q=co if loc_fn is None else np.stack(loc_fn(P),1)
    a3=me.attributes.new('pos','FLOAT_VECTOR','POINT'); a3.data.foreach_set('vector',co.astype(F).ravel())
    a2=me.attributes.new('loc','FLOAT_VECTOR','POINT'); a2.data.foreach_set('vector',q.astype(F).ravel())
def esfera(nombre,c,r,mat,color,M=None,esc=(1,1,1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7,radius=1); ob=bpy.context.object; ob.name=nombre; me=ob.data
    co=np.empty(len(me.vertices)*3,F); me.vertices.foreach_get('co',co); u=co.reshape(-1,3)
    w=u*np.array(esc)*r
    if M is not None: w=w@M.T
    me.vertices.foreach_set('co',(w+c).astype(F).ravel()); me.update(); pinta(ob,lambda P:color(u)); me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    return ob
def material(nombre,tipo='liso',rough=.6,bump=.2,esc=60,spec=.4,coat=0,sss=0,metal=0,emis=0,cav=1.0,luz=None):
    m=bpy.data.materials.new(nombre); m.use_nodes=True; T=m.node_tree; N=T.nodes; K=T.links
    b=next(n for n in N if n.type=='BSDF_PRINCIPLED')
    def nn(t,**k):
        n=N.new(t)
        for a,x in k.items(): setattr(n,a,x)
        return n
    col=nn('ShaderNodeAttribute',attribute_name='Col'); lo=nn('ShaderNodeAttribute',attribute_name='loc')
    def ruid(scale,vec,det=4,dist=0):
        mp=nn('ShaderNodeMapping'); mp.inputs['Scale'].default_value=vec; K.new(lo.outputs['Vector'],mp.inputs[0])
        t=nn('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=det;t.inputs['Distortion'].default_value=dist
        K.new(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
    def rampa(s,*p):
        r=nn('ShaderNodeValToRGB'); e=r.color_ramp.elements
        while len(e)<len(p): e.new(.5)
        for q,(x,c) in zip(e,p): q.position=x; q.color=(c,c,c,1) if not hasattr(c,'__len__') else (*c,1)
        K.new(s,r.inputs[0]); return r.outputs[0]
    def mult(a,b_,f=1.0,modo='MULTIPLY'):
        x=nn('ShaderNodeMix',data_type='RGBA',blend_type=modo); x.inputs[0].default_value=f; x.clamp_result=False
        K.new(a,x.inputs[6]); K.new(b_,x.inputs[7]); return x.outputs[2]
    c=col.outputs['Color']; h=None
    if tipo=='madera':
        g=ruid(26,(1,1,.045),6,.6); fino=ruid(110,(1,1,.03),4); gr=ruid(5,(1,1,.18),3,1.2)
        c=mult(c,rampa(g,(.33,(.36,.20,.10)),(.47,(.86,.74,.60)),(.62,(1.12,1.06,.95)))); c=mult(c,rampa(fino,(.36,.55),(.52,1.06)),.75); c=mult(c,rampa(gr,(.3,(.70,.55,.42)),(.65,(1.12,1.08,1.0))),.8)
        h=mult(rampa(g,(.35,0.),(.55,1.)),rampa(fino,(.35,0.),(.55,1.)),.6)
    elif tipo=='tronco':
        # madera satinada: color casi uniforme y vetas finas talladas (curvas de nivel de un ruido estirado)
        n1=ruid(4.2,(1,1,.13),2,.35)
        def mt(op,a,b=None):
            x=nn('ShaderNodeMath',operation=op); K.new(a,x.inputs[0])
            if b is not None:
                if hasattr(b,'is_output'): K.new(b,x.inputs[1])
                else: x.inputs[1].default_value=b
            return x.outputs[0]
        li=mt('ABSOLUTE',mt('SUBTRACT',mt('FRACT',mt('MULTIPLY',n1,15)),.5)); lin=rampa(li,(.0,0.),(.075,1.)); cor=rampa(ruid(9,(1,1,.25),3),(.42,1.),(.58,0.))
        x=nn('ShaderNodeMix',data_type='RGBA',blend_type='LIGHTEN'); x.inputs[0].default_value=1; K.new(lin,x.inputs[6]); K.new(cor,x.inputs[7]); lin=x.outputs[2]
        inv=mt('SUBTRACT',mt('MULTIPLY',col.outputs['Alpha'],-1),-1); x=nn('ShaderNodeMix',data_type='RGBA',blend_type='LIGHTEN'); x.inputs[0].default_value=1; K.new(lin,x.inputs[6]); K.new(inv,x.inputs[7]); lin=x.outputs[2]
        fi=ruid(85,(1,1,.03),4); gr=ruid(3.5,(1,1,.3),3,.5)
        c=mult(c,rampa(lin,(0,(.50,.38,.28)),(1,(1.,1.,1.)))); c=mult(c,rampa(fi,(.3,(.90,.86,.80)),(.62,(1.04,1.04,1.04)))); c=mult(c,rampa(gr,(.3,(.80,.72,.62)),(.68,(1.12,1.10,1.06))))
        h=mult(lin,rampa(fi,(.3,.72),(.6,1.)),1.)
    elif tipo=='pelo':
        g=ruid(48,(1,1,.07),5,.12); mm=ruid(9,(1,1,.22),4,.15); piel=c; c=mult(c,rampa(g,(.32,(.42,.36,.32)),(.52,(.98,.98,.98)),(.68,(1.30,1.26,1.16)))); c=mult(c,rampa(mm,(.3,.74),(.68,1.15))); h=rampa(g,(.32,0.),(.66,1.))
        def segun(a,b_):     # alfa 0 = piel lisa, 1 = pelo
            x=nn('ShaderNodeMix',data_type='RGBA'); K.new(col.outputs['Alpha'],x.inputs[0]); K.new(a,x.inputs[6]); K.new(b_,x.inputs[7]); return x.outputs[2]
        tv=nn('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); tv.inputs['Scale'].default_value=62; a4=nn('ShaderNodeAttribute',attribute_name='pos'); K.new(a4.outputs['Vector'],tv.inputs['Vector']); gr_=rampa(tv.outputs[0],(.0,0.),(.12,1.))
        def rp(s,vec,det=4,dist=0):
            mp=nn('ShaderNodeMapping'); mp.inputs['Scale'].default_value=vec; K.new(a4.outputs['Vector'],mp.inputs[0]); t=nn('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=s; t.inputs['Detail'].default_value=det; t.inputs['Distortion'].default_value=dist; K.new(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
        ar_=rampa(rp(30,(.55,1,2.4),4,1.4),(.40,0.),(.50,1.)); piel=mult(piel,rampa(rp(9,(1,1,1),5,.8),(.32,(.66,.56,.54)),(.5,(1.,1.,1.)),(.68,(1.25,1.18,1.12)))); piel=mult(piel,rampa(ar_,(0,(.80,.72,.70)),(1,(1.,1.,1.))),.6); c=segun(piel,c); h=segun(mult(rampa(rp(120,(1,1,1),3),(.3,.5),(.7,1.)),ar_,.6),h)
    elif tipo=='escamas':
        def vor(s,vec):
            mp=nn('ShaderNodeMapping'); mp.inputs['Scale'].default_value=vec; K.new(lo.outputs['Vector'],mp.inputs[0]); t=nn('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); t.inputs['Scale'].default_value=s; t.inputs['Randomness'].default_value=.75; K.new(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
        b1=vor(esc,(1,.75,1)); b2=vor(esc*2.8,(1,.8,1)); r1=rampa(b1,(.0,0.),(.10,.75),(.30,1.)); g=ruid(5,(1,1,1),6,.8); fi=ruid(80,(1,1,1),4); mp=nn('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.75,1); K.new(lo.outputs['Vector'],mp.inputs[0]); tc_=nn('ShaderNodeTexVoronoi'); tc_.inputs['Scale'].default_value=esc; tc_.inputs['Randomness'].default_value=.75; K.new(mp.outputs[0],tc_.inputs['Vector']); bw=nn('ShaderNodeRGBToBW'); K.new(tc_.outputs['Color'],bw.inputs[0])
        c=mult(c,rampa(bw.outputs[0],(.2,(.62,.62,.60) if esc<70 else (.92,.92,.92)),(.8,(1.30,1.28,1.20) if esc<70 else (1.08,1.08,1.07)))); c=mult(c,rampa(b1,(.0,(.34,.37,.28) if esc<70 else (.66,.70,.68)),(.10,(.85,.85,.82) if esc<70 else (.96,.97,.96)),(.3,(1.08,1.08,1.05)))); c=mult(c,rampa(b2,(.0,(.72,.72,.68)),(.12,(1.02,1.02,1.02))),.7); c=mult(c,rampa(g,(.3,(.52,.55,.50)),(.5,(.95,.95,.92)),(.7,(1.28,1.24,1.12)))); c=mult(c,rampa(fi,(.3,.80),(.7,1.08))); h=mult(r1,rampa(b2,(.0,.55),(.12,1.)),.6)
    elif tipo=='pintura':
        g=ruid(4,(1,1,1),6,.6); fi=ruid(40,(1,.25,1),5); c=mult(c,rampa(g,(.3,.80),(.7,1.10))); c=mult(c,rampa(fi,(.28,.80),(.42,1.02))); h=fi
    elif tipo=='suave':
        g=ruid(6,(1,1,1),3); c=mult(c,rampa(g,(.3,(.95,.92,.91)),(.7,(1.03,1.03,1.03)))); h=ruid(esc*3,(1,1,1),3)
    elif tipo in('cuero','tiburon'):
        # piel de verdad: poros, arrugas finas, manchas y zonas gastadas
        def vo(s,vec,modo='F1'):
            mp=nn('ShaderNodeMapping'); mp.inputs['Scale'].default_value=vec; K.new(lo.outputs['Vector'],mp.inputs[0]); t=nn('ShaderNodeTexVoronoi',feature=modo); t.inputs['Scale'].default_value=s; K.new(mp.outputs[0],t.inputs['Vector']); return t.outputs[0]
        man=ruid(7,(1,1,1),5,.8); fino=ruid(34,(1,1,1),5,.5)
        if tipo=='cuero':
            por=rampa(vo(esc,(1,1,1)),(.05,0.),(.45,1.)); arr=rampa(ruid(26,(1,1,2.6),4,1.6),(.40,0.),(.50,1.)); grieta=rampa(vo(esc*.42,(1,1,1.7),'DISTANCE_TO_EDGE'),(.0,0.),(.10,1.))
            c=mult(c,rampa(man,(.32,(.80,.72,.68)),(.50,(1.,1.,1.)),(.68,(1.15,1.11,1.07)))); c=mult(c,rampa(fino,(.34,(.80,.74,.70)),(.62,(1.08,1.06,1.04)))); c=mult(c,rampa(arr,(0,(.86,.80,.77)),(1,(1.02,1.02,1.02))),.6); h=mult(por,arr,.5)
        else:
            est=ruid(16,(2.6,.5,2.6),5,.8); den=vo(210,(1.5,.6,1.5)); cic=ruid(20,(3.5,.35,3.5),3,1.2)
            c=mult(c,rampa(man,(.32,(.86,.88,.90)),(.50,(1.,1.,1.)),(.70,(1.10,1.09,1.07)))); c=mult(c,rampa(est,(.34,(.90,.91,.93)),(.60,(1.04,1.04,1.03)))); c=mult(c,rampa(fino,(.32,(.84,.85,.87)),(.62,(1.05,1.05,1.05)))); c=mult(c,rampa(cic,(.685,(1.,1.,1.)),(.70,(1.35,1.33,1.30)),(.72,(1.,1.,1.))),.7); h=mult(rampa(den,(.05,1.),(.6,.2)),rampa(est,(.3,.5),(.6,1.)),.8)
    elif tipo=='metal':
        # aluminio de avion viejo: chapa apagada, chorretones, roces y oxido
        man=ruid(5,(1,1,1),7,.9); cho=ruid(22,(1,1,.10),6,.5); ray=ruid(60,(.12,1,1),4,.3); ox=ruid(9,(1,1,.7),8,1.4)
        c=mult(c,rampa(man,(.30,(.46,.46,.48)),(.50,(.82,.82,.83)),(.70,(1.12,1.11,1.08)))); c=mult(c,rampa(cho,(.34,(.55,.51,.46)),(.52,(1.,1.,1.)))); c=mult(c,rampa(ray,(.30,(.72,.72,.73)),(.40,(1.,1.,1.)),(.66,(1.,1.,1.)),(.74,(1.35,1.35,1.35)))); c=mult(c,rampa(ox,(.60,(1.,1.,1.)),(.70,(.62,.42,.26))),.65); h=mult(ray,man,.6)
    elif tipo=='tela':
        h1=ruid(esc*4,(1,1,1),2); g=ruid(5,(1,1,1),3); c=mult(c,rampa(g,(.3,.95),(.7,1.03))); c=mult(c,rampa(h1,(.3,.92),(.7,1.05))); h=h1
    elif tipo=='piel':
        h1=ruid(esc*4,(1,1,1),5); g=ruid(7,(1,1,1),5,.4); c=mult(c,rampa(g,(.3,.78),(.7,1.12))); c=mult(c,rampa(h1,(.3,.88),(.7,1.06))); h=h1
    else:
        g=ruid(9,(1,1,1),6); c=mult(c,rampa(g,(.3,.9),(.7,1.05))); h=ruid(esc,(1,1,1),4)
    if cav:
        ge=nn('ShaderNodeNewGeometry'); c=mult(c,rampa(ge.outputs['Pointiness'],(.40,.45),(.49,1.),(.515,1.),(.58,1.3)),cav)
        ao=nn('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=.09; ao.samples=8
        c=mult(c,rampa(ao.outputs['AO'],(.15,(.42,.34,.42)),(.8,(1.,1.,1.))),.85*cav)
    if luz:      # luz pintada, como en las ilustraciones: calida arriba, sombra saturada abajo y en los bordes
        so,cl=luz; gn=nn('ShaderNodeNewGeometry'); sp=nn('ShaderNodeSeparateXYZ'); K.new(gn.outputs['Normal'],sp.inputs[0])
        def mr(s,a,b_):
            r=nn('ShaderNodeMapRange'); r.inputs[1].default_value=a; r.inputs[2].default_value=b_; K.new(s,r.inputs[0]); return r.outputs[0]
        med=tuple((1+q)/2 for q in so); c_=mult(c,rampa(mr(sp.outputs[2],-1,1),(.08,so),(.46,(1.,1.,1.)),(.95,cl))); c_=mult(c_,rampa(mr(sp.outputs[1],-1,1),(.02,(1.06,1.05,1.04)),(.24,(1.,1.,1.)),(.58,med)))
        x=nn('ShaderNodeMix',data_type='RGBA'); x.inputs[0].default_value=1
        if tipo=='pelo': K.new(mr(col.outputs['Alpha'],1,0),x.inputs[0])
        K.new(c,x.inputs[6]); K.new(c_,x.inputs[7]); c=x.outputs[2]
    K.new(c,b.inputs['Base Color'])
    if bump and h is not None:
        bn=nn('ShaderNodeBump'); bn.inputs['Strength'].default_value=bump; bn.inputs['Distance'].default_value=.004; K.new(h,bn.inputs['Height']); K.new(bn.outputs[0],b.inputs['Normal'])
    I=b.inputs; I['Roughness'].default_value=rough
    if tipo in('cuero','tiburon','escamas','metal','pelo','suave'):
        va={'metal':.24,'escamas':.16,'tiburon':.16,'cuero':.15}.get(tipo,.06); K.new(rampa(ruid(13,(1,1,1),6,.6),(.32,max(rough-va,.05)),(.68,min(rough+va,1))),I['Roughness'])
    if 1: I['Specular IOR Level'].default_value=spec; I['Coat Weight'].default_value=coat; I['Metallic'].default_value=metal; I['Subsurface Weight'].default_value=sss
    I['Subsurface Radius'].default_value=(.03,.012,.006)
    if emis: K.new(col.outputs['Color'],I['Emission Color']); I['Emission Strength'].default_value=emis
    return m
def escena(cam,mira,lente=70,res=(1000,1250),muestras=64,fondo=('#3a0c86','#1b0545')):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=muestras; s.cycles.use_denoising=True
    p=bpy.context.preferences.addons['cycles'].preferences
    try:
        p.compute_device_type='OPTIX'; p.get_devices()
        for d in p.devices: d.use=True
        s.cycles.device='GPU'
    except Exception as e: print('sin GPU',e)
    s.render.resolution_x,s.render.resolution_y=res; s.view_settings.view_transform='Khronos PBR Neutral'; s.view_settings.exposure=-.05
    from mathutils import Vector
    def mira_a(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
    ca=bpy.data.cameras.new('cam'); ca.lens=lente; co=bpy.data.objects.new('cam',ca); co.location=cam; s.collection.objects.link(co); mira_a(co,mira); s.camera=co
    d=Vector(cam)-Vector(mira); an=math.atan2(d.x,-d.y)
    def luz(n,ang,dist,z,e,tam,col):
        l=bpy.data.lights.new(n,'AREA'); l.energy=e;l.size=tam;l.color=col; o=bpy.data.objects.new(n,l); a=an+math.radians(ang); o.location=(math.sin(a)*dist,-math.cos(a)*dist,z); s.collection.objects.link(o); mira_a(o,(0,0,1.0))
    luz('clave',-38,3.6,3.3,230,1.3,(1,.965,.92)); luz('relleno',35,4,1.1,125,2.8,(.90,.94,1)); luz('contraI',-140,3,2.5,150,.9,(1,.93,.82)); luz('contraD',140,3,2.6,170,.9,(.86,.93,1))
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.36,.42,.55,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    # ciclorama
    m=bpy.data.materials.new('fondo'); m.use_nodes=True; bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['Base Color'].default_value=(*hexa(fondo[0]),1); bs.inputs['Roughness'].default_value=.8
    vs=[];fs=[];per=[(-6,0)]+[(2.2+1.5*math.sin(t),1.5-1.5*math.cos(t)) for t in np.linspace(0,math.pi/2,16)]+[(3.7,9)]
    for y,z in per:
        for x in(-14,14): vs.append((x*math.cos(an)-y*math.sin(an)*1,x*math.sin(an)+y*math.cos(an),z))
    for i in range(len(per)-1): fs.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('fondo');me.from_pydata(vs,[],fs);me.materials.append(m);o=bpy.data.objects.new('fondo',me);s.collection.objects.link(o)
    for q in me.polygons:q.use_smooth=True
def render(f): bpy.context.scene.render.filepath=f; bpy.ops.render.render(write_still=True)

def aura(cam,mira,an=.62,al=1.16,color=('#fff1a0','#ff9a12'),y=.75,cz=1.02,fuerza=2.6):
    """llamas detras del personaje; solo para la lamina (en Roblox seran particulas)"""
    d=np.array(cam)-np.array(mira); a=math.atan2(d[0],-d[1]); rnd=np.random.RandomState(4); N=34; V_=[];C=[];Fc=[]
    A,B=hexa(color[0]),hexa(color[1])
    for capa,(k,yy) in enumerate(((1.0,y+.05),(.86,y))):
        b=len(V_); V_.append((0,yy,cz)); C.append((*A,.75))
        for i in range(N*2):
            t=2*math.pi*i/(N*2)+(.05 if i%2 else 0)*rnd.rand(); up=max(math.sin(t),0); r=k*(1.0+(.13+.20*rnd.rand()+.12*up)*(i%2))
            V_.append((math.cos(t)*an*r,yy,cz+math.sin(t)*al*r*(.92 if math.sin(t)<0 else 1)+(.10*up if i%2 else 0))); C.append((*(B if i%2 else B*.6+A*.4),.0 if i%2 else .85))
        for i in range(N*2): Fc.append((b,b+1+i,b+1+(i+1)%(N*2)))
    V_=[(x*math.cos(a)-q*math.sin(a),x*math.sin(a)+q*math.cos(a),max(z,.02)) for x,q,z in V_]
    me=bpy.data.meshes.new('aura'); me.from_pydata(V_,[],Fc); at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.array(C,F).ravel())
    m=bpy.data.materials.new('aura'); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); n=T.nodes.new; o=n('ShaderNodeOutputMaterial'); mi=n('ShaderNodeMixShader'); e=n('ShaderNodeEmission'); tr=n('ShaderNodeBsdfTransparent'); c=n('ShaderNodeAttribute'); c.attribute_name='Col'; e.inputs[1].default_value=fuerza
    T.links.new(c.outputs[0],e.inputs[0]); T.links.new(c.outputs['Alpha'],mi.inputs[0]); T.links.new(tr.outputs[0],mi.inputs[1]); T.links.new(e.outputs[0],mi.inputs[2]); T.links.new(mi.outputs[0],o.inputs[0]); me.materials.append(m)
    ob=bpy.data.objects.new('aura',me); bpy.context.collection.objects.link(ob); ob.visible_shadow=False
