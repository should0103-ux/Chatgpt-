import bpy, math, os
from mathutils import Vector

# NO BRAKES — detailed, original Blender-built first-person driving sequence.
# Coordinate convention: +Y is forward, +Z is up.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for d in list(bpy.data.materials):
    bpy.data.materials.remove(d)

S = bpy.context.scene
S.render.engine = 'BLENDER_EEVEE'
S.eevee.use_gtao = True
S.eevee.gtao_distance = 3.0
S.eevee.gtao_factor = 1.25
S.eevee.use_soft_shadows = True
S.render.resolution_x = 540
S.render.resolution_y = 960
S.render.resolution_percentage = 100
S.render.fps = 32
S.frame_start = 1
S.frame_end = 960
S.render.image_settings.file_format = 'PNG'
S.render.image_settings.color_mode = 'RGBA'
S.render.film_transparent = False
S.render.threads_mode = 'FIXED'
S.render.threads = 2
S.view_settings.view_transform = 'Standard'
S.view_settings.look = 'None'  # Blender 3.0 compatible
S.view_settings.exposure = 0
S.view_settings.gamma = 1
S.world.use_nodes = True
world_bg = S.world.node_tree.nodes.get('Background')
world_bg.inputs['Color'].default_value = (0.28, 0.42, 0.58, 1)
world_bg.inputs['Strength'].default_value = 0.55

