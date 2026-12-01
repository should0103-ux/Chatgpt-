# Blender 4.x/5.x Python
# NO BRAKES — Asset 01: original sports car, built procedurally from meshes.
# Run in Blender's Scripting workspace. No external models or textures are used.
import bpy, math
from mathutils import Vector

# Clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials):
    for block in list(datablocks):
        if block.users == 0:
            datablocks.remove(block)

def mat(name, color, metallic=0.0, rough=0.35):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get('Principled BSDF')
    bs.inputs['Base Color'].default_value=(*color,1)
    bs.inputs['Metallic'].default_value=metallic
    bs.inputs['Roughness'].default_value=rough
    return m

paint=mat('01 • Deep midnight metallic paint',(0.025,0.075,0.12),0.78,0.22)
rubber=mat('02 • Tire rubber',(0.018,0.021,0.024),0.0,0.78)
glass=mat('03 • Smoked glass',(0.012,0.025,0.038),0.45,0.12)
chrome=mat('04 • Brushed alloy',(0.42,0.48,0.54),0.85,0.24)
black=mat('05 • Satin black trim',(0.012,0.015,0.018),0.25,0.32)
light=mat('06 • LED white',(0.72,0.88,1.0),0.25,0.16)
red=mat('07 • Tail lamp red',(0.65,0.012,0.018),0.25,0.18)
brake=mat('08 • Brake disc',(0.28,0.30,0.32),0.75,0.3)

def bevel(obj, amount=0.08, segments=3):
    mod=obj.modifiers.new('Machined edge highlights','BEVEL'); mod.width=amount; mod.segments=segments
    obj.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL')
    return obj

def cube(name, loc, scale, material, bevel_amt=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if material: o.data.materials.append(material)
    if bevel_amt: bevel(o,bevel_amt,4)
    return o

def mesh_obj(name, verts, faces, material):
    me=bpy.data.meshes.new(name+' • mesh'); me.from_pydata(verts,[],faces); me.materials.append(material); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    return ob

def uv_sphere(name, loc, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    return o

# Main monocoque: sculpted lower shell with tapered front and rear.
stations=[
 (-2.25,0.68,0.42,0.55),(-1.85,0.82,0.43,0.68),(-1.25,0.88,0.43,0.72),
 (-0.55,0.86,0.42,0.70),(0.55,0.86,0.42,0.72),(1.35,0.82,0.42,0.68),(1.95,0.72,0.42,0.60),(2.2,0.62,0.43,0.52)]
verts=[]; faces=[]
# cross section around each station (left bottom -> left shoulder -> top -> right shoulder -> right bottom)
for y,w,zlo,zhi in stations:
    ring=[(-w,zlo),(-w*1.02,zlo+0.18),(-w*0.94,zhi-0.08),(-w*0.68,zhi),(w*0.68,zhi),(w*0.94,zhi-0.08),(w*1.02,zlo+0.18),(w,zlo)]
    for x,z in ring: verts.append((x,y,z))
n=8
for i in range(len(stations)-1):
    for j in range(n):
        a=i*n+j; b=i*n+(j+1)%n; c=(i+1)*n+(j+1)%n; d=(i+1)*n+j
        faces.append((a,b,c,d))
faces.append(tuple(range(n-1,-1,-1)))
faces.append(tuple((len(stations)-1)*n+j for j in range(n)))
shell=mesh_obj('CAR • sculpted lower body shell',verts,faces,paint)
solid=shell.modifiers.new('Body shell thickness','SOLIDIFY'); solid.thickness=0.035
bevel(shell,0.035,3)

# Hood sculpting, front splitter, rear diffuser and deck.
cube('Front carbon splitter',(0,-2.12,0.40),(1.78,0.28,0.08),black,0.035)
cube('Rear diffuser',(0,2.02,0.39),(1.48,0.30,0.12),black,0.04)
cube('Rear deck',(0,1.55,0.69),(1.28,0.55,0.12),paint,0.08)
# Cabin / roof: tapered polygon volume, glass panels separately layered.
cab_verts=[
 (-0.68,-0.78,0.68),(0.68,-0.78,0.68),(-0.53,-0.25,1.24),(0.53,-0.25,1.24),
 (-0.53,0.75,1.20),(0.53,0.75,1.20),(-0.72,1.02,0.68),(0.72,1.02,0.68)]
cab_faces=[(0,1,3,2),(2,3,5,4),(4,5,7,6),(0,2,4,6),(1,7,5,3),(0,6,7,1)]
cabin=mesh_obj('CAR • cabin frame volume',cab_verts,cab_faces,black)
bevel(cabin,0.025,2)
# Windshield and rear glass as tinted slanted panels.
mesh_obj('CAR • front windshield',[(-0.59,-0.74,0.75),(0.59,-0.74,0.75),(0.47,-0.28,1.17),(-0.47,-0.28,1.17)],[(0,1,2,3)],glass)
mesh_obj('CAR • rear glass',[(-0.47,0.78,1.14),(0.47,0.78,1.14),(0.66,0.98,0.75),(-0.66,0.98,0.75)],[(0,1,2,3)],glass)
# Side windows, both sides.
for side in (-1,1):
    mesh_obj('CAR • side window',[(side*0.70,-0.65,0.77),(side*0.70,-0.22,1.14),(side*0.70,0.68,1.10),(side*0.70,0.90,0.77)],[(0,1,2,3)],glass)

# Four detailed wheels: tire, sidewall ring, alloy rim, hub, brake disc and spokes.
for side in (-1,1):
  for y in (-1.35,1.35):
    x=side*0.91; z=0.48
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34,minor_radius=0.115,major_segments=48,minor_segments=16,location=(x,y,z),rotation=(math.pi/2,0,0))
    tire=bpy.context.object; tire.name='WHEEL • performance tire'; tire.data.materials.append(rubber)
    for p in tire.data.polygons: p.use_smooth=True
    # Rim face at outer side
    face_y=y+side*0.105
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.265,depth=0.045,location=(x,face_y,z),rotation=(math.pi/2,0,0))
    rim=bpy.context.object; rim.name='WHEEL • forged alloy rim'; rim.data.materials.append(chrome); bevel(rim,0.012,2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=0.205,depth=0.025,location=(x,face_y+side*0.03,z),rotation=(math.pi/2,0,0))
    disc=bpy.context.object; disc.name='WHEEL • ventilated brake disc'; disc.data.materials.append(brake)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=0.075,depth=0.06,location=(x,face_y+side*0.05,z),rotation=(math.pi/2,0,0))
    hub=bpy.context.object; hub.name='WHEEL • center lock hub'; hub.data.materials.append(black); bevel(hub,0.01,2)
    # Five tapered spokes, radial on wheel face.
    for k in range(5):
        a=2*math.pi*k/5
        spoke=cube('WHEEL • forged spoke',(x+math.sin(a)*0.145,face_y+side*0.045,z+math.cos(a)*0.145),(0.055,0.035,0.19),chrome,0.012)
        spoke.rotation_euler[1]=a

