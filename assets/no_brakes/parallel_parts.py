import bpy, math, sys, os
from mathutils import Vector
a=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else ["car","output/car.blend"]
part,out=a[0],a[1]
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
def M(n,c,metal=0,rough=.35):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*c,1);p.inputs["Metallic"].default_value=metal;p.inputs["Roughness"].default_value=rough;return m
red=M("Racing red",(.48,.018,.025),.7,.22);glass=M("Smoked glass",(.01,.025,.04),.3,.12);rubber=M("Tire rubber",(.018,.02,.024),0,.8);steel=M("Alloy",(.45,.5,.58),.8,.25);dark=M("Black trim",(.025,.03,.04),.2,.3);skin=M("Skin",(.62,.34,.2));blue=M("Driver suit",(.025,.055,.12),.2)
def C(n,p,s,m,b=.06):
 bpy.ops.mesh.primitive_cube_add(size=1,location=p);o=bpy.context.object;o.name=n;o.dimensions=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b: mod=o.modifiers.new("Rounded edges","BEVEL");mod.width=b;mod.segments=3;o.modifiers.new("Normals","WEIGHTED_NORMAL")
 return o
def U(n,p,s,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=p);o=bpy.context.object;o.name=n;o.scale=s;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);bpy.ops.object.shade_smooth();return o
def Y(n,p,r,d,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=d,location=p,rotation=(math.pi/2,0,0));o=bpy.context.object;o.name=n;o.data.materials.append(m);return o
if part=="car":
 C("Chassis",(0,0,1.05),(4.5,1.85,.45),dark,.12);C("Sports car body",(0,0,1.3),(4.65,2,.62),red,.2);C("Hood",(-1.35,0,1.57),(1.9,1.92,.22),red,.12);C("Rear deck",(1.65,0,1.56),(1,1.9,.22),red,.1);C("Roof",(.35,0,2.28),(1.5,1.42,.15),red,.1)
 for y in [-.75,.75]: C("Window",(.35,y,2.02),(1.3,.04,.4),glass,.03);C("Door",(0,y,1.38),(1.4,.07,.38),red,.06)
 for x in [-1.55,1.55]:
  for y in [-.98,.98]:
   Y("Tire",(x,y,1),.47,.28,rubber);Y("Rim",(x,y*1.13,1),.3,.3,steel);Y("Hub",(x,y*1.18,1),.11,.31,dark)
 C("Grille",(-2.34,0,1.28),(.06,.8,.26),dark,.02)
 for y in [-.65,.65]: C("Headlight",(-2.35,y,1.55),(.06,.4,.12),steel,.02)
 C("Rear wing",(2,0,2.15),(.4,2,.1),red,.03)
 C("Windshield",(-.48,0,2),(.06,1.4,.48),glass,.02)
elif part=="human":
 U("Driver head",(-.08,0,2.03),(.22,.22,.24),skin);U("Helmet",(-.08,0,2.1),(.25,.25,.25),blue);C("Visor",(-.29,0,2.1),(.03,.34,.12),glass,.02);U("Torso",(.35,0,1.62),(.28,.34,.42),blue)
 for y in [-.22,.22]:
  U("Arm",(.1,y,1.72),(.16,.14,.28),blue);U("Forearm",(-.13,y*1.3,1.52),(.2,.11,.12),blue);U("Glove",(-.28,y*1.4,1.48),(.1,.09,.09),dark);U("Leg",(.48,y,1.34),(.3,.15,.14),blue);U("Shin",(.25,y,1.18),(.26,.12,.1),blue);U("Boot",(.02,y,1.12),(.17,.12,.1),dark)
elif part=="interior":
 C("Cockpit tub",(0,0,1.2),(2.8,1.55,.35),dark,.1);C("Dashboard",(-.55,0,1.62),(.45,1.42,.26),dark,.05)
 for y in [-.4,.4]: C("Bucket seat",(.55,y,1.65),(.5,.48,.68),blue,.12);C("Headrest",(.62,y,2.02),(.25,.34,.22),blue,.06)
 bpy.ops.mesh.primitive_torus_add(major_radius=.23,minor_radius=.035,location=(-.42,-.42,1.72),rotation=(0,math.pi/2,0));bpy.context.object.name="Steering wheel";bpy.context.object.data.materials.append(dark);C("Console",(.05,0,1.48),(.95,.28,.18),dark,.04)
else:
 road=M("Wet road",(.035,.045,.06),.15,.28);C("Wet road",(0,0,-.12),(24,8,.2),road,.02)
 for y in [-2.8,2.8]: C("Guard rail",(0,y,.45),(24,.12,.9),steel,.03)
 for x in range(-10,11,3): C("Lane dash",(x,0,0),(.8,.12,.02),steel,.01)
 for x,y,z,s in [(-7,5,2,3),(0,6,2.5,4),(7,5,2,3),(-8,-5,2,3),(6,-5,2,4)]:
  bpy.ops.mesh.primitive_cone_add(vertices=6,radius1=s,radius2=0,depth=z*2,location=(x,y,z));bpy.context.object.name="Mountain";bpy.context.object.data.materials.append(dark)
 os.makedirs(os.path.dirname(out) or ".",exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=out);sys.exit(0)
os.makedirs(os.path.dirname(out) or ".",exist_ok=True);bpy.ops.wm.save_as_mainfile(filepath=out)
