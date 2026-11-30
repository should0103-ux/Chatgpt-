import bpy, math, os
from mathutils import Vector
# Original Blender-built vertical 3D short: "The Silent Witness"
# Entire scene, characters, props, lighting and camera are procedurally created here.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes,bpy.data.curves,bpy.data.materials,bpy.data.cameras,bpy.data.lights):
    pass
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=480; scene.render.resolution_y=854; scene.render.resolution_percentage=100
scene.render.fps=24; scene.frame_end=720
scene.render.image_settings.file_format='PNG'
scene.world.color=(0.025,0.025,0.04)
scene.view_settings.view_transform='AgX'
scene.render.image_settings.color_mode='RGBA'
def mat(name,color,metal=0,rough=.65,emission=None):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF'); bs.inputs['Base Color'].default_value=(*color,1); bs.inputs['Metallic'].default_value=metal; bs.inputs['Roughness'].default_value=rough
    if emission:
        ek='Emission Color' if 'Emission Color' in bs.inputs else 'Emission'
        bs.inputs[ek].default_value=(*color,1)
        if 'Emission Strength' in bs.inputs: bs.inputs['Emission Strength'].default_value=emission
    return m
navy=mat('Midnight blue',(.018,.045,.09)); wall=mat('Blue grey plaster',(.09,.14,.22)); floor=mat('Polished slate',(.035,.055,.075),.1,.35)
fur=mat('Dog charcoal fur',(.12,.16,.19)); tan=mat('Dog warm markings',(.48,.28,.12)); eye=mat('Eyes',(.008,.01,.014),.1,.18); gold=mat('Warm brass',(.65,.34,.08),.65,.28)
red=mat('Clue glow',(.9,.025,.018),0,.3,2); cyan=mat('Detective interface',(.05,.65,1),0,.25,2); white=mat('Ivory',(.8,.83,.88)); black=mat('Black',(.008,.012,.018))
def cube(name,loc,scale,material,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material)
    if bevel: mod=o.modifiers.new('Soft edges','BEVEL'); mod.width=bevel; mod.segments=2
    return o
def uv(name,loc,scale,material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=12, location=loc); o=bpy.context.object; o.name=name; o.scale=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(material); bpy.ops.object.shade_smooth(); return o
def cyl(name,loc,r,depth,material,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=r, depth=depth, location=loc, rotation=rot); o=bpy.context.object; o.name=name; o.data.materials.append(material); return o
# Interior room, built as a complete set
cube('Room floor',(0,0,-.18),(12,12,.35),floor,.08)
cube('Back wall',(0,5,2.5),(12,.25,5),wall,.08)
cube('Left wall',(-5.8,0,2.5),(.25,10,5),wall,.08)
cube('Right wall',(5.8,0,2.5),(.25,10,5),wall,.08)
# door and framed evidence photo
cube('Front door',(3.4,4.82,1.55),(1.45,.16,3.1),navy,.06)
cube('Door trim',(3.4,4.7,3.18),(1.7,.12,.12),gold,.02)
uv('Door knob',(2.86,4.62,1.45),(.07,.07,.07),gold)
cube('Evidence frame',(-2.3,4.68,2.25),(1.55,.12,1.25),black,.04)
cube('Evidence photo',(-2.3,4.59,2.25),(1.32,.04,1.02),white,.02)
uv('Photo silhouette head',(-2.3,4.55,2.48),(.19,.03,.19),black)
cube('Photo silhouette body',(-2.3,4.55,2.18),(.38,.04,.43),black,.05)
# desk and phone
cube('Desk',(0,1.8,.85),(3.8,1.3,.18),navy,.06)
for x in [-1.6,1.6]: cube('Desk leg',(x,1.8,.42),(.12,.12,.85),gold,.025)
phone=cube('Phone',(1.05,1.5,1.0),(.55,.9,.08),black,.04)
screen=cube('Phone screen',(1.05,1.5,1.05),(.47,.78,.015),cyan,.01)
# dog body and head, facing toward the door (positive Y)
uv('Dog torso',(0,-.3,.85),(.62,1.0,.48),fur)
uv('Dog chest',(0,.36,.86),(.48,.48,.52),fur)
uv('Dog head',(0,.82,1.43),(.52,.53,.5),fur)
uv('Dog muzzle',(0,1.25,1.28),(.32,.32,.22),tan)
uv('Dog nose',(0,1.53,1.33),(.13,.09,.1),black)
for x in [-.34,.34]:
    ear=uv('Dog ear',(x,.72,1.84),(.18,.16,.36),fur); ear.rotation_euler[1]=x*-.8
    uv('Dog eye',(x*.72,1.19,1.56),(.075,.05,.075),eye)
    uv('Dog brow',(x*.72,1.2,1.65),(.13,.05,.045),tan)
# legs with paws
for x in [-.42,.42]:
 for y in [-.85,.55]:
    leg=uv('Dog leg',(x,y,.43),(.19,.25,.48),fur)
    uv('Dog paw',(x,y+.05,.15),(.22,.28,.14),tan)
