"""blender -b --python ver3d.py -- <id> <semilla>: carga el npz, guarda .blend y saca cuatro vistas"""
import bpy,sys,os,math,numpy as np
A=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,A+'/..'); import motor,addon_utils
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); q,s=sys.argv[-2:]; d=np.load(f'{A}/{q}-{s}.npz'); v,f,a=d['v'],d['f'],d['a']
v=v-[(v[:,0].min()+v[:,0].max())/2,(v[:,1].min()+v[:,1].max())/2,v[:,2].min()]; v*=2.0/v[:,2].max(); print('CAJA',v.min(0),v.max(0))
me=bpy.data.meshes.new(q); me.from_pydata(v.tolist(),[],f.tolist()); c=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); g=np.clip(a[:,:3],0,1); g=np.where(g<=.04045,g/12.92,((g+.055)/1.055)**2.4); c.data.foreach_set('color',np.concatenate([g,np.ones((len(g),1))],1).astype('f').ravel())
for n,i in(('metal',3),('brillo',4)): x=me.attributes.new(n,'FLOAT','POINT'); x.data.foreach_set('value',np.clip(a[:,i],0,1).astype('f'))
o=bpy.data.objects.new(q,me); bpy.context.collection.objects.link(o); me.shade_smooth(); m=bpy.data.materials.new(q); m.use_nodes=True; T=m.node_tree; B=next(n for n in T.nodes if n.type=='BSDF_PRINCIPLED')
for n,i,k in(('Col','Base Color','Color'),('metal','Metallic','Fac'),('brillo','Roughness','Fac')): x=T.nodes.new('ShaderNodeAttribute'); x.attribute_name=n; T.links.new(x.outputs[k],B.inputs[i])
me.materials.append(m); bpy.ops.wm.save_as_mainfile(filepath=f'{A}/{q}-{s}.blend')
motor.escena((0,-6.2,1.5),(0,0,1.0),75,res=(560,800),muestras=32); sc=bpy.context.scene; sc.render.film_transparent=True; bpy.data.objects['fondo'].hide_render=True
from mathutils import Vector
for i,(x,y,z,t,l) in enumerate(((0,-6.2,1.5,1.0,75),(4.6,-4.2,1.5,1.0,75),(0,6.2,1.5,1.0,75),(0,-6.2,1.8,1.65,210))):
    k=sc.camera; k.location=(x,y,z); k.data.lens=l; k.rotation_euler=(Vector((0,0,t))-k.location).to_track_quat('-Z','Y').to_euler(); motor.render(f'{A}/{q}-v{i}.png')
