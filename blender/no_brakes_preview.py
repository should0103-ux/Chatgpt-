import bpy, math, os
from mathutils import Vector
# Original Blender-built vertical 3D short: "NO BRAKES"
# All geometry, lighting, cameras, animation and graphics are generated here.
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
for d in bpy.data.materials: bpy.data.materials.remove(d)
S=bpy.context.scene
S.render.engine='BLENDER_EEVEE_NEXT'
S.render.resolution_x=360; S.render.resolution_y=640; S.render.resolution_percentage=100
S.render.fps=15; S.frame_start=1; S.frame_end=450
S.render.image_settings.file_format='PNG'
S.world.color=(0.015,0.02,0.035)
S.view_settings.view_transform='AgX'
def mat(n,c,metal=0,rough=.45,emit=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
 if emit: p.inputs['Emission Color'].default_value=(*c,1); p.inputs['Emission Strength'].default_value=emit
 return m
dark=mat('Midnight graphite',(.018,.026,.04),.55,.28); rubber=mat('Rubber',(.008,.01,.014),.1,.65)
red=mat('Emergency red',(.65,.018,.025),.35,.25); glass=mat('Glass blue',(.025,.12,.2),.4,.18)
white=mat('Warm white',(.8,.88,1),.05,.3,1.4); amber=mat('Amber warning',(1,.19,.015),.1,.3,2.5)
road=mat('Wet asphalt',(.025,.035,.05),.15,.3); lane=mat('Lane paint',(.8,.85,.9),.1,.25,1)
green=mat('Signal red glow',(1,.015,.01),0,.2,4)
def cube(n,loc,scale,ma,bev=.08):
 bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=n; o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(ma)
 if bev: mod=o.modifiers.new('Soft manufactured edges','BEVEL'); mod.width=bev; mod.segments=3; o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
 return o
def cyl(n,loc,r,depth,ma,rot=(0,0,0)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r, depth=depth, location=loc, rotation=rot); o=bpy.context.object; o.name=n; o.data.materials.append(ma); return o
def uv(n,loc,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc); o=bpy.context.object; o.name=n; o.scale=scale; o.data.materials.append(ma); bpy.ops.object.shade_smooth(); return o
def key(o,frame,loc=None,rot=None):
 if loc is not None: o.location=loc; o.keyframe_insert(data_path='location',frame=frame)
 if rot is not None: o.rotation_euler=rot; o.keyframe_insert(data_path='rotation_euler',frame=frame)
def textobj(body,loc,size,ma,rot=(math.pi/2,0,0)):
 bpy.ops.object.text_add(location=loc,rotation=rot); o=bpy.context.object; o.data.body=body; o.data.size=size; o.data.align_x='CENTER'; o.data.extrude=.006; o.data.materials.append(ma); return o
# Road extends toward horizon; road and lane marks slide to sell motion.
cube('Endless wet highway',(0,0,-.25),(12,120,.5),road,0)
for x in [-1.7,1.7]:
 for y in range(-50,55,8): cube('Dashed lane marker',(x,y,.02),(.12,3,.025),lane,.01)
# Stylized roadside silhouettes and light poles
for side in [-1,1]:
 for y in range(-42,46,12):
  cube('Roadside dark building',(side*7,y,2.5),(2.4,5,5),dark,.15)
  pole=cyl('Streetlight pole',(side*4.8,y,3.2),.07,6,dark)
  uv('Streetlight glow',(side*4.8,y,6.2),(.22,.22,.22),white)
# Interior framing, dash, windshield, hood
cube('Dashboard',(0,1.2,1.15),(3.8,1.2,.42),dark,.18)
cube('Hood',(0,3.1,.65),(3.3,2.2,.18),red,.12)
cube('Windshield frame top',(0,1.85,2.6),(3.8,.18,.18),dark,.08)
for x in [-1.8,1.8]: cube('A pillar',(x,1.85,1.95),(.18,.2,1.35),dark,.06)
cube('Windshield',(0,1.88,2.05),(3.35,.035,1.05),glass,.02)
# wheel and steering hub
wheel=cyl('Steering wheel',(0,.52,1.58),.58,.12,rubber,(math.pi/2,0,0))
hub=cyl('Steering center',(0,.45,1.58),.19,.16,dark,(math.pi/2,0,0))
for x in [-.8,0,.8]:
 cube('Dashboard display',(x,.55,1.48),(.58,.04,.22),dark,.04)
# speedometer ring and warning light
ring=cyl('Speedometer rim',(-.8,.47,1.55),.19,.05,white,(math.pi/2,0,0))
cube('Warning panel',(0,.44,1.34),(.7,.04,.09),amber,.02)
# hands/arms
for x in [-.5,.5]:
 arm=uv('Driver forearm',(x,.5,1.25),(.16,.48,.16),mat('Sleeve'+str(x),(.08,.1,.15),.1,.45))
 arm.rotation_euler[0]=-.25
# Traffic car ahead
car=cube('Stopped car ahead',(0,14,.72),(2.2,4.2,1.15),dark,.28)
cube('Rear window',(0,12.3,1.35),(1.55,.08,.45),glass,.06)
for x in [-.72,.72]: cube('Brake lamp',(x,11.88,.85),(.3,.08,.25),red,.04)
# traffic light far
cube('Traffic signal housing',(3,27,4),(.55,.4,1.8),dark,.12)
for z in [4.55,4,3.45]: uv('Traffic signal lens',(3,26.75,z),(.17,.09,.17),green)
# crash debris props
debris=[]
for i in range(12):
 o=cube('Flying debris',(0,0,0),(.12,.12,.12),amber,.02); debris.append(o); o.hide_render=True
# Camera and cinematic lighting
bpy.ops.object.camera_add(location=(0,-1.5,1.75)); cam=bpy.context.object; S.camera=cam
cam.data.lens=34
def aim(o,pt): o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
aim(cam,(0,10,1.5))
def light(n,loc,power,color,size):
 bpy.ops.object.light_add(type='AREA',location=loc); l=bpy.context.object; l.name=n; l.data.energy=power; l.data.color=color; l.data.shape='DISK'; l.data.size=size; aim(l,(0,0,0))
light('Cool dashboard fill',(0,-1,4),450,(.22,.42,1),5)
light('Red cinematic rim',(0,4,3),650,(1,.035,.015),4)
light('Road moonlight',(0,18,10),1200,(.35,.5,1),8)
# camera animation: driving -> glance down -> exterior crash -> final impact
key(cam,1,(0,-1.5,1.75),(0,0,0))
key(cam,105,(0,-1.5,1.75),(0,0,0))
key(cam,135,(0,-.6,1.25),(math.radians(22),0,0))
key(cam,165,(0,-1.5,1.75),(0,0,0))
# key camera look toward stopped traffic
key(cam,260,(0,-1.2,1.8),(math.radians(-3),0,0))
# Exterior reveal camera and car movement
key(cam,300,(7,8,5),(math.radians(12),0,math.radians(35)))
aim(cam,(0,10,0))
key(cam,450,(5,2,4),(math.radians(20),0,math.radians(25)))
# animate car collision and roll
key(car,300,(0,14,.72),(0,0,0)); key(car,360,(1,10,1.2),(math.radians(25),0,math.radians(12))); key(car,420,(2,8,1.8),(math.radians(95),0,math.radians(35))); key(car,450,(2,8,1.8),(math.radians(95),0,math.radians(35)))
# Title cards as 3D text in front of camera in shot timing
def card(body,frame1,frame2):
 o=textobj(body,(0,-.1,3.4),.32,white,rot=(0,0,0)); o.location=(0,0,3.4); o.keyframe_insert('location',frame=frame1); o.location=(0,0,3.4); o.keyframe_insert('location',frame=frame2)
# Simple shot labels / story beats
t=textobj('BRAKES FAILED',(0,-.1,3.1),.28,amber,rot=(0,0,0)); t.location=(0,-.1,3.1); t.keyframe_insert('location',frame=1); t.location=(0,-.1,3.1); t.keyframe_insert('location',frame=60)
# world/film settings
S.render.image_settings.color_mode='RGBA'
S.render.filepath='/tmp/frames/frame_'
S.render.use_file_extension=True
S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.film_transparent=False
S.render.engine='BLENDER_EEVEE_NEXT'
S.eevee.taa_render_samples=16
# Motion blur
S.render.use_motion_blur=True
S.render.filepath='/tmp/frames/frame_'
# optimize animation interpolation smooth
for o in bpy.data.objects:
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for kp in fc.keyframe_points: kp.interpolation='BEZIER'
os.makedirs('/tmp/frames',exist_ok=True)
bpy.ops.render.render(animation=True)