# Headlamp housings and LED signatures.
for side in (-1,1):
    cube('LIGHT • front housing',(side*0.56,-2.04,0.57),(0.42,0.10,0.12),black,0.045)
    cube('LIGHT • front LED strip',(side*0.56,-2.095,0.59),(0.31,0.025,0.035),light,0.012)
    cube('LIGHT • rear housing',(side*0.50,2.06,0.57),(0.44,0.08,0.10),black,0.035)
    cube('LIGHT • rear LED strip',(side*0.50,2.105,0.59),(0.36,0.025,0.025),red,0.01)
# Grille, vents and mirrors.
cube('FRONT • lower grille',(0,-2.13,0.49),(0.72,0.035,0.16),black,0.025)
for i in range(7):
    cube('FRONT • grille slat',(0,-2.155,0.43+i*0.018),(0.66,0.012,0.008),chrome,0.003)
for side in (-1,1):
    cube('SIDE • mirror stem',(side*0.78,-0.48,0.84),(0.16,0.06,0.035),black,0.02)
    uv_sphere('SIDE • aerodynamic mirror',(side*0.90,-0.48,0.87),(0.13,0.09,0.065),paint)
    cube('SIDE • mirror glass',(side*1.00,-0.49,0.88),(0.012,0.06,0.035),glass,0.008)
# Door seams, handles, side skirts and fender accents.
for side in (-1,1):
    cube('SIDE • carbon side skirt',(side*0.88,0,0.39),(0.10,1.55,0.08),black,0.025)
    cube('SIDE • door handle',(side*0.86,0.35,0.70),(0.025,0.16,0.025),chrome,0.01)
    cube('SIDE • fender vent',(side*0.88,-0.95,0.68),(0.025,0.25,0.08),black,0.012)
# Rear wing on sculpted supports.
for side in (-1,1):
    cube('REAR • wing support',(side*0.48,1.82,0.83),(0.06,0.10,0.32),black,0.025)
cube('REAR • aerodynamic wing',(0,1.85,1.00),(1.55,0.28,0.07),black,0.035)
# Interior foundation visible through glass.
cube('INTERIOR • floor',(0,0.05,0.62),(1.20,1.45,0.08),black,0.04)
for side in (-1,1):
    cube('INTERIOR • sport seat',(side*0.31,0.20,0.82),(0.34,0.42,0.40),black,0.10)
cube('INTERIOR • dashboard',(0,-0.57,0.79),(1.18,0.24,0.18),black,0.06)

# Studio ground, camera and lights for asset inspection.
ground=mat('Studio • charcoal',(0.025,0.032,0.04),0.15,0.55)
cube('STUDIO • floor',(0,0,-0.08),(200,200,0.1),ground,0)
def area(name,loc,power,size,color,target):
    bpy.ops.object.light_add(type='AREA',location=loc); o=bpy.context.object; o.name=name
    o.data.energy=power; o.data.shape='DISK'; o.data.size=size; o.data.color=color
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
area('STUDIO • key softbox',(4,-4,6),1800,5,(0.72,0.84,1.0),(0,0,0.5))
area('STUDIO • rim strip',(-4,2,4),2200,4,(0.25,0.55,1.0),(0,0,0.6))
area('STUDIO • warm fill',(2,5,3),1300,3,(1.0,0.55,0.28),(0,0,0.5))
bpy.ops.object.camera_add(location=(5,-7,3.1))
cam=bpy.context.object; cam.name='CAMERA • car three-quarter inspection'
cam.rotation_euler=(Vector((0,0,0.55))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=55; bpy.context.scene.camera=cam

scene=bpy.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=50
scene.render.image_settings.file_format='PNG'
scene.render.filepath='output/no-brakes-car-v01.png'
scene.world.color=(0.025,0.025,0.025)
# Set camera view and save asset file.
bpy.ops.object.select_all(action='DESELECT')
shell.select_set(True); bpy.context.view_layer.objects.active=shell
import os\nos.makedirs('output', exist_ok=True)\nbpy.ops.wm.save_as_mainfile(filepath='output/no-brakes-car-v01.blend')\nbpy.ops.render.render(write_still=True)\nprint('NO BRAKES asset 01 created and saved: output/no-brakes-car-v01.blend')\n
