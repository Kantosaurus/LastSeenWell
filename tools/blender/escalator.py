"""An MRT escalator going up toward +Y, metres: 30 degree incline between flat landings, steps with yellow edge lines,
brushed steel skirts, glass balustrades with black rubber handrails, steel deck covers and comb plates.
Run: blender -b --factory-startup --python tools/blender/escalator.py -- <out.gltf>"""
import bpy, bmesh, sys, os
from math import tan, radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import reset, mat, cube, keep, export

out = sys.argv[sys.argv.index("--") + 1]
reset()
STEEL, DARK, YELLOW = mat("Steel", (0.6, 0.61, 0.62), 0.35, 1.0), mat("Dark", (0.05, 0.05, 0.05), 0.6), mat("Yellow", (0.9, 0.7, 0.05), 0.5)
GLASS, RUBBER = mat("Glass", (0.55, 0.65, 0.65), 0.05, alpha=0.25), mat("Rubber", (0.01, 0.01, 0.01), 0.7)
rise, land, W = 4.2, 0.9, 1.0   # up through a 4.2 m platform ceiling
run = rise / tan(radians(30))
L = land * 2 + run
y0, y1 = land, land + run                       # the incline


def slab(name, pts, x0, x1, material, bevel=0.0):
    """Extrude a profile (y, z) across x0..x1."""
    bm = bmesh.new()
    a = [bm.verts.new((x0, y, z)) for y, z in pts]
    b = [bm.verts.new((x1, y, z)) for y, z in pts]
    bm.faces.new(a); bm.faces.new(b[::-1])
    n = len(pts)
    for i in range(n):
        bm.faces.new((a[i], b[i], b[(i + 1) % n], a[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return keep(o, material, bevel)


# the truss under it all (a side profile), steps on top
truss = [(0, 0), (L, rise), (L, rise - 0.35), (y1, rise - 0.35), (y0 + 0.4, 0.0)]
slab("Truss", [(0, 0), (0, 0.06), (y0, 0.06), (y1, rise + 0.06), (L, rise + 0.06), (L, rise - 0.4), (y1 - 0.3, rise - 0.4), (y0 + 0.2, -0.0)],
     -W / 2, W / 2, STEEL)
n = int(rise / 0.2)
for k in range(n):                              # steps: tread, riser shadow, yellow edge line
    ya, za = y0 + k * run / n, (k + 1) * rise / n
    cube((-W / 2 + 0.06, ya, za - 0.2), (W / 2 - 0.06, ya + run / n, za + 0.06), DARK)
    cube((-W / 2 + 0.06, ya, za + 0.06), (W / 2 - 0.06, ya + 0.03, za + 0.065), YELLOW)
    for s in (-1, 1):                           # yellow side lines
        xa, xb = sorted((s * (W / 2 - 0.06), s * (W / 2 - 0.1)))
        cube((xa, ya, za + 0.06), (xb, ya + run / n, za + 0.065), YELLOW)
cube((-W / 2 + 0.06, 0.0, 0.06), (W / 2 - 0.06, y0, 0.07), STEEL)                 # floor plates and comb plates
cube((-W / 2 + 0.06, y1, rise + 0.06), (W / 2 - 0.06, L, rise + 0.07), STEEL)
for s in (-1, 1):                               # skirts, glass, handrails
    xa, xb = sorted((s * W / 2, s * (W / 2 - 0.06)))
    prof = [(0, 0.06), (y0, 0.06), (y1, rise + 0.06), (L, rise + 0.06), (L, rise + 0.22), (y1, rise + 0.22), (y0, 0.22), (0, 0.22)]
    slab("Skirt", prof, xa, xb, STEEL, 0.004)
    gx0, gx1 = sorted((s * (W / 2 - 0.02), s * (W / 2 - 0.035)))
    glass = [(0.15, 0.22), (y0, 0.22), (y1, rise + 0.22), (L - 0.15, rise + 0.22), (L - 0.15, rise + 0.98), (y1, rise + 0.98), (y0, 0.98), (0.15, 0.98)]
    slab("Glass", glass, gx0, gx1, GLASS)
    hx0, hx1 = sorted((s * (W / 2 + 0.01), s * (W / 2 - 0.07)))
    rail = [(0.05, 0.98), (y0, 0.98), (y1, rise + 0.98), (L - 0.05, rise + 0.98), (L - 0.05, rise + 1.05), (y1, rise + 1.05), (y0, 1.05), (0.05, 1.05)]
    slab("Handrail", rail, hx0, hx1, RUBBER, 0.01)
export("lsw_escalator", out)
