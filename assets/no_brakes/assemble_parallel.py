# Rebuild trigger: use Blender 3.0-compatible Eevee engine for preview.
import bpy,glob,os
from mathutils import Vector
bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
for f in glob.glob("output/parts/*.blend"):
 with bpy.data.libraries.load(f,link=False) as (src,dst):dst.objects=src.objects
 for o in dst.objects:
  if o:bpy.context.scene.collection.objects.link(o)
bpy.ops.object.camera_add(location=(-8,-10,6));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=cam;cam.data.lens=45
for loc,powr in [((-4,-4,7),1800),((3,2,5),1200),((0,5,4),900)]:
 bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.data.energy=powr;l.data.shape="DISK";l.data.size=5;l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=40,location=(0,0,-.22));bpy.context.object.name="Studio floor"
s=bpy.context.scene
s.render.engine="BLENDER_WORKBENCH"
s.display.shading.light="STUDIO";s.display.shading.color_type="MATERIAL";s.display.shading.show_shadows=True;s.display.shading.show_cavity=True
s.render.resolution_x=1080;s.render.resolution_y=720;s.render.resolution_percentage=50
s.render.image_settings.file_format="PNG";s.render.filepath="output/no-brakes-preview.png"
os.makedirs("output",exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath="output/no-brakes-assembled.blend")
bpy.ops.render.render(write_still=True)
