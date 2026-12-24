"""blender -b --python ligero.py -- <id>: malla ligera en dos piezas (cabeza y cuerpo), uv y mapas de posicion, normal, color y metal/brillo"""
import bpy,sys,os,time,numpy as np
A=os.path.dirname(os.path.abspath(__file__)); q=sys.argv[-1]; t0=time.time(); import addon_utils
CU={'tung':1.30,'bal':1.545,'tral':1.40,'chi':1.36,'pat':1.30,'bom':1.40}[q]; TRI={'tung':16000,'bal':20000,'tral':24000,'chi':32000,'pat':30000,'bom':30000}[q]; TEX=2048
bpy.ops.wm.open_mainfile(filepath=f'{A}/{q}-42.blend'); addon_utils.enable('cycles'); hi=bpy.data.objects[q]
lo=hi.copy(); lo.data=hi.data.copy(); lo.name='bajo'; bpy.context.collection.objects.link(lo); lo.data.materials.clear()
def solo(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
n=len(lo.data.vertices); co=np.empty(n*3,'f4'); lo.data.vertices.foreach_get('co',co); co=co.reshape(-1,3)
vg=lo.vertex_groups.new(name='quitar'); cab=co[:,2]>CU; vg.add(np.where(~cab)[0].tolist(),1.,'REPLACE'); vg.add(np.where(cab)[0].tolist(),.85,'REPLACE')
solo(lo); m=lo.modifiers.new('d','DECIMATE'); m.ratio=TRI/len(lo.data.polygons); m.vertex_group='quitar'; m.vertex_group_factor=1.; m.use_collapse_triangulate=True; bpy.ops.object.modifier_apply(modifier='d'); lo.vertex_groups.clear()
for a in list(lo.data.color_attributes): lo.data.color_attributes.remove(a)
# corta por la altura del cuello
f=np.array([p.center[2]>CU for p in lo.data.polygons]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT'); lo.data.polygons.foreach_set('select',f); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
ob=[o for o in bpy.context.selected_objects if o!=lo][0]; lo.name=q+'-cuerpo'; ob.name=q+'-cabeza'
sc=bpy.context.scene; sc.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices(); [setattr(d,'use',True) for d in p.devices]; sc.cycles.device='GPU'; sc.cycles.samples=4; sc.cycles.use_denoising=False
# material de extraccion en la malla densa
mt=bpy.data.materials.new('ex'); mt.use_nodes=True; N=mt.node_tree; N.nodes.clear(); ou=N.nodes.new('ShaderNodeOutputMaterial'); em=N.nodes.new('ShaderNodeEmission'); N.links.new(em.outputs[0],ou.inputs[0]); ge=N.nodes.new('ShaderNodeNewGeometry')
def at(x): k=N.nodes.new('ShaderNodeAttribute'); k.attribute_name=x; return k
c=at('Col'); me=at('metal'); br=at('brillo'); cb=N.nodes.new('ShaderNodeCombineXYZ'); N.links.new(me.outputs['Fac'],cb.inputs[0]); N.links.new(br.outputs['Fac'],cb.inputs[1])
F={'pos':ge.outputs['Position'],'nor':ge.outputs['Normal'],'col':c.outputs['Color'],'mr':cb.outputs[0]}; base=hi.data.materials[0]
sc.render.bake.use_selected_to_active=True; sc.render.bake.cage_extrusion=.012; sc.render.bake.max_ray_distance=.03; sc.render.bake.margin=0; sc.render.bake.use_clear=True
for o in(ob,lo):
    solo(o); o.data.shade_smooth(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.10,island_margin=.0); bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    if o is ob:       # la cara (lo que mira al frente) recibe el doble de textura
        import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); lu=bm.loops.layers.uv.active; vis=set()
        for f0 in bm.faces:
            if f0 in vis: continue
            isla=[];pila=[f0];vis.add(f0)
            while pila:
                f=pila.pop(); isla.append(f)
                for l in f.loops:
                    for m2 in l.edge.link_loops:
                        if m2.face not in vis and (m2[lu].uv-l.link_loop_next[lu].uv).length<1e-6 and (m2.link_loop_next[lu].uv-l[lu].uv).length<1e-6: vis.add(m2.face); pila.append(m2.face)
            ar=sum(f.calc_area() for f in isla)+1e-12
            if sum(f.normal.y*f.calc_area() for f in isla)/ar<-.30:
                for f in isla:
                    for l in f.loops: l[lu].uv*=1.9
        bm.to_mesh(o.data); bm.free()
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.0025,rotate=True,shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    ml=bpy.data.materials.new(o.name); ml.use_nodes=True; o.data.materials.clear(); o.data.materials.append(ml); tn=ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active=tn; tn.select=True; sal={}
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o
    hi.data.materials[0]=mt
    for k,s in F.items():
        for l in list(em.inputs[0].links): N.links.remove(l)
        N.links.new(s,em.inputs[0]); im=bpy.data.images.new(o.name+k,TEX,TEX,alpha=True,float_buffer=True); im.colorspace_settings.name='Non-Color'; tn.image=im; bpy.ops.object.bake(type='EMIT'); a=np.empty(TEX*TEX*4,'f4'); im.pixels.foreach_get(a); sal[k]=a.reshape(TEX,TEX,4)[::-1].astype('f4')
    hi.data.materials[0]=base; im=bpy.data.images.new(o.name+'tan',TEX,TEX,float_buffer=False); im.colorspace_settings.name='Non-Color'; tn.image=im; sc.render.bake.margin=6; bpy.ops.object.bake(type='NORMAL'); im.filepath_raw=f'{A}/{o.name}-normal.png'; im.file_format='PNG'; im.save(); sc.render.bake.margin=0
    np.savez(f'{A}/{o.name}-mapas.npz',**{k:(v[...,:3] if k!='mr' else v[...,:2]).astype('f4') for k,v in sal.items()},ok=sal['nor'][...,3]>.5); print('PIEZA',o.name,'tris',len(o.data.polygons),round(time.time()-t0),flush=True)
bpy.data.objects.remove(hi); bpy.ops.wm.save_as_mainfile(filepath=f'{A}/{q}-ligero.blend',compress=True)
