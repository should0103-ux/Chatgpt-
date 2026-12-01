# Stable Blender 3.0.1 scene assembly + low-cost Eevee preview.
import bpy, glob, os
from mathutils import Vector

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Import all independently generated native Blender assets.
for path in sorted(glob.glob("output/parts/*.blend")):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = src.objects
    for obj in dst.objects:
        if obj:
            bpy.context.scene.collection.objects.link(obj)

# Strip unsupported/invalid weighted-normal modifiers emitted by old Blender.
for obj in list(bpy.context.scene.objects):
    for mod in list(obj.modifiers):
        if mod.type == "WEIGHTED_NORMAL":
            obj.modifiers.remove(mod)

# Camera framing for a readable assembly overview.
bpy.ops.object.camera_add(location=(-10, -13, 8))
cam = bpy.context.object
cam.name = "Assembly Preview Camera"
cam.rotation_euler = (Vector((0, 0, 1.1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 42
cam.data.clip_end = 500
bpy.context.scene.camera = cam

# Simple, compatible area lights.
for loc, power, size in [
    ((-4, -4, 8), 2200, 6),
    ((4, 2, 6), 1500, 5),
    ((0, 7, 5), 1100, 4),
]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    light = bpy.context.object
    light.data.energy = power
    light.data.shape = "DISK"
    light.data.size = size
    light.rotation_euler = (Vector((0, 0, 1)) - light.location).to_track_quat("-Z", "Y").to_euler()

bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, -0.28))
bpy.context.object.name = "Neutral Preview Ground"

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.shading.light = "STUDIO"
scene.display.shading.color_type = "MATERIAL"
scene.display.shading.show_shadows = True
scene.display.shading.show_cavity = True
scene.render.resolution_x = 720
scene.render.resolution_y = 1280
scene.render.resolution_percentage = 50
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = "output/no-brakes-preview.png"
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
os.makedirs("output", exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath="output/no-brakes-assembled.blend")
bpy.ops.render.render(write_still=True)
