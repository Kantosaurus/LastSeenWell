"""A small family saloon, nose to +X, metres, for Ch21's night drive: the camera looks in through the windscreen at two
people sunk to seat height, so the windows are openings (no glass) and there is an interior (seats, dash, wheel).
Run: blender -b --factory-startup --python tools/blender/sedan.py -- <out.gltf> [r,g,b paint, linear 0-1]"""
import bpy, bmesh, sys
from math import radians

args = sys.argv[sys.argv.index("--") + 1:]
out = args[0]
paint = tuple(float(c) for c in args[1].split(",")) if len(args) > 1 else (0.32, 0.34, 0.36)
bpy.ops.wm.read_factory_settings(use_empty=True)


def mat(name, rgb, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*rgb, 1)
        p.inputs["Emission Strength"].default_value = emit
    return m


PAINT = mat("Paint", paint, 0.25, 0.6)
TRIM, TYRE, SEAT = mat("Trim", (0.02, 0.02, 0.02), 0.6), mat("Tyre", (0.015, 0.015, 0.015), 0.9), mat("Seat", (0.06, 0.06, 0.065), 0.8)
CHROME, HEAD, TAIL = mat("Chrome", (0.8, 0.8, 0.8), 0.15, 1.0), mat("Head", (1, 0.95, 0.85), 0.2, 0, 8), mat("Tail", (0.8, 0.02, 0.01), 0.3, 0, 4)


def obj(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    o.data.materials.append(material)
    bpy.context.collection.objects.link(o)
    return o


def profile_solid(name, pts, y0, y1, material):
    """Extrude a side profile (x, z) across y0..y1."""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    n = len(pts)
    for i in range(n):
        bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj(name, bm, material)


def cube(name, lo, hi, material, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = [lo[i] + (v.co[i] + 0.5) * (hi[i] - lo[i]) for i in range(3)]
    o = obj(name, bm, material)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = bevel, 3
    return o


L, W = 4.5, 1.78
# lower body: bumpers to the belt line (0.95 m), wheel arches cut below
lower = [(0.0, 0.32), (0.05, 0.62), (0.2, 0.82), (0.95, 0.9), (1.25, 0.95), (3.55, 0.95), (4.2, 0.85), (4.45, 0.7), (4.5, 0.38), (4.4, 0.25), (0.1, 0.25)]
body = profile_solid("Body", lower, -W / 2, W / 2, PAINT)
for v in body.data.vertices:   # tumblehome: the sides lean in above the waist, the nose and tail round off in plan
    if v.co.z > 0.7:
        v.co.y *= 1 - 0.05 * (v.co.z - 0.7) / 0.25
    end = min(v.co.x, L - v.co.x)
    if end < 0.3:
        v.co.y *= 0.93 + 0.07 * end / 0.3
for x in (0.95, 3.55):   # round wheel arches
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.42, depth=2.4, location=(x, 0, 0.33), rotation=(radians(90), 0, 0))
    c = bpy.context.object
    m = body.modifiers.new("arch", "BOOLEAN")
    m.object, m.operation = c, "DIFFERENCE"
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.modifier_apply(modifier="arch")
    bpy.data.objects.remove(c)
# hollow the cabin: the people stand in it
cab = cube("CabCut", (1.15, -W / 2 + 0.07, 0.42), (3.45, W / 2 - 0.07, 1.2), TRIM)
m = body.modifiers.new("cab", "BOOLEAN")
m.object, m.operation = cab, "DIFFERENCE"
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier="cab")
bpy.data.objects.remove(cab)
bev = body.modifiers.new("soft", "BEVEL")
bev.width, bev.segments, bev.limit_method = 0.05, 3, "ANGLE"

