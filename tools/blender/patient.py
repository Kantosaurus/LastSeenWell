"""The cellular blanket and pillow Irene Doyle lies under in Ch03 (the kitchen floor, then the stretcher): she is a cast
MetaHuman laid on her back in it (chapter_kit person pose="lie"); the blanket covers her to the shoulders. Feet at y=0,
head toward +y (her head on the pillow at y 1.5-1.7), metres, origin on the ground under her feet.
Run: blender -b --factory-startup --python tools/blender/patient.py -- <out.gltf>"""
import bpy, bmesh, sys, math
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from common import reset, mat, cube, keep, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
lin = lambda *c: tuple(v ** 2.2 for v in c)   # picked as sRGB; glTF base colours are linear (as given they read near-white)
BLANKET = mat("Blanket", lin(0.42, 0.55, 0.68), 0.95)
PILLOW = mat("Pillow", lin(0.85, 0.86, 0.85), 0.9)

# the body under the blanket: height h(y) and half-width hw(y) of the shape the blanket lies over
PROFILE = [(0.00, 0.10, 0.17), (0.06, 0.21, 0.16), (0.14, 0.15, 0.15), (0.45, 0.12, 0.17), (0.80, 0.16, 0.20),
           (0.95, 0.19, 0.22), (1.10, 0.19, 0.21), (1.30, 0.24, 0.23), (1.42, 0.27, 0.24), (1.50, 0.27, 0.24), (1.54, 0.21, 0.24)]
# the blanket: up under her chin, 0.6 m across. Her MetaHuman face mesh ends below the neck (the body is hidden), so the
# blanket covers to 1.54 m from her heels and stands 27 cm over her chest: at 1.47 m and 16 cm its edge showed
LONG, WIDE = 1.54, 0.30


def prof(y):
    for (y0, h0, w0), (y1, h1, w1) in zip(PROFILE, PROFILE[1:]):
        if y <= y1:
            t = (y - y0) / (y1 - y0)
            t = t * t * (3 - 2 * t)
            return h0 + (h1 - h0) * t, w0 + (w1 - w0) * t
    return PROFILE[-1][1:]


bm = bmesh.new()
NX, NY = 36, 60
grid = []
FOOT = 0.14   # past her feet the blanket falls to the floor
for j in range(NY + 1):
    y = -FOOT + (LONG + FOOT) * j / NY
    h, hw = prof(max(y, 0.0))
    if y < 0:
        h *= math.exp(-(y / 0.07) ** 2)
    row = []
    for i in range(NX + 1):
        x = -WIDE + 2 * WIDE * i / NX
        u = abs(x) / hw
        z = h * math.sqrt(max(0.0, 1 - u * u)) ** 0.8 if u < 1 else 0.0
        if u >= 0.85:   # the drape: past the body the blanket falls to the floor in a soft curve
            z = max(z, h * 0.45 * math.exp(-((abs(x) - 0.85 * hw) / 0.07) ** 2))
        z += 0.006 * math.sin(9 * y + 3 * x) * math.sin(14 * x)   # weave and creases
        row.append(bm.verts.new((x, y, max(z, 0.012))))
    grid.append(row)
for j in range(NY):
    for i in range(NX):
        bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.01)
me = bpy.data.meshes.new("blanket")
bm.to_mesh(me)
bm.free()
o = bpy.data.objects.new("blanket", me)
bpy.context.collection.objects.link(o)
keep(o, BLANKET)

cube((-0.27, 1.42, 0), (0.27, 1.82, 0.11), PILLOW, bevel=0.04)

export("lsw_patient", out)