# tail segments
tail=uv('Dog tail',(0,-1.22,1.12),(.16,.48,.16),fur); tail.rotation_euler[0]=-.55
# detective silhouette behind camera-ish: torso and hands at desk
uv('Detective shoulder',(0,-2.0,1.35),(.8,.42,.75),navy)
for x in [-.5,.5]:
    arm=uv('Detective forearm',(x,-.7,1.05),(.18,.65,.18),wall); arm.rotation_euler[0]=-.35
    uv('Detective hand',(x,-.12,1.02),(.16,.18,.11),tan)
# red clue on dog's collar
cyl('Collar',(0,.35,1.22),.34,.12,gold,rot=(math.pi/2,0,0))
uv('Red clue pendant',(0,.4,1.02),(.12,.08,.16),red)
# overhead path marker and floating clue
for x,y in [(-2,0),(0,0),(2,0)]:
    cyl('Investigation floor marker',(x,y,.02),.18,.025,cyan)
# lights
def area(name,loc,power,color,size,target):
    bpy.ops.object.light_add(type='AREA', location=loc); l=bpy.context.object; l.name=name; l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size; l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
area('Cold moon key',(0,2,4.8),700,(.25,.48,1),5,(0,0,1))
area('Warm practical',(4,1,3.4),420,(1,.42,.12),3,(0,1,1))
area('Soft front fill',(0,-4,3),500,(.45,.7,1),4,(0,0,1))
# camera and cinematic multi-shot keyframes
bpy.ops.object.camera_add(location=(0,-4.5,2.2)); cam=bpy.context.object; scene.camera=cam; cam.data.lens=42
def camkey(frame,loc,target,lens=42):
    cam.location=loc; cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens
    cam.keyframe_insert(data_path='location',frame=frame); cam.keyframe_insert(data_path='rotation_euler',frame=frame); cam.data.keyframe_insert(data_path='lens',frame=frame)
# 30 sec story, with distinct shot blocks and camera moves
camkey(1,(0,-4.5,2.1),(0,.5,1.1),42)
camkey(72,(0,-3.4,1.85),(0,.65,1.25),48)
camkey(73,(1.8,1.2,2.3),(0,.8,1.3),55)
camkey(144,(1.3,1.6,1.9),(0,.9,1.3),58)
camkey(145,(1.05,-.1,1.55),(1.05,1.5,1.05),65)
camkey(216,(1.05,-.3,1.4),(1.05,1.5,1.05),65)
camkey(217,(-2.8,-1.2,4.8),(0,1,0),38)
camkey(288,(-2.3,-.7,4.5),(0,1,0),38)
camkey(289,(3.1,1.0,2.2),(3.4,4.8,1.5),55)
camkey(360,(2.8,2.0,2.0),(3.4,4.8,1.5),55)
camkey(361,(0,-3.2,1.7),(0,1.1,1.25),50)
camkey(432,(0,-2.5,1.6),(0,1.1,1.25),50)
camkey(433,(0,2.2,3.9),(0,0,1),40)
camkey(504,(0,2.8,3.5),(0,0,1),40)
camkey(505,(0,-3.8,2.2),(0,.5,1.2),46)
camkey(648,(0,-2.7,1.8),(0,.8,1.25),50)
camkey(720,(0,-2.4,1.7),(0,.8,1.25),50)
# smooth camera transitions
try:
 if hasattr(cam.animation_data.action,'fcurves'):
  for fc in cam.animation_data.action.fcurves:
   for k in fc.keyframe_points: k.interpolation='BEZIER'
except Exception: pass
# dog subtle breathing and tail movement
for frame in [1,36,72,108,144,180,216,252,288,324,360,396,432,468,504,540,576,612,648,684,720]:
 scene.frame_set(frame); bpy.data.objects['Dog torso'].scale.z=1 if frame%72<36 else 1.025; bpy.data.objects['Dog torso'].keyframe_insert(data_path='scale',frame=frame)
# glow/collar pulse
pend=bpy.data.objects['Red clue pendant']
for f,s in [(1,.8),(120,1.5),(240,.8),(360,1.6),(480,.8),(600,1.5),(720,.8)]:
 pend.scale=(s,s,s); pend.keyframe_insert(data_path='scale',frame=f)
# title card via text object in 3D at end, subtle in camera frame
def text_obj(body,loc,size,material):
 cu=bpy.data.curves.new('Title typography','FONT'); cu.body=body; cu.size=size; cu.extrude=.002
 ob=bpy.data.objects.new(body,cu); scene.collection.objects.link(ob); ob.location=loc; ob.data.materials.append(material); return ob
# render config
scene.render.filepath='/tmp/frames/frame_'
scene.render.image_settings.file_format='PNG'; scene.render.image_settings.color_mode='RGBA'
scene.render.film_transparent=False
scene.frame_set(1)
# Use 24fps 30 sec; render on CPU with conservative samples
scene.eevee.taa_render_samples=16
bpy.ops.wm.save_as_mainfile(filepath='/tmp/silent_witness.blend')
bpy.ops.render.render(animation=True)