# greenhouse: pillars and roof (windows open)
r0, r1, zr = 1.55, 3.05, 1.45
for y in (-W / 2 + 0.06, W / 2 - 0.12):
    for (xa, xb) in ((3.55, r1 + 0.02), (1.25, r0 - 0.02)):   # A pillar (front), C pillar (rear), raked
        bm = bmesh.new()
        p = [(xa, 0.95), (xa + (0.07 if xa > 2 else -0.07), 0.95), (xb + (0.07 if xa > 2 else -0.07), zr), (xb, zr)]
        a = [bm.verts.new((x, y, z)) for x, z in p]
        b = [bm.verts.new((x, y + 0.06, z)) for x, z in p]
        bm.faces.new(a[::-1]); bm.faces.new(b)
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        obj("Pillar", bm, PAINT)
    cube("BPillar", (2.25, y, 0.95), (2.33, y + 0.06, zr), TRIM)
roof = cube("Roof", (r0 - 0.05, -W / 2 + 0.05, zr - 0.04), (r1 + 0.05, W / 2 - 0.05, zr + 0.02), PAINT, 0.02)

# interior: dash, wheel (right-hand drive: driver at +y), seats front and back, floor
cube("Dash", (3.35, -W / 2 + 0.08, 0.7), (3.6, W / 2 - 0.08, 0.98), TRIM, 0.02)
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.018, location=(3.25, 0.4, 0.95), rotation=(0, radians(65), 0))
bpy.context.object.name = "SteeringWheel"; bpy.context.object.data.materials.append(TRIM)
for y in (-0.4, 0.4):
    cube("SeatBack", (2.35, y - 0.26, 0.45), (2.47, y + 0.26, 1.15), SEAT, 0.03)
    cube("Headrest", (2.37, y - 0.13, 1.17), (2.45, y + 0.13, 1.33), SEAT, 0.03)
cube("RearBench", (1.25, -W / 2 + 0.1, 0.42), (1.7, W / 2 - 0.1, 0.62), SEAT, 0.03)
cube("RearBack", (1.2, -W / 2 + 0.1, 0.62), (1.32, W / 2 - 0.1, 1.1), SEAT, 0.03)
cube("Floor", (1.15, -W / 2 + 0.07, 0.3), (3.5, W / 2 - 0.07, 0.42), TRIM)

# wheels, lamps, plates, mirrors, handles, grille
for x in (0.95, 3.55):
    for y in (-W / 2 + 0.12, W / 2 - 0.12):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.33, depth=0.22, location=(x, y, 0.33), rotation=(radians(90), 0, 0))
        bpy.context.object.data.materials.append(TYRE)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.2, depth=0.23, location=(x, y, 0.33), rotation=(radians(90), 0, 0))
        bpy.context.object.data.materials.append(CHROME)
for y in (-0.62, 0.62):
    cube("Headlamp", (4.42, y - 0.17, 0.62), (4.49, y + 0.17, 0.72), HEAD, 0.01)
    cube("Taillamp", (0.03, y - 0.18, 0.66), (0.09, y + 0.18, 0.78), TAIL, 0.01)
    cube("Mirror", (3.45, y * 1.55 - 0.06, 0.98), (3.58, y * 1.55 + 0.06, 1.08), PAINT, 0.01)
cube("Grille", (4.46, -0.4, 0.45), (4.51, 0.4, 0.6), TRIM, 0.01)
cube("PlateF", (4.5, -0.26, 0.33), (4.52, 0.26, 0.44), CHROME)
cube("PlateR", (-0.02, -0.26, 0.4), (0.0, 0.26, 0.51), CHROME)
for x in (2.0, 2.9):
    for y in (-W / 2 - 0.01, W / 2 - 0.005):
        cube("Handle", (x, y, 0.84), (x + 0.16, y + 0.015, 0.87), CHROME)

for o in bpy.context.scene.objects:   # one mesh, origin at the ground under the middle
    o.select_set(o.type == "MESH")
bpy.context.view_layer.objects.active = body
bpy.ops.object.convert(target="MESH")
bpy.ops.object.join()
bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
body.name = body.data.name = out.rsplit("/", 1)[-1].rsplit(".", 1)[0]
bpy.ops.object.shade_smooth_by_angle(angle=0.6)  # curved faces smooth, hard edges kept
bpy.ops.export_scene.gltf(filepath=out, export_format="GLTF_SEPARATE", use_selection=True, export_yup=True)
print("SEDAN written", out, len(body.data.polygons), "faces")
