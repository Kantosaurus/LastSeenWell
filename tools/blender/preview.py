"""Render a glTF from a 3/4 front view and a side view (workbench), to check a model.
Run: blender -b --factory-startup --python tools/blender/preview.py -- <in.gltf> <out_prefix>"""
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
objs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
c, r = (mn + mx) / 2, (mx - mn).length
print("BOUNDS", tuple(round(v, 2) for v in mn), tuple(round(v, 2) for v in mx))
s = bpy.context.scene
s.render.engine = "BLENDER_WORKBENCH"; s.display.shading.light = "STUDIO"; s.display.shading.color_type = "TEXTURE"
s.display.shading.show_cavity = True
s.render.resolution_x, s.render.resolution_y = 960, 600
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); s.collection.objects.link(cam); s.camera = cam
for tag, d in (("front", Vector((1.0, -0.8, 0.45))), ("side", Vector((0.0, -1.0, 0.15))), ("top", Vector((0.6, -0.3, 1.0)))):
    cam.location = c + d.normalized() * r * 1.25
    cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = f"{a[1]}_{tag}.png"
    bpy.ops.render.render(write_still=True)
