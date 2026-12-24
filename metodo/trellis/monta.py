"""une malla ligera y texturas, exporta GLB y renderiza cuerpo, cara, lado y espalda con la camara de la lamina"""
import bpy,sys,os,json,math; A=os.path.dirname(os.path.abspath(__file__)); q=sys.argv[-1]; sys.path.insert(0,A+'/..'); import motor,addon_utils; from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=f'{A}/{q}-ligero.blend'); addon_utils.enable('cycles')
for pz in('cabeza','cuerpo'):
    o=bpy.data.objects[f'{q}-{pz}']; m=o.data.materials[0]; T=m.node_tree; [T.nodes.remove(n) for n in list(T.nodes) if n.type not in('BSDF_PRINCIPLED','OUTPUT_MATERIAL')]; B=next(n for n in T.nodes if n.type=='BSDF_PRINCIPLED'); B.inputs['Specular IOR Level'].default_value=.28
    def im(s,cs): n=T.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f'{A}/{q}-{pz}-{s}.png'); n.image.colorspace_settings.name=cs; return n
    T.links.new(im('color','sRGB').outputs[0],B.inputs['Base Color']); s=T.nodes.new('ShaderNodeSeparateColor'); T.links.new(im('mr','Non-Color').outputs[0],s.inputs[0]); T.links.new(s.outputs[1],B.inputs['Roughness']); T.links.new(s.outputs[2],B.inputs['Metallic']); n=T.nodes.new('ShaderNodeNormalMap'); T.links.new(im('normal2','Non-Color').outputs[0],n.inputs['Color']); T.links.new(n.outputs[0],B.inputs['Normal'])
bpy.ops.object.select_all(action='DESELECT'); [bpy.data.objects[f'{q}-{z}'].select_set(True) for z in('cabeza','cuerpo')]; bpy.ops.export_scene.gltf(filepath=f'{A}/{q}.glb',use_selection=True,export_format='GLB')
p=json.load(open(f'{A}/{q}-cam.json')); a,b=p[0],p[1]; motor.escena((0,-6.2,1.5),(0,0,1.0),75,res=(700,900),muestras=48); sc=bpy.context.scene; sc.render.film_transparent=True; bpy.data.objects['fondo'].hide_render=True; bpy.ops.wm.save_as_mainfile(filepath=f'{A}/{q}-final.blend',compress=True)
CZ={'tung':1.62,'bal':1.76,'tral':1.62,'chi':1.66,'pat':1.62,'bom':1.68}[q]; L={'tung':215,'bal':240,'tral':170,'chi':200,'pat':190,'bom':170}[q]; k=sc.camera
def foto(ang,z,mz,l,f,r):
    k.location=(math.sin(ang)*6.2,-math.cos(ang)*6.2,z); k.data.lens=l; k.rotation_euler=(Vector((0,0,mz))-k.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x,sc.render.resolution_y=r
    for o in bpy.data.objects:
        if o.type=='LIGHT' and 'a0' not in o: o['a0']=math.atan2(o.location.x,-o.location.y); o['r']=math.hypot(o.location.x,o.location.y)
        if o.type=='LIGHT': an=o['a0']+ang; o.location.x=math.sin(an)*o['r']; o.location.y=-math.cos(an)*o['r']; o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
    motor.render(f'{A}/{q}-{f}.png')
el=math.tan(b)*6.2; foto(-a if False else -p[0]*-1*-1,1.0+el,1.0,78,'fin-cuerpo',(800,900)); foto(-p[0],CZ+el,CZ,L,'fin-cara',(900,900)); foto(-p[0]+math.radians(50),1.3,1.0,78,'fin-lado',(800,900)); foto(-p[0]+math.pi,1.3,1.0,78,'fin-atras',(800,900))