def material(name, color, metallic=0.0, rough=0.5, emission=0.0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = rough
    if emission:
        key = 'Emission Color' if 'Emission Color' in p.inputs else 'Emission'
        p.inputs[key].default_value = (*color, 1)
        if 'Emission Strength' in p.inputs:
            p.inputs['Emission Strength'].default_value = emission
    return m

black = material('Soft black dashboard vinyl', (0.018,0.023,0.03), 0.05, 0.72)
rubber = material('Tire and steering rubber', (0.008,0.011,0.014), 0.0, 0.88)
dark_plastic = material('Textured charcoal trim', (0.035,0.045,0.055), 0.12, 0.55)
leather = material('Steering leather', (0.025,0.03,0.035), 0.05, 0.48)
silver = material('Brushed metal', (0.38,0.42,0.46), 0.78, 0.28)
chrome = material('Chrome highlights', (0.68,0.72,0.75), 0.85, 0.18)
glass = material('Tinted blue glass', (0.025,0.09,0.14), 0.35, 0.14)
screen = material('Instrument display glass', (0.005,0.012,0.019), 0.25, 0.12)
white = material('Gauge white', (0.86,0.9,0.95), 0.08, 0.25, 0.7)
red = material('Toyota red paint', (0.66,0.035,0.018), 0.58, 0.23)
orange = material('Orange hatchback paint', (0.95,0.19,0.018), 0.48, 0.24)
taillight = material('Tail lamp red', (0.9,0.015,0.008), 0.1, 0.22, 1.6)
amber = material('Amber warning light', (1.0,0.25,0.015), 0.1, 0.25, 2.0)
blue = material('Blue denim', (0.045,0.105,0.22), 0.0, 0.85)
skin = material('Warm natural skin', (0.58,0.32,0.19), 0.0, 0.68)
road_mat = material('Fine asphalt', (0.045,0.055,0.064), 0.03, 0.95)
lane_mat = material('Road marking white', (0.86,0.86,0.81), 0.0, 0.75, 0.18)
yellow = material('Center line yellow', (0.96,0.68,0.04), 0.0, 0.7, 0.12)
grass = material('Roadside grass', (0.075,0.22,0.075), 0.0, 0.95)
bark = material('Tree bark', (0.16,0.075,0.035), 0.0, 0.95)
leaves = material('Leaf canopy', (0.06,0.22,0.075), 0.0, 0.9)
leaves2 = material('Sunlit foliage', (0.11,0.31,0.09), 0.0, 0.9)
concrete = material('Concrete and road structures', (0.34,0.37,0.38), 0.0, 0.9)
skyblue = material('Sky-reflective glass', (0.09,0.23,0.31), 0.24, 0.22)

def cube(name, loc, dims, ma, bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if ma: o.data.materials.append(ma)
    if bevel:
        b = o.modifiers.new('Rounded manufactured edges', 'BEVEL')
        b.width = bevel
        b.segments = 3
        o.modifiers.new('Weighted corner normals', 'WEIGHTED_NORMAL')
    return o

def sphere(name, loc, scale, ma, segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=16, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    if ma: o.data.materials.append(ma)
    bpy.ops.object.shade_smooth()
    return o

def cylinder(name, loc, radius, depth, ma, rot=(0,0,0), vertices=40):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if ma: o.data.materials.append(ma)
    b = o.modifiers.new('Cylinder edge bevel', 'BEVEL')
    b.width = min(0.025, radius*0.12)
    b.segments = 2
    o.modifiers.new('Cylinder normals', 'WEIGHTED_NORMAL')
    return o

def torus(name, loc, major, minor, ma, rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major, minor_radius=minor, major_segments=64, minor_segments=12, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    if ma: o.data.materials.append(ma)
    bpy.ops.object.shade_smooth()
    return o

def segment(name, a, b, radius, ma):
    mid = (Vector(a)+Vector(b))*0.5
    direction = Vector(b)-Vector(a)
    o = cylinder(name, mid, radius, direction.length, ma, vertices=24)
    o.rotation_euler = direction.to_track_quat('Z','Y').to_euler()
    sphere(name+' joint A', a, (radius,radius,radius), ma, 16)
    sphere(name+' joint B', b, (radius,radius,radius), ma, 16)
    return o

def aim(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()

def make_camera(name, loc, target, lens=38):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.object
    c.name = name
    c.data.lens = lens
    c.data.clip_end = 300
    aim(c, target)
    return c

def key(obj, frame, loc=None, rot=None):
    if loc is not None:
        obj.location = loc
        obj.keyframe_insert(data_path='location', frame=frame)
    if rot is not None:
        obj.rotation_euler = rot
        obj.keyframe_insert(data_path='rotation_euler', frame=frame)

# ---------- Highway environment ----------
cube('Wide highway asphalt', (0,53,-0.28), (14,112,0.55), road_mat, 0.05)
cube('Left grass shoulder', (-9,53,-0.45), (5,112,0.25), grass, 0.03)
cube('Right grass shoulder', (9,53,-0.45), (5,112,0.25), grass, 0.03)
for x in (-5.8,5.8):
    cube('Solid highway edge line', (x,53,0.015), (0.14,112,0.035), lane_mat, 0.01)
for y in range(2,112,7):
    cube('Broken lane marking', (-1.9,y,0.022), (0.13,3.5,0.035), lane_mat, 0.008)
    cube('Broken lane marking', (1.9,y,0.022), (0.13,3.5,0.035), lane_mat, 0.008)
for y in range(4,112,18):
    for side in (-1,1):
        x=side*8.4
        trunk=cylinder('Highway tree trunk',(x,y,1.6),0.22,3.2,bark,vertices=12)
        sphere('Tree foliage crown',(x,y,3.8),(1.05,1.0,1.4),leaves,16)
        sphere('Tree foliage cluster',(x+side*.48,y+.2,4.35),(.72,.7,.85),leaves2,16)
        sphere('Tree foliage cluster',(x-side*.42,y-.25,4.15),(.78,.72,.9),leaves,16)
        if y%36==4:
            cube('Highway lamp pole',(side*6.7,y,3.8),(.12,.12,7.6),silver,.035)
            cube('Streetlight arm',(side*6.25,y,7.4),(.9,.12,.12),silver,.04)
            sphere('Streetlight LED',(side*5.85,y,7.32),(.2,.12,.09),white,16)
# distant rolling hills
for side in (-1,1):
    for j in range(4):
        sphere('Distant green hill',(side*(12+j*3),28+j*25,1.5),(7,17,3.5+j*.4),grass,16)

# ---------- Road signs ----------
def road_sign(x,y,kind):
    cylinder('Road sign post',(x,y,1.8),.075,3.6,silver)
    board=cube(kind+' sign board',(x,y,3.25),(1.35,.12,1.5),lane_mat,.05)
    board.rotation_euler[2]=0
    bpy.ops.object.text_add(location=(x,y-.085,3.55),rotation=(math.pi/2,0,0))
    t=bpy.context.object; t.name=kind+' sign text'; t.data.body='SPEED\\nLIMIT\\n55' if kind=='Speed Limit' else kind
    t.data.size=.24; t.data.align_x='CENTER'; t.data.align_y='CENTER'; t.data.space_line=0.8; t.data.materials.append(dark_plastic)
    return board
road_sign(5.1,43,'Speed Limit')

# ---------- Detailed first-person Toyota-inspired cockpit ----------
# cabin floor and door interiors
cube('Driver cabin floor',(0,-.1,.22),(4.2,2.9,.22),dark_plastic,.08)
for x in (-1.94,1.94):
    cube('Interior door panel',(x,.15,.82),(.18,2.15,1.05),black,.08)
    cube('Door brushed trim',(x*.98,.28,.63),(.04,1.25,.055),silver,.02)
    cube('Door armrest',(x*.96,-.05,.9),(.18,.82,.12),dark_plastic,.06)
    cube('Door handle',(x*.94,.35,1.05),(.055,.22,.06),chrome,.025)
# broad sculpted dashboard, upper brow and passenger trim
cube('Dashboard main sculpted shell',(0,.65,1.08),(4.0,.92,.48),black,.18)
cube('Dashboard upper brow',(0,.53,1.38),(4.0,.82,.14),dark_plastic,.12)
cube('Lower dashboard fascia',(0,.52,.79),(3.85,.78,.18),black,.07)
cube('Passenger glovebox',(1.15,.18,.89),(1.25,.12,.34),dark_plastic,.06)
cube('Glovebox chrome latch',(1.12,.10,1.02),(.34,.035,.035),chrome,.015)
# instrument binnacle and two gauge faces
cube('Instrument binnacle',(0,.12,1.48),(1.55,.3,.48),black,.16)
for gx,gr in [(-.39,.235),(.34,.235)]:
    cylinder('Gauge dark face',(gx,-.045,1.48),gr,.055,screen,(math.pi/2,0,0))
    torus('Gauge silver bezel',(gx,-.085,1.48),gr,.022,chrome,(math.pi/2,0,0))
    # tick marks and numerals around the circular dial
    for i in range(11):
        a=math.radians(-130+i*26)
        x=gx+math.sin(a)*gr*.79
        z=1.48+math.cos(a)*gr*.79
        mark=cube('Gauge white tick',(x,-.12,z),(.018,.018,.055 if i%2==0 else .035),white,.006)
        mark.rotation_euler[1]=-a
    needle=cube('Gauge red needle',(gx,-.145,1.48),(.018,.025,gr*.62),taillight,.008)
    needle.rotation_euler[1]=math.radians(-38)
    needle['gauge_needle']=True
    needle.keyframe_insert(data_path='rotation_euler',frame=1)
    needle.rotation_euler[1]=math.radians(45)
    needle.keyframe_insert(data_path='rotation_euler',frame=180)
    needle.rotation_euler[1]=math.radians(72)
    needle.keyframe_insert(data_path='rotation_euler',frame=290)
# central digital display and warning icons
cube('Center multi-information display',(0,.0,1.43),(.43,.045,.17),screen,.025)
for x in (-.14,0,.14):
    sphere('Dashboard indicator',(x,-.035,1.43),(.025,.018,.025),amber if x==0 else white,12)
# steering wheel: rim, hub, spokes, emblem and controls
wheel_center=(0,-.48,1.18)
wheel=torus('Leather steering wheel rim',wheel_center,.56,.075,leather,(math.pi/2,0,0))
hub=cylinder('Steering wheel central horn',(0,-.56,1.18),.19,.13,dark_plastic,(math.pi/2,0,0))
torus('Steering hub chrome ring',(0,-.64,1.18),.13,.012,chrome,(math.pi/2,0,0))
for angle in (0,2.35,4.0):
    sp=cube('Steering wheel spoke',(0,-.57,1.18),(.095,.09,.48),dark_plastic,.035)
    sp.rotation_euler[1]=angle
# Toyota-inspired oval emblem
torus('Oval steering emblem outer',(0,-.665,1.18),.083,.012,chrome,(math.pi/2,0,0))
torus('Oval emblem inner',(0,-.675,1.18),.042,.009,chrome,(math.pi/2,0,0))
for side in (-1,1):
    for j in range(3):
        cube('Steering wheel multifunction button',(side*.115,-.66,1.13+j*.045),(.045,.018,.025),silver,.008)
# shift paddles and stalks
for side in (-1,1):
    segment('Steering column stalk',(side*.42,-.45,1.26),(side*.55,-.12,1.30),.035,black)
# realistic arm sleeves, forearms, hands and fingers resting on wheel
for side in (-1,1):
    shoulder=(side*1.45,-.02,.96)
    elbow=(side*.94,-.37,1.06)
    wrist=(side*.49,-.60,1.22)
    segment('Blue denim sleeve',shoulder,elbow,.17,blue)
    segment('Exposed forearm',elbow,wrist,.105,skin)
    sphere('Driver hand',(side*.43,-.64,1.23),(.16,.11,.115),skin,20)
    for j in range(4):
        xx=side*(.36+j*.045)
        segment('Curled steering fingers',(xx,-.70,1.22),(xx,-.73,1.15),.026,skin)
# windshield opening, pillars and rear-view mirror
for side in (-1,1):
    pillar=cube('Windshield A pillar',(side*1.78,1.12,1.98),(.17,.2,1.42),dark_plastic,.055)
    pillar.rotation_euler[1]=side*math.radians(-7)
cube('Windshield top frame',(0,1.12,2.68),(3.65,.18,.16),dark_plastic,.06)
cube('Rear-view mirror stem',(0,.92,2.45),(.065,.08,.38),silver,.025)
cube('Rear-view mirror',(0,.75,2.25),(.58,.12,.2),black,.07)
# Air vents, audio head unit, climate controls and knobs
for x in (-1.2,-.83,.83,1.2):
    cube('Dashboard air vent',(x,.045,1.12),(.28,.055,.12),screen,.025)
    for z in range(3):
        cube('Vent slat',(x,.005,1.085+z*.028),(.22,.018,.012),silver,.004)
cube('Center audio head unit',(0,.02,.99),(1.08,.09,.28),screen,.04)
cube('Audio display glow',(0,-.035,1.02),(.64,.012,.095),skyblue,.012)
for x in (-.43,.43):
    cylinder('Audio control knob',(x,-.05,.99),.075,.05,silver,(math.pi/2,0,0),24)
cube('Climate control panel',(0,.02,.72),(1.2,.12,.2),dark_plastic,.04)
for x in (-.38,0,.38):
    cylinder('Climate dial',(x,-.06,.72),.075,.055,chrome,(math.pi/2,0,0),32)
    cylinder('Climate dial center',(x,-.095,.72),.045,.02,black,(math.pi/2,0,0),24)
# Center console, gear selector and hand brake
cube('Center console tunnel',(.68,.15,.48),(.82,1.75,.28),black,.12)
cube('Gear selector surround',(.68,.28,.65),(.5,.58,.055),silver,.04)
cube('Gear selector black inset',(.68,.28,.685),(.39,.46,.035),black,.025)
segment('Gear shift shaft',(.68,.3,.72),(.68,.46,.98),.045,silver)
sphere('Gear selector leather knob',(.68,.46,.99),(.13,.14,.12),leather,20)
for i,label in enumerate(('P','R','N','D')):
    bpy.ops.object.text_add(location=(.92,.11+i*.105,.72),rotation=(math.pi/2,0,0))
    tx=bpy.context.object; tx.name='Gear indicator '+label; tx.data.body=label; tx.data.size=.07; tx.data.materials.append(white)
cube('Handbrake base',(.28,.28,.56),(.19,.55,.12),dark_plastic,.04)
segment('Handbrake lever',(.28,.22,.63),(.28,.53,.82),.035,silver)
# seats and driver lower body
for side in (-1,1):
    seat=cube('Front seat cushion',(side*.95,-.35,.48),(.78,1.15,.35),black,.16)
    back=cube('Front seat back',(side*.95,.45,1.02),(.82,.35,1.12),black,.16)
    sphere('Seat headrest',(side*.95,.52,1.72),(.38,.23,.27),black,20)
# jeans-covered thighs and shoes; articulated pedal foot
for side in (-1,1):
    leg=sphere('Driver denim thigh',(side*.43,-.18,.51),(.3,.72,.25),blue,24)
    shoe=sphere('Driver sneaker',(side*.39,.55,.34),(.2,.38,.13),rubber,20)
    shoe['pedal_foot']=True
    shoe.keyframe_insert(data_path='location',frame=1)
    shoe.location=(side*.39,.82,.37)
    shoe.keyframe_insert(data_path='location',frame=72)
    shoe.location=(side*.39,.55,.34)
    shoe.keyframe_insert(data_path='location',frame=100)
# pedals in footwell
for x in (-.28,.32):
    ped=cube('Metal pedal',(x,1.02,.52),(.22,.11,.3),silver,.035)
    for z in range(4):
        cube('Pedal rubber grip',(x, .955,.42+z*.055),(.15,.025,.018),rubber,.006)
# footwell carpet and cabin trim
cube('Footwell dark carpet',(0,.68,.16),(1.6,1.0,.1),rubber,.03)

# ---------- Traffic vehicles built as real 3D forms ----------
def build_car(name, loc, paint, scale=1.0):
    root=bpy.data.objects.new(name+' animated root',None)
    S.collection.objects.link(root)
    made=[]
    def part(obj):
        obj.parent=root
        obj.matrix_parent_inverse=root.matrix_world.inverted()
        made.append(obj)
        return obj
    def c(n,p,d,m,b=0):
        return part(cube(name+' '+n,p,tuple(v*scale for v in d),m,b*scale))
    def s(n,p,d,m):
        return part(sphere(name+' '+n,p,tuple(v*scale for v in d),m,20))
    def cy(n,p,r,h,m,rot=(math.pi/2,0,0)):
        return part(cylinder(name+' '+n,p,r*scale,h*scale,m,rot,32))
    c('lower body',(0,0,.72),(2.08,4.35,.82),paint,.22)
    c('hood',(0,1.43,1.1),(1.96,1.38,.25),paint,.12)
    c('trunk',(0,-1.58,1.1),(1.96,1.05,.27),paint,.1)
    c('roof',(0,-.15,1.68),(1.62,1.9,.18),paint,.08)
    c('front windshield',(0,.72,1.43),(1.56,.08,.72),glass,.04)
    c('rear windshield',(0,-1.0,1.43),(1.56,.08,.65),glass,.04)
    for side in (-1,1):
        c('side window',(side*.84,-.12,1.43),(.055,1.45,.58),skyblue,.025)
        c('side mirror',(side*1.1,.77,1.26),(.22,.32,.18),dark_plastic,.08)
        c('headlight',(side*.72,2.19,.91),(.42,.08,.22),white,.045)
        c('rear lamp',(side*.75,-2.2,.9),(.34,.07,.24),taillight,.04)
        for yy in (-1.38,1.38):
            cy('rubber tire',(side*1.02,yy,.48),.43,.25,rubber)
            cy('wheel alloy hub',(side*1.16,yy,.48),.22,.035,chrome)
            cy('wheel center cap',(side*1.185,yy,.48),.085,.04,dark_plastic)
    c('front grille',(0,2.205,.72),(.85,.055,.2),dark_plastic,.035)
    c('front bumper',(0,2.12,.43),(2.05,.18,.2),paint,.06)
    c('rear bumper',(0,-2.13,.43),(2.05,.18,.2),paint,.06)
    for x in (-.45,.45):
        c('rear badge',(x,-2.25,.77),(.22,.025,.08),chrome,.015)
    return root

orange_car=build_car('Orange hatchback ahead',(0,0,0),orange,.78)
orange_car.location=(0,33,0)
# Additional distant traffic
for idx,(x,y,ma) in enumerate([(-3.8,55,red),(3.3,59,orange),(-3.5,69,black),(3.4,74,red),(0,81,orange)]):
    vehicle=build_car('Highway traffic '+str(idx+1),(0,0,0),ma,.65 if y>60 else .72)
    vehicle.location=(x,y,0)
# crash vehicle: detailed red sedan, kept separate for rollover
crash_car=build_car('Red car crash vehicle',(0,0,0),red,1.0)
crash_car.location=(0,87,0)
for f,loc,rot in [
    (250,(0,87,0),(0,0,0)),
    (288,(.5,87,0),(math.radians(4),0,math.radians(5))),
    (310,(1.7,86.6,1.4),(math.radians(42),math.radians(12),math.radians(28))),
    (330,(2.5,85.7,2.0),(math.radians(96),math.radians(30),math.radians(62))),
    (360,(2.9,84.9,1.15),(math.radians(178),math.radians(12),math.radians(92)))]:
    key(crash_car,f,loc,rot)
# Animate the orange lead car advancing in the lane
key(orange_car,1,(0,33,0),(0,0,0))
key(orange_car,150,(0,27,0),(0,0,0))
key(orange_car,250,(0,22,0),(0,0,0))

# ---------- Traffic-light city section ----------
for x in (-11,11):
    for y in (62,78,94):
        cube('City building mass',(x,y,5),(5,9,10),concrete,.12)
        cube('Building glass facade',(x*.78,y,5),(0.08,8.6,8.5),skyblue,.025)
        for z in range(2,10,2):
            for yy in range(int(y-3),int(y+4),2):
                cube('Lit building window',(x*.78-side*0 if False else x*.78,yy,z),(.035,.65,.9),amber,.015)
# overhead traffic signal
cube('Traffic signal gantry',(0,78,7),(14,.35,.28),silver,.07)
for x in (-3,0,3):
    cube('Traffic light housing',(x,78,6.25),(.62,.5,1.7),black,.09)
    for z,ma in ((6.7,taillight),(6.25,amber),(5.8,leaves2)):
        sphere('Traffic signal lens',(x,77.72,z),(.17,.08,.17),ma,16)

# ---------- Lighting and cameras ----------
bpy.ops.object.light_add(type='SUN', location=(0,-10,22))
sun=bpy.context.object
sun.name='Soft afternoon sun'
sun.rotation_euler=(math.radians(24),math.radians(-18),math.radians(-28))
sun.data.energy=2.1
sun.data.angle=math.radians(18)
bpy.ops.object.light_add(type='AREA', location=(0,-2,5))
fill=bpy.context.object; fill.name='Soft windshield fill'; fill.data.energy=450; fill.data.shape='DISK'; fill.data.size=6
aim(fill,(0,0,0))
bpy.ops.object.light_add(type='AREA', location=(0,25,12))
road_fill=bpy.context.object; road_fill.name='Roadway ambient fill'; road_fill.data.energy=1100; road_fill.data.shape='DISK'; road_fill.data.size=14
aim(road_fill,(0,35,0))

# Distinct camera setups reproduce the reference's camera language.
cam_drive=make_camera('POV driving camera',(0,-1.62,2.06),(0,22,1.0),36)
cam_gauge=make_camera('Instrument cluster close-up',(0,-1.15,1.85),(0,.10,1.43),52)
cam_pedals=make_camera('Driver foot pedal close-up',(.05,-.85,1.18),(.22,.95,.37),48)
cam_gear=make_camera('Gear selector close-up',(.05,-.95,1.42),(.68,.32,.72),48)
cam_sign=make_camera('Speed limit road view',(0,-1.55,2.02),(4.9,43.0,2.6),40)
cam_traffic=make_camera('Approaching orange car',(0,-1.6,2.02),(0,31,1.0),38)
cam_overhead=make_camera('Overhead city traffic',(0,74,25),(0,79,0),40)
cam_crash=make_camera('Exterior crash tracking camera',(8,82,5),(0,87,1),42)
cam_roll=make_camera('Low angle rollover shot',(5,83,2.8),(2.3,86,1.4),45)
S.camera=cam_drive
# Camera cuts, using timeline marker camera assignments.
def cut(frame,name,camera):
    marker=S.timeline_markers.new(name, frame=frame)
    marker.camera=camera
cut(1,'01 Highway POV',cam_drive)
cut(37,'02 Speedometer detail',cam_gauge)
cut(61,'03 Pedal and foot action',cam_pedals)
cut(85,'04 Gear selector action',cam_gear)
cut(121,'05 Back to highway POV',cam_drive)
cut(181,'06 Speed limit sign',cam_sign)
cut(217,'07 Orange car ahead',cam_traffic)
cut(253,'08 City traffic overhead',cam_overhead)
cut(289,'09 Exterior car rollover',cam_crash)
cut(331,'10 Final rollover close-up',cam_roll)

# Wheel vibration and turning during the emergency
for f,angle in [(1,0),(120,0),(155,math.radians(-5)),(180,math.radians(6)),(216,math.radians(-8)),(252,math.radians(12)),(288,math.radians(18)),(360,math.radians(18))]:
    wheel.rotation_euler[2]=angle
    wheel.keyframe_insert(data_path='rotation_euler',frame=f)
# Add modest camera vibration to the late driving beat
for f,delta in [(121,0),(150,.012),(180,-.015),(217,.018),(252,-.02),(288,0)]:
    cam_drive.location.x=delta
    cam_drive.keyframe_insert(data_path='location',frame=f)

# Intro label as an integrated screen graphic
bpy.ops.object.text_add(location=(-1.25,-.25,2.7),rotation=(math.pi/2,0,0))
title=bpy.context.object
title.name='Opening title: NO BRAKES'
title.data.body='NO BRAKES'
title.data.size=.24
title.data.align_x='CENTER'
title.data.materials.append(white)
title.hide_render=True
title.keyframe_insert(data_path='hide_render',frame=1)
title.hide_render=True
title.keyframe_insert(data_path='hide_render',frame=42)

# Add continuous cinematic camera motion and wheel rotation before retiming.
# These curves make every shot breathe and track instead of holding like still photos.
def animate_camera(cam, f0, f1, push=0.18, sway=0.045):
    base=cam.location.copy()
    rot=cam.rotation_euler.copy()
    for f,dx,dy,dz,rx,rz in [
        (f0,0,0,0,0,0),
        (f0+(f1-f0)*.33,sway,push*.33,.025,math.radians(.35),math.radians(.5)),
        (f0+(f1-f0)*.66,-sway,push*.72,-.015,math.radians(-.25),math.radians(-.35)),
        (f1,0,push,0,0,0)]:
        cam.location=base+Vector((dx,dy,dz))
        cam.rotation_euler=(rot.x+rx,rot.y,rot.z+rz)
        cam.keyframe_insert(data_path='location',frame=int(f))
        cam.keyframe_insert(data_path='rotation_euler',frame=int(f))
for camera,span in [
    (cam_drive,(1,37)),(cam_gauge,(37,61)),(cam_pedals,(61,85)),
    (cam_gear,(85,121)),(cam_drive,(121,181)),(cam_sign,(181,217)),
    (cam_traffic,(217,253)),(cam_overhead,(253,289)),
    (cam_crash,(289,331)),(cam_roll,(331,360))]:
    animate_camera(camera,*span,push=.24 if camera in (cam_drive,cam_traffic,cam_crash) else .12)

# Spin traffic wheels continuously; animate steering and crash vehicle through the shots.
for obj in bpy.data.objects:
    if 'rubber tire' in obj.name.lower():
        base=obj.rotation_euler.copy()
        obj.rotation_euler[1]=base.y
        obj.keyframe_insert(data_path='rotation_euler',frame=1)
        obj.rotation_euler[1]=base.y+math.tau*5
        obj.keyframe_insert(data_path='rotation_euler',frame=360)

# Smooth curves, then scale the original 360-frame layout to 960 rendered frames.
# 960 source frames at 32 fps = 30 seconds; FFmpeg resamples to 900 frames at 30 fps.
scale=960.0/360.0
for obj in bpy.data.objects:
    try:
        action=obj.animation_data.action if obj.animation_data else None
        if action and hasattr(action,'fcurves'):
            for fc in action.fcurves:
                for kp in fc.keyframe_points:
                    kp.co.x *= scale
                    kp.handle_left.x *= scale
                    kp.handle_right.x *= scale
                    kp.interpolation='BEZIER'
    except Exception:
        pass
for marker in S.timeline_markers:
    marker.frame=int(round(marker.frame*scale))

S.render.fps=32
S.frame_start=1
S.frame_end=960
S.render.image_settings.file_format='PNG'
S.render.filepath='/tmp/frames/frame_'
# Render a frame slice when launched by the parallel GitHub Actions matrix.
S.frame_start=int(os.environ.get('FRAME_START','1'))
S.frame_end=int(os.environ.get('FRAME_END','960'))
S.frame_set(S.frame_start)
os.makedirs('/tmp/frames',exist_ok=True)
bpy.ops.render.render(animation=True)
