"""blender -b --python abre_alta.py -- <id> <nombre> : ../../modelos-alta/<nombre>-alta.blend -> <id>-42.blend y <id>-42.npz, para rehacer un personaje sin el generador"""
import bpy,sys,os,shutil,numpy as np
A=os.path.dirname(os.path.abspath(__file__)); q,n=sys.argv[-2:]; o=f'{A}/{q}-42.blend'; shutil.copy(f'{A}/../../modelos-alta/{n}-alta.blend',o); bpy.ops.wm.open_mainfile(filepath=o); me=bpy.data.objects[q].data
def lee(c,k,w,t='f4'): x=np.empty(len(c)*w,t); c.foreach_get(k,x); return x.reshape(-1,w)
v=lee(me.vertices,'co',3); me.calc_loop_triangles(); f=lee(me.loop_triangles,'vertices',3,'i4'); g=lee(me.color_attributes['Col'].data,'color',4)[:,:3]; g=np.where(g<=.0031308,g*12.92,1.055*np.clip(g,0,1)**(1/2.4)-.055)
np.savez(f'{A}/{q}-42.npz',v=v,f=f,a=np.concatenate([g,lee(me.attributes['metal'].data,'value',1),lee(me.attributes['brillo'].data,'value',1)],1)); print('LISTO',q,len(v),len(f))
