import bpy, math, os
from mathutils import Vector
# Original Blender-built vertical 3D short: NO BRAKES
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in list(bpy.data.materials): bpy.data.materials.remove(d)
S=bpy.context.scene
S.render.engine='BLENDER_EEVEE'
S.eevee.use_gtao=True
S.eevee.gtao_distance=3
S.eevee.gtao_factor=1.35
S.eevee.use_soft_shadows=True
S.display.shading.light='STUDIO'
S.display.shading.studio_light='paint.sl'
S.display.shading.color_type='MATERIAL'
S.display.shading.show_shadows=True
S.display.shading.show_cavity=True
S.display.shading.cavity_type='BOTH'
S.display.shading.cavity_ridge_factor=1.3
S.display.shading.cavity_valley_factor=1.1
S.display.shading.background_type='WORLD'
S.display.shading.show_specular_highlight=True
S.render.resolution_x=540; S.render.resolution_y=960; S.render.resolution_percentage=100
S.render.fps=12; S.frame_start=1; S.frame_end=360
S.render.image_settings.file_format='PNG'
S.world.color=(.12,.16,.24)
S.world.use_nodes=True
bg=S.world.node_tree.nodes.get('Background')
bg.inputs['Color'].default_value=(.12,.16,.24,1)
bg.inputs['Strength'].default_value=.45
def mat(n,c,metal=0,rough=.45,emit=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
 if emit:
  ek='Emission Color' if 'Emission Color' in p.inputs else 'Emission'
  p.inputs[ek].default_value=(*c,1)
  if 'Emission Strength' in p.inputs: p.inputs['Emission Strength'].default_value=emit
 return m
dark=mat('Graphite',(.018,.026,.04),.55,.28); rubber=mat('Rubber',(.008,.01,.014),.1,.65)
red=mat('Emergency red',(.65,.018,.025),.35,.25); glass=mat('Blue glass',(.025,.12,.2),.4,.18)
white=mat('Warm white',(.8,.88,1),.05,.3,1.4); amber=mat('Warning amber',(1,.19,.015),.1,.3,2.5)
road=mat('Wet asphalt',(.025,.035,.05),.15,.3); lane=mat('Lane paint',(.8,.85,.9),.1,.25,1)
def cube(n,loc,scale,ma,bev=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bev: mod=o.modifiers.new('Soft edges','BEVEL'); mod.width=bev; mod.segments=3
 return o
def cyl(n,loc,r,depth,ma,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=loc,rotation=rot); o=bpy.context.object; o.name=n; o.data.materials.append(ma); return o
def uv(n,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc); o=bpy.context.object; o.name=n; o.scale=scale; o.data.materials.append(ma); bpy.ops.object.shade_smooth(); return o
def key(o,frame,loc=None,rot=None):
 if loc is not None: o.location=loc; o.keyframe_insert(data_path='location',frame=frame)
 if rot is not None: o.rotation_euler=rot; o.keyframe_insert(data_path='rotation_euler',frame=frame)
def aim(o,pt): o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def sun(n,rot,power,color):
 bpy.ops.object.light_add(type='SUN',location=(0,0,8),rotation=rot)
 l=bpy.context.object; l.name=n; l.data.energy=power; l.data.color=color; l.data.angle=math.radians(18)
def light(n,loc,power,color,size):
 bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name=n; l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size; aim(l,(0,0,0))
# Wet road, moving dash pattern, roadside silhouettes
cube('Highway',(0,0,-.25),(12,120,.5),road,0)
for x in [-1.7,1.7]:
 for y in range(-50,55,8): cube('Lane stripe',(x,y,.02),(.12,3,.025),lane,.01)
for side in [-1,1]:
 for y in range(-42,46,12):
  cube('Dark roadside building',(side*7,y,2.5),(2.4,5,5),dark,.15)
  cyl('Streetlight',(side*4.8,y,3.2),.07,6,dark)
  uv('Streetlight glow',(side*4.8,y,6.2),(.22,.22,.22),white)
# Car cockpit and windshield
cube('Dashboard',(0,1.2,1.15),(3.8,1.2,.42),dark,.18)
cube('Red hood',(0,3.1,.65),(3.3,2.2,.18),red,.12)
cube('Windshield top',(0,1.85,2.6),(3.8,.18,.18),dark,.08)
for x in [-1.8,1.8]: cube('A pillar',(x,1.85,1.95),(.18,.2,1.35),dark,.06)
# Omit the opaque windshield pane in this first-person render so the camera can see the road.
bpy.ops.mesh.primitive_torus_add(major_radius=.52,minor_radius=.075,major_segments=48,minor_segments=12,location=(0,.52,1.58),rotation=(math.pi/2,0,0)); wheel=bpy.context.object; wheel.name='Steering wheel rim'; wheel.data.materials.append(rubber)
cyl('Steering hub',(0,.45,1.58),.16,.16,dark,(math.pi/2,0,0))
for ang in [0,2.1,4.2]:
 sp=cube('Steering wheel spoke',(0,.46,1.58),(.075,.1,.45),dark,.025); sp.rotation_euler[1]=ang
for x in [-.8,0,.8]: cube('Dashboard screen',(x,.55,1.48),(.58,.04,.22),dark,.04)
cyl('Speedometer rim',(-.8,.47,1.55),.19,.05,white,(math.pi/2,0,0))
cube('Warning display',(0,.44,1.34),(.7,.04,.09),amber,.02)
for x in [-.52,.52]:
 sleeve=uv('Driver forearm',(x,.12,1.48),(.15,.62,.17),mat('Blue denim sleeve '+str(x),(.07,.16,.32),.05,.5)); sleeve.rotation_euler[0]=-.22
 hand=uv('Driver hand',(x*.9,.62,1.59),(.13,.16,.12),mat('Skin '+str(x),(.62,.34,.22),0,.55)); hand.rotation_euler[1]=x*.25
for x in [-.42,.42]:
 leg=uv('Driver thigh',(x,-.05,.75),(.23,.78,.24),mat('Jeans '+str(x),(.055,.1,.22),0,.7)); leg.rotation_euler[0]=-.12
 shoe=uv('Driver shoe',(x,.65,.48),(.2,.35,.13),rubber); shoe.rotation_euler[0]=-.1
# stopped vehicle and traffic light
car=cube('Stopped car ahead',(0,14,.72),(2.2,4.2,1.15),dark,.28)
cube('Rear window',(0,12.3,1.35),(1.55,.08,.45),glass,.06)
for x in [-.72,.72]: cube('Brake lamp',(x,11.88,.85),(.3,.08,.25),red,.04)
cube('Traffic signal',(3,27,4),(.55,.4,1.8),dark,.12)
for z in [4.55,4,3.45]: uv('Signal lens',(3,26.75,z),(.17,.09,.17),amber)
# Driver camera: first-person, then exterior crash angle
bpy.ops.object.camera_add(location=(0,-.8,2.25)); cam=bpy.context.object; S.camera=cam; cam.data.lens=38; cam.data.clip_end=250
aim(cam,(0,14,1.45)); drive_rot=cam.rotation_euler.copy()
sun('Large soft moonlight',(math.radians(28),math.radians(-18),math.radians(-20)),2.0,(.45,.62,1))
light('Cool dashboard fill',(0,-1,4),900,(.22,.42,1),5)
light('Red cinematic rim',(0,4,3),650,(1,.035,.015),4)
light('Moonlit road',(0,18,10),1200,(.35,.5,1),8)
key(cam,1,(0,-.8,2.25),drive_rot); key(cam,95,(0,-.8,2.25),drive_rot)
down_rot=(drive_rot.x+math.radians(38),drive_rot.y,drive_rot.z)
key(cam,100,(0,-.55,1.8),down_rot); key(cam,128,(0,-.55,1.8),down_rot)
key(cam,145,(0,-.8,2.25),drive_rot); key(cam,180,(0,-.8,2.25),drive_rot)
key(cam,210,(0,-.8,2.25),drive_rot); key(cam,240,(0,-.8,2.25),drive_rot)
cam.location=(7,8,5); aim(cam,(0,10,0)); exterior_rot=cam.rotation_euler.copy()
key(cam,250,(7,8,5),exterior_rot); key(cam,360,(5,2,4),exterior_rot)
key(car,250,(0,14,.72),(0,0,0)); key(car,290,(1,10,1.2),(math.radians(25),0,math.radians(12)))
key(car,325,(2,8,1.8),(math.radians(95),0,math.radians(35))); key(car,360,(2,8,1.8),(math.radians(95),0,math.radians(35)))
# 3D opening text
bpy.ops.object.text_add(location=(0,0,3.1),rotation=(0,0,0)); title=bpy.context.object; title.data.body='BRAKES FAILED'; title.data.size=.28; title.data.align_x='CENTER'; title.data.materials.append(amber)
title.keyframe_insert(data_path='location',frame=1); title.keyframe_insert(data_path='location',frame=60)
S.view_settings.view_transform='Standard'
S.render.image_settings.color_mode='RGBA'; S.render.image_settings.file_format='PNG'
S.camera=cam
S.frame_set(1)
S.render.filepath='/tmp/frames/frame_'; S.render.use_file_extension=True
S.render.film_transparent=False
S.render.threads_mode='FIXED'; S.render.threads=2
S.render.use_motion_blur=False
for o in bpy.data.objects:
 try:
  action=o.animation_data.action if o.animation_data else None
  if action and hasattr(action,'fcurves'):
   for fc in action.fcurves:
    for kp in fc.keyframe_points: kp.interpolation='BEZIER'
 except Exception: pass
os.makedirs('/tmp/frames',exist_ok=True)
bpy.ops.render.render(animation=True)
